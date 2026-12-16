"""Manual polygon-based quantification of projected rice anther browning.

Run in Jupyter after %matplotlib tk, or run as a standalone Python script.
The observer identifies tissue and discoloration; the program counts pixels.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

FIELDS = ["Genotype", "Set", "Week", "Anther", "Photo", "Total_pixels",
          "Brown_pixels", "Browning_percentage", "Score", "Status"]

def polygon_mask(size, points):
    """Rasterize a polygon at the original photograph resolution."""
    if len(points) < 3:
        raise ValueError("At least three boundary points are required.")
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return np.asarray(mask) > 0

def severity(p):
    if not np.isfinite(p) or not 0 <= p <= 100:
        raise ValueError("Percentage must be between 0 and 100.")
    return 0 if p == 0 else 1 if p <= 25 else 2 if p <= 50 else 3 if p <= 75 else 4

def quantify(tissue, brown):
    """Intersect brown and tissue masks, count pixels and assign severity."""
    tissue, brown = np.asarray(tissue, dtype=bool), np.asarray(brown, dtype=bool)
    if tissue.shape != brown.shape:
        raise ValueError("Masks must have identical dimensions.")
    n = int(tissue.sum())
    if n == 0:
        raise ValueError("Empty tissue mask.")
    brown = brown & tissue
    b = int(brown.sum())
    p = 100.0 * b / n
    return n, b, p, severity(p), brown

def trace(img, title, tissue_points=None):
    import matplotlib.pyplot as plt
    while True:
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.imshow(img)
        if tissue_points:
            xy = np.asarray(tissue_points + [tissue_points[0]])
            ax.plot(xy[:,0], xy[:,1], color="lime", linewidth=1)
        ax.set_title(title + "\nLeft click: add | Right click: undo | Enter: finish")
        ax.axis("off")
        plt.show(block=False)
        points = fig.ginput(n=-1, timeout=0, show_clicks=True)
        plt.close(fig)
        if len(points) >= 3:
            return [(float(x),float(y)) for x,y in points]
        if input("No valid polygon. Retry? [y/n]: ").strip().lower() != "y":
            raise InterruptedError("Annotation cancelled.")

def ask(prompt, allowed):
    while True:
        answer = input(prompt).strip().lower()
        if answer in allowed:
            return answer
        print("Choose:", ", ".join(allowed))

def save_row(path, values):
    record = dict(zip(FIELDS, values))
    rows = []
    if path.exists():
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != FIELDS:
                raise ValueError("Existing CSV has an incompatible header.")
            rows = list(reader)
    keys = FIELDS[:5]
    rows = [r for r in rows if not all(str(r[k]) == str(record[k]) for k in keys)]
    rows.append(record)
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)

def run(image_path, genotype, set_number, week, anther_ids, output_folder):
    """Annotate selected individuals in one photograph, preserving sample IDs."""
    import matplotlib.pyplot as plt
    image_path, out = Path(image_path), Path(output_folder)
    out.mkdir(parents=True, exist_ok=True)
    img = Image.open(image_path).convert("RGB")
    rgb = np.asarray(img)
    for anther in anther_ids:
        key = [genotype, set_number, week, anther, image_path.name]
        stem = f"{genotype}_Set{set_number:02d}_W{week}_A{anther}"
        print("\nAssessing", stem)
        if ask("Assessable? [y/n]: ", ("y","n")) == "n":
            save_row(out/"Browning_measurements.csv", key+["","","","","Unassessable"])
            continue
        try:
            points = trace(img, "Trace entire anther")
            tissue = polygon_mask(img.size, points)
            if not tissue.any():
                print("Empty mask; repeat individual.")
                continue
            state = ask("Browning [0] none [p] partial [f] complete [u] uncertain: ", ("0","p","f","u"))
            brown = np.zeros_like(tissue)
            patches = []
            if state == "u":
                save_row(out/"Browning_measurements.csv", key+[int(tissue.sum()),"","","","Uncertain"])
                continue
            if state == "f":
                brown = tissue.copy()
            elif state == "p":
                while True:
                    patch = trace(img, "Trace brown region", points)
                    selected = polygon_mask(img.size, patch) & tissue
                    if not selected.any():
                        print("Patch is outside tissue; retry.")
                        continue
                    patches.append(patch)
                    brown |= selected
                    if ask("Another brown patch? [y/n]: ", ("y","n")) == "n":
                        break
            n,b,p,s,brown = quantify(tissue,brown)
            overlay = rgb.copy()
            overlay[tissue] = (rgb[tissue]*.65 + np.array([40,185,90])*.35).astype(np.uint8)
            overlay[brown] = (rgb[brown]*.4 + np.array([240,65,40])*.6).astype(np.uint8)
            fig, axes = plt.subplots(1,4,figsize=(16,5))
            for ax, im, title in zip(axes, [rgb,tissue,brown,overlay],
                ["Original","Total tissue","Brown tissue",f"{p:.2f}% | Score {s}"]):
                ax.imshow(im, cmap="gray" if im.ndim==2 else None, vmin=0, vmax=1 if im.ndim==2 else 255)
                ax.set_title(title)
                ax.axis("off")
            fig.tight_layout()
            plt.show(block=False)
            print(f"Total={n}; brown={b}; area={p:.4f}%; score={s}")
            if ask("Accept measurement? [y/n]: ", ("y","n")) == "n":
                plt.close(fig)
                continue
            for suffix, mask in [("Tissue_mask",tissue),("Brown_mask",brown)]:
                Image.fromarray(mask.astype(np.uint8)*255).save(out/f"{stem}_{suffix}.png")
            Image.fromarray(overlay).save(out/f"{stem}_Overlay.png")
            fig.savefig(out/f"{stem}_Review.png", dpi=300, bbox_inches="tight")
            plt.close(fig)
            (out/f"{stem}_Coordinates.json").write_text(json.dumps(
                {"photo":image_path.name,"image_size":img.size,"sample":key[:4],
                 "tissue_polygon":points,"brown_polygons":patches,"condition":state},
                indent=2),encoding="utf-8")
            save_row(out/"Browning_measurements.csv", key+[n,b,p,s,"Measured"])
        except InterruptedError:
            print("Cancelled individual; no measurement saved.")
    print("Output:", out.resolve())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--genotype", required=True)
    parser.add_argument("--set", type=int, required=True)
    parser.add_argument("--week", type=int, required=True)
    parser.add_argument("--anthers", nargs="+", type=int, default=[1,2,3,4])
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    import matplotlib
    matplotlib.use("TkAgg")
    run(args.image,args.genotype,args.set,args.week,args.anthers,args.output)

if __name__ == "__main__":
    main()
