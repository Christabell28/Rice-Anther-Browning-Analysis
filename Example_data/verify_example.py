"""Reproduce the supplied manual annotation result without a GUI."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from manual_browning_analysis import quantify
prefix = "CSSL1_Set01_W1_A2_"
t = np.asarray(Image.open(here / (prefix + "Tissue_mask.png")))
b = np.asarray(Image.open(here / (prefix + "Brown_mask.png")))
assert t.shape == b.shape == (1200, 1600)
assert set(np.unique(t)) <= {0, 255}
assert set(np.unique(b)) <= {0, 255}
assert not np.any((b > 0) & (t == 0))
n, k, p, score, _ = quantify(t > 0, b > 0)
assert (n, k, score) == (38439, 1165, 1)
print(f"Total pixels: {n}\nBrowned pixels: {k}\nBrowned area: {p:.2f}%\nScore: {score}")
