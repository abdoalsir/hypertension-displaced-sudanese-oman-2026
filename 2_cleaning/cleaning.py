"""
Project : Hypertension among displaced Sudanese adults, Al Buraimi, Oman 2026
Script  : cleaning.py
Author  : Abdulrahman Sirelkhatim
Date    : December 2026
Input   : 1_data/raw/raw_data.xlsx
Output  : 1_data/cleaned/cleaned_data.xlsx
"""

from pathlib import Path

import pandas as pd

RAW_PATH = "1_data/raw/raw_data.xlsx"
OUTPUT_PATH = "1_data/cleaned/cleaned_data.xlsx"

# new column: prefix of the column header in the data entry sheet
NUMERIC = {
    "study_id": "Study ID",
    "age": "Q1 Age",
    "gender_code": "Q2 Gender",
    "marital_code": "Q3 Marital",
    "residence_years": "Q4 Residence",
    "education_code": "Q5 Education",
    "income_omr": "Q6 Income",
    "employment_code": "Q7 Employment",
    "smoker": "Q8 Smoker",
    "alcohol": "Q9 Alcohol",
    "veg_days": "Q10 Veg",
    "fruit_days": "Q11 Fruit",
    "fast_food_code": "Q12 Fast",
    "activity_days": "Q13 PA",
    "prior_htn": "Q14 Prior",
    "htn_medication": "Q15 HTN",
    "regular_medication": "Q17 Regular",
    "diabetes": "Q18 Diabetes",
    "other_chronic": "Q19 Other",
    "family_history": "Q20 FHx",
    "height_cm": "Q21 Height",
    "weight_kg": "Q22 Weight",
    "systolic": "Q23 Systolic",
    "diastolic": "Q23 Diastolic",
    "ever_checked": "Q24 Ever",
    "check_frequency_code": "Q25 BP",
    "knows_complications": "Q26 knowledge",
    "measurement_important": "Q27 Importance",
    "obstacle_code": "Q28 Obstacles",
}

LABELS = {
    "gender": ("gender_code", ["Male", "Female"]),
    "marital_status": ("marital_code", ["Single", "Married", "Widowed/divorced"]),
    "education": (
        "education_code",
        ["No formal education", "Primary", "Secondary", "Higher education"],
    ),
    "employment": ("employment_code", ["Employed", "Unemployed", "Student", "Other"]),
    "fast_food": ("fast_food_code", ["Never", "Occasionally", "Frequently"]),
    "check_frequency": (
        "check_frequency_code",
        ["Never", "Once a year", "Every 6 months", "Monthly", "Weekly"],
    ),
    "obstacle": (
        "obstacle_code",
        [
            "Cost",
            "Lack of time",
            "Do not know where",
            "Not important",
            "Others",
        ],
    ),
}

DRUG_CLASSES = {
    "drug_ccb": "amlod|amlop|exforge|lotevan|lotivan|sevikar",
    "drug_arb": "diovan|candesart|candisart|candistant|micardis|exforge|lotevan"
    "|lotivan|sevikar|valsartan",
    "drug_diuretic": "hct|hydrochl|co diovan",
    "drug_acei": "lisinopril|lisopril|lismpril",
    "drug_beta_blocker": "concor",
}


def find_column(frame, prefix):
    hits = [
        col for col in frame.columns if col.startswith(prefix + " ") or col == prefix
    ]
    assert len(hits) == 1, f"{prefix!r} matched {len(hits)} columns"
    return frame[hits[0]]


raw = pd.read_excel(RAW_PATH, sheet_name=0)

df = pd.DataFrame()
for name, prefix in NUMERIC.items():
    # "-" marks not applicable; one smoker entry has a stray backtick
    values = find_column(raw, prefix).astype(str).str.strip(" `").replace("-", None)
    df[name] = pd.to_numeric(values)

# Three entries use 0, which the coding guide does not define; counted as "Never"
df["check_frequency_code"] = df["check_frequency_code"].replace(0, 1)

for name, (source, levels) in LABELS.items():
    df[name] = df[source].map(dict(enumerate(levels, 1)))
    assert df[name].notna().all(), f"{source}: unmapped value"

medication = find_column(raw, "Q16 Medication").astype(str).str.strip()
on_drug = medication.ne("-")
for name, pattern in DRUG_CLASSES.items():
    df[name] = medication.str.lower().str.contains(pattern).astype(int)
    df.loc[~on_drug, name] = 0
classes = df[list(DRUG_CLASSES)].sum(axis=1)

df["bmi"] = df["weight_kg"] / (df["height_cm"] / 100) ** 2
df["bmi_category"] = pd.cut(
    df["bmi"],
    [0, 18.5, 25, 30, 200],
    right=False,
    labels=["Underweight", "Normal", "Overweight", "Obese"],
).astype(str)
df["age_group"] = pd.cut(
    df["age"],
    [18, 30, 40, 50, 60, 200],
    right=False,
    labels=["18-29", "30-39", "40-49", "50-59", "60+"],
).astype(str)

# One participant on treatment answered "No" to Q14 and counts as diagnosed
df["diagnosed"] = ((df["prior_htn"] == 1) | (df["htn_medication"] == 1)).astype(int)
df["on_treatment"] = (df["htn_medication"] == 1).astype(int)
raised = (df["systolic"] >= 140) | (df["diastolic"] >= 90)
df["hypertension"] = ((df["diagnosed"] == 1) | raised).astype(int)
df["newly_detected"] = ((df["diagnosed"] == 0) & raised).astype(int)
df["bp_controlled"] = (~raised).astype(int)
df["regimen"] = None
df.loc[on_drug & (classes == 1), "regimen"] = "Monotherapy"
df.loc[on_drug & (classes > 1), "regimen"] = "Combination"

df["bp_category"] = "Normal"
df.loc[(df["systolic"] >= 130) | (df["diastolic"] >= 85), "bp_category"] = "High-normal"
df.loc[raised, "bp_category"] = "Grade 1"
grade_2 = (df["systolic"] >= 160) | (df["diastolic"] >= 100)
df.loc[grade_2, "bp_category"] = "Grade 2"

Path(OUTPUT_PATH).parent.mkdir(parents=True, exist_ok=True)
df.to_excel(OUTPUT_PATH, sheet_name="cleaned_data", index=False)
prevalence = df["hypertension"].mean()
print(f"Saved {OUTPUT_PATH}: {df.shape}, hypertension prevalence {prevalence:.1%}")
