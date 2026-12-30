"""
Project : Hypertension among displaced Sudanese adults, Al Buraimi, Oman 2026
Script  : figures.py
Author  : Abdulrahman Sirelkhatim
Date    : December 2026
Input   : 1_data/cleaned/cleaned_data.xlsx
Output  : 5_figures/
    fig01_hypertension_status.png
    fig02_blood_pressure_category.png
    fig03_care_cascade.png
    fig04_knowledge_and_attitude.png
    fig05_obstacles_to_measurement.png
    fig06_prevalence_by_age_and_sex.png
    fig07_prevalence_by_clinical_factors.png
    fig08_correlation_matrix.png
    fig09_hypertension_forest_plot.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

DATA_PATH = "1_data/cleaned/cleaned_data.xlsx"
FIGURES_DIR = Path("5_figures")
NAVY = "#1B3A6B"

sns.set_theme(style="ticks")
plt.rcParams.update(
    {
        "font.family": "Times New Roman",
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, dpi=300, bbox_inches="tight")
    plt.close(fig)


def donut(counts, title, name):
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        pctdistance=0.8,
        startangle=90,
        wedgeprops={"width": 0.4, "edgecolor": "white"},
    )
    ax.set_title(title)
    save(fig, name)


def bar(counts, total, title, name):
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(counts.index.astype(str), counts.values, color=NAVY)
    ax.bar_label(bars, [f"{v} ({v / total:.1%})" for v in counts], padding=3)
    ax.invert_yaxis()
    ax.set_xlim(0, counts.max() * 1.25)
    ax.set(title=title, xlabel="Participants")
    save(fig, name)


def prevalence(ax, data, column, order, title):
    percent = data.groupby(column)["hypertension"].mean().reindex(order) * 100
    bars = ax.bar([str(v) for v in order], percent, color=NAVY)
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.set_ylim(0, 105)
    ax.set(title=title, ylabel="Hypertension (%)")


FIGURES_DIR.mkdir(exist_ok=True)
df = pd.read_excel(DATA_PATH)
n = len(df)
cases = df[df["hypertension"] == 1]

status = df["hypertension"].map({1: "Hypertension", 0: "No hypertension"})
donut(
    status.value_counts(),
    f"Hypertension status (n = {n})",
    "fig01_hypertension_status.png",
)
categories = ["Normal", "High-normal", "Grade 1", "Grade 2"]
bar(
    df["bp_category"].value_counts().reindex(categories),
    n,
    "Measured blood pressure category",
    "fig02_blood_pressure_category.png",
)

treated = cases["on_treatment"] == 1
cascade = pd.Series(
    {
        "Hypertension": len(cases),
        "Aware of diagnosis": cases["diagnosed"].sum(),
        "On treatment": treated.sum(),
        "Takes medication regularly": (cases["regular_medication"] == 1).sum(),
        "Controlled on treatment": (treated & (cases["bp_controlled"] == 1)).sum(),
    }
)
bar(cascade, len(cases), "Hypertension care cascade", "fig03_care_cascade.png")

practice = pd.Series(
    {
        "Knows complications": df["knows_complications"].sum(),
        "Considers measurement important": df["measurement_important"].sum(),
        "Ever had blood pressure checked": df["ever_checked"].sum(),
        "Checks at least every six months": (df["check_frequency_code"] >= 3).sum(),
    }
)
bar(practice, n, "Knowledge, attitude and practice", "fig04_knowledge_and_attitude.png")
bar(
    df["obstacle"].value_counts(),
    n,
    "Main obstacle to measuring blood pressure",
    "fig05_obstacles_to_measurement.png",
)

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
ages = ["18-29", "30-39", "40-49", "50-59", "60+"]
prevalence(axes[0], df, "age_group", ages, "By age group")
prevalence(axes[1], df, "gender", ["Male", "Female"], "By sex")
save(fig, "fig06_prevalence_by_age_and_sex.png")

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
df["bmi_group"] = df["bmi_category"].replace(
    {"Underweight": "<25", "Normal": "<25", "Overweight": "25-29.9", "Obese": "30+"}
)
df["diabetes_label"] = df["diabetes"].map({0: "No", 1: "Yes"})
df["family_label"] = df["family_history"].map({0: "No", 1: "Yes"})
prevalence(axes[0], df, "bmi_group", ["<25", "25-29.9", "30+"], "By BMI")
prevalence(axes[1], df, "diabetes_label", ["No", "Yes"], "By diabetes")
prevalence(axes[2], df, "family_label", ["No", "Yes"], "By family history")
save(fig, "fig07_prevalence_by_clinical_factors.png")

columns = {
    "age": "Age",
    "residence_years": "Residence years",
    "income_omr": "Income",
    "bmi": "BMI",
    "veg_days": "Vegetable days",
    "fruit_days": "Fruit days",
    "activity_days": "Activity days",
    "systolic": "Systolic BP",
    "diastolic": "Diastolic BP",
}
matrix = df[list(columns)].rename(columns=columns).corr("spearman")
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(matrix, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=ax)
ax.set_title("Spearman correlation matrix")
save(fig, "fig08_correlation_matrix.png")

# OR and 95% CI from logistic regression output (Table 15 in results)
odds = pd.DataFrame(
    [
        ("Age 30-39 (vs 18-29)", 1.03, 0.33, 3.18),
        ("Age 40-49", 1.20, 0.36, 3.95),
        ("Age 50-59", 0.78, 0.22, 2.78),
        ("Age 60+", 4.65, 0.97, 22.25),
        ("Female", 0.53, 0.26, 1.10),
        ("Married (vs single)", 0.94, 0.34, 2.59),
        ("Widowed or divorced", 3.64, 0.77, 17.24),
        ("Unemployed (vs employed)", 1.56, 0.63, 3.85),
        ("Student", 0.09, 0.01, 1.01),
        ("Other employment", 1.25, 0.54, 2.88),
        ("Fruit 5+ days a week", 2.10, 1.11, 3.96),
        ("Diabetes", 4.62, 1.74, 12.30),
        ("Other chronic disease", 2.29, 0.78, 6.72),
        ("Family history", 2.73, 1.49, 5.00),
        ("BMI (per unit)", 1.05, 0.997, 1.10),
    ],
    columns=["predictor", "or", "low", "high"],
)
fig, ax = plt.subplots(figsize=(9, 7))
ax.errorbar(
    odds["or"],
    odds["predictor"],
    xerr=[odds["or"] - odds["low"], odds["high"] - odds["or"]],
    fmt="o",
    color=NAVY,
    capsize=3,
)
ax.axvline(1, color="grey", linestyle="--")
ax.set_xscale("log")
ax.set_xticks(
    [0.01, 0.1, 0.5, 1, 2, 5, 20], ["0.01", "0.1", "0.5", "1", "2", "5", "20"]
)
ax.invert_yaxis()
ax.set(title="Adjusted odds of hypertension", xlabel="Odds ratio (95% CI, log scale)")
save(fig, "fig09_hypertension_forest_plot.png")

print(f"Saved 9 figures to {FIGURES_DIR} (N = {n})")
