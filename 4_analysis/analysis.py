"""
Project : Hypertension among displaced Sudanese adults, Al Buraimi, Oman 2026
Script  : analysis.py
Author  : Abdulrahman Sirelkhatim
Date    : December 2026
Input   : 1_data/cleaned/cleaned_data.xlsx
Output  : Console tables matching the results chapter
"""

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

DATA_PATH = "1_data/cleaned/cleaned_data.xlsx"


def association(data, row, outcome):
    table = pd.crosstab(data[row], data[outcome])
    chi2, p, dof, expected = stats.chi2_contingency(table, correction=False)
    test = "Chi-square"
    if table.shape == (2, 2) and (expected < 5).any():
        p, test = stats.fisher_exact(table)[1], "Fisher"
    elif (expected < 5).mean() > 0.2:
        method = stats.PermutationMethod(n_resamples=20000, rng=1)
        p = stats.chi2_contingency(table, correction=False, method=method).pvalue
        test = "Monte Carlo"
    print(f"{row} by {outcome}: {test}, chi2({dof}) = {chi2:.2f}, p = {p:.3f}")


def odds_ratios(model):
    bounds = np.exp(model.conf_int())
    table = pd.DataFrame(
        {
            "OR": np.exp(model.params),
            "low": bounds[0],
            "high": bounds[1],
            "p": model.pvalues,
        }
    )
    print(table.drop("Intercept").round(3).to_string())


df = pd.read_excel(DATA_PATH)
n = len(df)
df["veg_5"] = (df["veg_days"] >= 5).astype(int)
df["fruit_5"] = (df["fruit_days"] >= 5).astype(int)
df["active_3"] = (df["activity_days"] >= 3).astype(int)
df["education_group"] = df["education"].replace(
    {"No formal education": "Primary or below", "Primary": "Primary or below"}
)
df["income_group"] = pd.cut(df["income_omr"], [0, 200, 400, np.inf]).astype(str)
df["residence_group"] = pd.cut(df["residence_years"], [0, 2, 5, np.inf]).astype(str)
df["bmi_group"] = pd.cut(df["bmi"], [0, 25, 30, np.inf], right=False).astype(str)
df["check_group"] = df["check_frequency_code"].map({1: 1, 2: 1, 3: 2, 4: 3, 5: 3})
df["age_50"] = (df["age"] >= 50).astype(int)

behaviour = df[
    ["smoker", "veg_days", "fruit_days", "fast_food_code", "activity_days"]
].copy()
# Fast food is reverse-scored, which gives the reported alpha
behaviour["fast_food_code"] *= -1
for name, items in [
    ("Behavioural", behaviour),
    ("Knowledge", df[["knows_complications", "measurement_important"]]),
]:
    k = items.shape[1]
    alpha = k / (k - 1) * (1 - items.var().sum() / items.sum(axis=1).var())
    print(f"{name} alpha = {alpha:.3f}")

for column in [
    "age_group",
    "gender",
    "marital_status",
    "education",
    "employment",
    "fast_food",
    "bmi_category",
    "bp_category",
    "check_frequency",
    "obstacle",
]:
    print(df[column].value_counts().to_string())
print(df[["age", "bmi", "systolic", "diastolic"]].describe().round(2).to_string())

cases = int(df["hypertension"].sum())
low, high = proportion_confint(cases, n, method="wilson")
print(f"Prevalence {cases}/{n} = {cases / n:.1%} (95% CI {low:.1%}-{high:.1%})")

for row in [
    "age_group",
    "gender",
    "marital_status",
    "education_group",
    "employment",
    "income_group",
    "residence_group",
    "smoker",
    "veg_5",
    "fruit_5",
    "fast_food",
    "active_3",
    "diabetes",
    "other_chronic",
    "family_history",
    "bmi_group",
    "check_group",
    "obstacle",
]:
    association(df, row, "hypertension")

for column in [
    "age",
    "residence_years",
    "income_omr",
    "bmi",
    "veg_days",
    "fruit_days",
    "activity_days",
]:
    yes = df.loc[df["hypertension"] == 1, column]
    no = df.loc[df["hypertension"] == 0, column]
    result = stats.ttest_ind(yes, no, equal_var=False)
    print(
        f"{column}: {yes.mean():.2f} vs {no.mean():.2f}, "
        f"t = {result.statistic:.2f}, p = {result.pvalue:.3f}"
    )

diagnosed = df[df["diagnosed"] == 1].copy()
diagnosed["medication_use"] = np.select(
    [diagnosed["on_treatment"] == 0, diagnosed["regular_medication"] == 1],
    ["None", "Regular"],
    "Irregular",
)
for row in ["medication_use", "regimen", "check_group", "age_50", "gender", "diabetes"]:
    association(diagnosed, row, "bp_controlled")

for row in ["gender", "age_group", "education_group", "hypertension", "family_history"]:
    association(df, row, "knows_complications")
for row in ["hypertension", "education_group", "knows_complications"]:
    association(df, row, "measurement_important")

continuous = [
    "age",
    "residence_years",
    "income_omr",
    "bmi",
    "veg_days",
    "fruit_days",
    "activity_days",
    "systolic",
    "diastolic",
]
print(df[continuous].corr("spearman").round(2).to_string())

predictors = (
    "C(age_group) + C(gender, Treatment('Male'))"
    " + C(marital_status, Treatment('Single'))"
    " + C(employment, Treatment('Employed'))"
    " + fruit_5 + diabetes + other_chronic + family_history"
)
model = smf.logit(f"hypertension ~ {predictors} + bmi", df).fit(disp=0)
nagelkerke = (1 - np.exp(2 * (model.llnull - model.llf) / n)) / (
    1 - np.exp(2 * model.llnull / n)
)
print(f"LR chi2({model.df_model:.0f}) = {model.llr:.2f}, R2 = {nagelkerke:.3f}")
odds_ratios(model)

quadratic = smf.logit(f"hypertension ~ {predictors} + bmi + I(bmi**2)", df)
print(f"BMI quadratic term p = {quadratic.fit(disp=0).pvalues['I(bmi ** 2)']:.3f}")
categorical = smf.logit(f"hypertension ~ {predictors} + C(bmi_group)", df)
odds_ratios(categorical.fit(disp=0))
