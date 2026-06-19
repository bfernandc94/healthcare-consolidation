# Hospital Consolidation & Nursing Wages in the U.S. (2014–2022)
### A People Analytics Portfolio Project

> **Inspiration:** This project began as a hypothesis from listening to *The Daily* (New York Times), episode ["The Young Economic Populists Reshaping the Left"](https://www.nytimes.com/2026/06/11/podcasts/the-daily/college-graduates-left-economic-populism.html) (June 11, 2026), featuring journalist **Noam Scheiber**. The episode describes how healthcare consolidation — accelerated by the ACA — reduced employer competition for workers, suppressing wages and autonomy. I wanted to test that claim with public data.

---

## The Hypothesis

> *"Healthcare consolidation reduced employer competition in hospital labor markets, leading to real wage stagnation for nurses between 2014 and 2022."*

---

## What the Data Found

### ✅ Finding 1 — Wage Stagnation Is Real and Widespread
- **41% of U.S. hospital markets** left registered nurses with less purchasing power in 2022 than in 2014.
- The national average real wage growth was **+2.1% over 8 years** (<0.3%/year) — effectively zero.
- Nominal raises existed, but inflation quietly erased them. This is the **Money Illusion**.

### ✅ Finding 2 — The California Exception Reveals the Mechanism
- All top 5 markets for RN real wage gains are in California.
- California is the only state with **mandatory nurse-to-patient ratios** (AB 394, effective 2004) and one of the strongest nursing unions in the country (CNA).
- This is not a coincidence. Where institutional labor protections exist, wages grew. Elsewhere, they stagnated.

### ✅ Finding 3 — Physical Fragmentation of Hospital Systems
- The ratio of employees-per-establishment in hospitals **declined** from 638 (2014) to 492 (2022).
- Hospital systems opened more satellite clinics and outpatient centers while consolidating ownership.
- Workers are physically dispersed across smaller locations, weakening collective bargaining power.

### ❌ What the Data Could NOT Confirm (Honest Limitations)
- **Location Quotient (LQ) did not predict wage outcomes** (p=0.717, R²=0.002). The stagnation is systemic across all market densities — not concentrated in the most hospital-heavy markets. This actually strengthens the policy argument: you can't fix this with antitrust alone.
- **NAICS 561320 (Temporary Help Services) was too broad** to isolate travel nursing. Post-COVID logistics and e-commerce growth contaminated the signal in non-healthcare markets. A cleaner proxy would require CMS staffing data or hospital-specific agency spend data.

---

## Data Sources (100% Public)

| Dataset | Source | What It Measures |
|---|---|---|
| QCEW NAICS 622 | BLS Quarterly Census of Employment & Wages | Hospital establishments & employment by MSA |
| OEWS SOC 29-1141 | BLS Occupational Employment & Wage Statistics | RN median wages by MSA |
| QCEW NAICS 561320 | BLS QCEW | Temporary help services employment by MSA |
| CPI-U CUUR0000SA0 | BLS Consumer Price Index | Inflation adjustment (base year 2022) |

**Coverage:** 139 MSAs with complete 9-year balanced panel (2014–2022). ~51% of MSAs are excluded due to BLS data suppression (confidentiality thresholds in small markets).

---

## Methodology

```
1. Download QCEW industry slices for NAICS 622 and 561320 (API, 2014–2022)
2. Download OEWS MSA-level files for SOC 29-1141 (ZIP/Excel, 2014–2022)
3. Build balanced panel: 139 MSAs with data in all 9 years
4. Deflate nominal wages using CPI-U annual averages (base 2022)
5. Classify MSAs by hospital density using Location Quotient (LQ)
6. OLS regression: LQ → real wage change, controlling for log(hospital employment)
7. Visualize distributions, the California effect, and the nominal vs. real divergence
```

---

## Project Structure

```
healthcare-consolidation/
├── data/
│   ├── raw/
│   │   ├── qcew/          # Downloaded CSV files from BLS QCEW API
│   │   └── oews/          # Downloaded Excel files from BLS OEWS
│   └── processed/
│       ├── panel_qcew.csv      # Balanced hospital panel (139 MSAs × 9 years)
│       └── master_panel.csv    # Final merged panel with all variables
├── output/
│   └── figures/           # Publication-ready PNG charts
├── 01_download_qcew.py    # Download hospital data (NAICS 622)
├── 02_eda_qcew.py         # Exploratory data analysis
├── 03_build_panel.py      # Build balanced panel + consolidation ratio
├── 04_analyze_qcew.py     # Trend analysis
├── 05_download_temp_staffing.py  # Download NAICS 561320
├── 06_explore_oews.py     # Explore OEWS ZIP structure
├── 07_download_oews.py    # Download RN wage data
├── 08_build_master_panel.py      # Merge all datasets
├── 09_add_real_wages.py   # CPI adjustment
├── 10_analysis.py         # Regression + group comparisons
└── 11_visualizations.py   # Portfolio charts (English, publication-ready)
```

---

## How to Reproduce

```bash
git clone https://github.com/bfernandc94/healthcare-consolidation.git
cd healthcare-consolidation
pip install pandas numpy matplotlib seaborn statsmodels requests openpyxl

# Run in order:
python 01_download_qcew.py
python 03_build_panel.py
python 05_download_temp_staffing.py
python 07_download_oews.py
python 08_build_master_panel.py
python 09_add_real_wages.py
python 10_analysis.py
python 11_visualizations.py
```

> Note: Scripts 02, 04, and 06 are exploratory/diagnostic and do not need to run for the final output.

---

## Tech Stack

`Python 3.12` · `pandas` · `numpy` · `matplotlib` · `seaborn` · `statsmodels` · `requests` · `openpyxl`

---

## Author

**Samara Fernandez** — People Analytics | Data Science  
[LinkedIn](https://www.linkedin.com/in/samarafernandez) · [GitHub](https://github.com/bfernandc94)

*All data is sourced from U.S. federal government public datasets (BLS). No proprietary data was used. This project is intended for portfolio and educational purposes.*
