# Hypertension and Its Determinants Among Displaced Sudanese

## Al Buraimi City, Sultanate of Oman – 2026

**Study type:** Descriptive cross-sectional community-based study

**Degree level:** MD (Clinical Medical Doctorate — Family Medicine, Sudan Medical Specializations Board)

**Institution:** Sudanese Community Club, Al Buraimi City, Oman

**Sample size:** N = 258 adults

**Data analyst:** Abdulrahman Sirelkhatim

---

## Background

Hypertension is a leading modifiable risk factor for cardiovascular disease, stroke and kidney disease, and it
often goes unnoticed until complications appear. Displacement can add economic hardship, stress and interrupted
access to care.

Little was known about hypertension among Sudanese communities displaced to the Gulf. This study measured its
proportion, determinants and management among Sudanese adults in Al Buraimi City.

## Objectives

- Measure the proportion of hypertension among displaced Sudanese adults
- Identify its sociodemographic, behavioral and clinical determinants
- Assess hypertension management
- Assess knowledge and attitudes about hypertension

## Study Design & Methods

| Component | Detail |
|-----------|--------|
| Design | Descriptive cross-sectional, community-based |
| Setting | Voluntary screening clinic at the Sudanese Community Club |
| Population | Displaced Sudanese adults aged 18 years and above (781 adults) |
| Sample size | N = 258 |
| Sampling | Non-probability convenience sampling |
| Data collection | Interviewer-administered questionnaire adapted from WHO STEPS, with measurements |
| Outcome | BP of 140/90 mmHg or higher, previous diagnosis or antihypertensive medication |

**Technical suite:**

| Tool | Purpose |
|------|---------|
| Python (pandas) | Data cleaning |
| Python (SciPy, statsmodels) | Statistical analysis |
| Python (matplotlib, seaborn) | Figure generation |
| Jupyter Notebook | Data quality review and sensitivity analysis |

**Statistical methods:**

- Descriptive statistics and prevalence with 95% confidence interval
- Cronbach's alpha
- Chi-square, Fisher's exact and Monte Carlo exact tests
- Welch's t-test and Spearman rank correlation
- Multivariable binary logistic regression

## Dataset

| File | Description |
|------|-------------|
| `1_data/raw/raw_data.xlsx` | Data entry sheet from paper questionnaires, one header row (not published) |
| `1_data/cleaned/cleaned_data.xlsx` | One row per participant with labels, codes and derived variables |

> **Privacy note:** Raw data and free-text entries are not published. Participants are identified by study
> number only.

## Repository Structure

```text
hypertension-displaced-sudanese-oman-2026/
├── README.md
├── .gitignore
├── .ls-lint.yml
├── .markdownlint.yml
├── .markdownlintignore
├── .github/
│   └── workflows/
│       └── ci-checks.yml
├── 1_data/
│   ├── raw/                  (excluded from version control)
│   └── cleaned/
│       └── cleaned_data.xlsx
├── 2_cleaning/
│   └── cleaning.py
├── 3_notebooks/
│   └── exploratory_analysis.ipynb
├── 4_analysis/
│   ├── analysis.py
│   └── figures.py
├── 5_figures/
└── 6_docs/
    └── results_chapter.docx
```

## Key Results

### Prevalence and management

| Measure | Result |
|---------|--------|
| Hypertension | 133/258, 51.6% (95% CI 45.5–57.6) |
| Previously diagnosed, among those with hypertension | 92/133 (69.2%) |
| Newly detected | 41/133 (30.8%) |
| On medication, among diagnosed | 63/92 (68.5%) |
| Controlled on treatment, among those treated | 21/63 (33.3%) |

### Bivariate associations with hypertension

| Factor | Test statistic | p-value |
|--------|----------------|---------|
| Age group | χ²(4) = 32.01 | < 0.001 |
| Diabetes | χ²(1) = 18.16 | < 0.001 |
| Family history | χ²(1) = 16.73 | < 0.001 |
| BMI category | χ²(2) = 22.10 | < 0.001 |
| Employment | χ²(3) = 16.78 | < 0.001 |
| Marital status | χ²(2) = 12.55 | 0.002 |
| Other chronic disease | χ²(1) = 6.92 | 0.009 |

### Adjusted odds of hypertension

Model χ²(15) = 81.44, p < 0.001, Nagelkerke R² = 0.361.

| Predictor | Adjusted OR | 95% CI | p-value |
|-----------|-------------|--------|---------|
| Diabetes | 4.62 | 1.74–12.30 | 0.002 |
| Family history | 2.73 | 1.49–5.00 | 0.001 |
| Fruit on 5 or more days a week | 2.10 | 1.11–3.96 | 0.023 |

## Selected Figures

**Hypertension care cascade**
![Care cascade](5_figures/fig03_care_cascade.png)

**Prevalence by clinical factors**
![Clinical factors](5_figures/fig07_prevalence_by_clinical_factors.png)

**Adjusted odds ratios**
![Forest plot](5_figures/fig09_hypertension_forest_plot.png)

## Limitations

- **Sampling:** Convenience recruitment at a voluntary screening clinic may over-represent people concerned
  about their blood pressure.
- **Design:** Cross-sectional data cannot establish causes. Higher fruit intake may follow a diagnosis.
- **Inclusion criterion:** 20 participants report less than one year of residence. Without them, fruit intake is
  no longer significant (p = 0.119).
- **Extreme value:** One BMI of 73.8 is retained. Without it, continuous BMI becomes significant (p = 0.010).
- **Reliability:** Cronbach's alpha was low (behavioral 0.39, knowledge and attitudes 0.47), so these items
  should not be read as scales.

## Files

| Script | Purpose |
|--------|---------|
| `2_cleaning/cleaning.py` | Reads the data entry sheet, codes variables and derives outcomes |
| `3_notebooks/exploratory_analysis.ipynb` | Data quality checks and sensitivity analysis |
| `4_analysis/analysis.py` | Reproduces the statistical results |
| `4_analysis/figures.py` | Generates the 9 figures |

---

**Data analyst:** *Abdulrahman Sirelkhatim | Analysis conducted 2026*
