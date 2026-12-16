# Quantifying rice anther browning

This repository accompanies *Genotypic variation in rice anther culture response and the association of early anther browning with poor callus induction*.

| Analysis | Script | Input |
|---|---|---|
| Worked image example | [Python script](manual_browning_analysis.py) | [Photograph and masks](Example_data/) |
| Severity by culture week | [R script](browning_severity.R) | [Severity counts](severity_counts.csv) |
| Association with callus induction | [R script](weekly_correlation.R) | [Genotype means](weekly_correlation.csv) |

Run each analysis independently from the repository folder. The Python example illustrates the measurement procedure for one anther. The R analyses use summaries from the study.

## 1. Measuring browned area in Python

This example demonstrates the manual image analysis used to quantify the percentage of projected anther area showing visible browning. The observer outlines the tissue and browned regions. Python counts the pixels within those boundaries.

![CSSL1, set 01, week 1, anther 2. Original crop, tissue mask, browned mask and overlay](Example_data/Worked_example.png)

### Reproduce the measurement

Open a terminal in the repository folder containing `requirements.txt`. The manuscript reports Python 3.12.2, NumPy 1.26.4, Pillow 10.3.0 and Matplotlib 3.8.4. The requirements file allows other compatible versions.

```sh
python3 -m pip install -r requirements.txt
python3 Example_data/verify_example.py
python3 -m unittest -v
```

The verification script reads the two supplied masks for CSSL1, set 01, week 1, anther 2. It checks mask dimensions, binary values and containment, then calculates 100 × 1,165 browned pixels / 38,439 tissue pixels = 3.03% (score 1). The four unit tests check the numerical procedures. The example demonstrates the calculation using an existing annotation. It does not assess agreement between observers.

### Annotate the photograph manually

On a desktop with Python and Tk support, run

```sh
python3 manual_browning_analysis.py Example_data/CSSL1_Set01_W1_Original.png --genotype CSSL1 --set 1 --week 1 --anthers 2 --output results
```

Follow the terminal prompts. Trace the second anther from the left. Left-click to add points, right-click to undo and press Enter to finish. For partial browning, outline each browned region separately. Review the overlay before accepting. Manual retracing may yield different counts.

The script saves measurements, masks, coordinates and overlays in results/. The numerator includes only browned pixels inside the tissue mask. Scores 0, 1, 2, 3 and 4 correspond to 0%, >0–25%, >25–50%, >50–75% and >75–100% browned area, respectively.

## 2. Plotting weekly browning severity in R

Weekly distribution of browned anther area for seven genotypes during weeks 0–4 of anther culture (Fig. 8B–C).

### Run

Open the repository folder containing `severity_counts.csv` in RStudio, set it as the working directory and run `source("browning_severity.R")`. Only base R and its standard packages are needed.

The script creates `severity_percentages.csv` and `browning_severity.png`.

### Data

Each row of `severity_counts.csv` gives the number of measured anthers (n) in one severity class for a genotype and culture week. Counts were aggregated from Supplementary Table S3. The 3,051 measurements include repeated observations across weeks. Missing measurements were excluded.

Severity is the percentage of projected anther area showing visible browning. Zero is a separate class. The remaining classes exclude the lower bound and include the upper bound. For example, 25% belongs to >0-25%.

Each bar shows 100 times the class count divided by all measured anthers for that genotype and week.

## 3. Weekly anther browning and callus induction in R (Fig. 9)

Set the working directory in RStudio to the repository folder containing `weekly_correlation.csv`. Run `source("weekly_correlation.R")`. No additional R packages are required. The script writes weekly_results.csv and weekly_correlation.png.

### Data

The correlation analysis uses only anthers with known outcomes, so its weekly means can differ from means based on all measured anthers. The CSV contains 28 genotype-week summaries for seven rice genotypes. Weekly browning measurements were matched to the 521 anthers with assessable callus outcomes using genotype and anther ID.

- genotype identifies the cultivar or chromosome segment substitution line.
- week is the culture week (1–4).
- mean_browned_pct is the mean percentage of projected anther area browned among matched anthers with a measurement that week. Missing measurements were excluded.
- induction_pct is the percentage of all assessable anthers of that genotype that formed visible callus. This endpoint stays constant across weeks.

### Interpretation

Each two-sided Pearson test uses seven equally weighted genotype means. The strongest negative association was observed at week 1. Lines show ordinary least-squares fits. P values are nominal, without adjustment for the four comparisons. These associations describe browning extent at each week. They do not measure the speed of browning or establish causality.

| Week | r | Two-sided P |
|---|---:|---:|
| 1 | -0.8153 | 0.0254 |
| 2 | -0.7278 | 0.0637 |
| 3 | -0.7900 | 0.0345 |
| 4 | -0.5811 | 0.1712 |
