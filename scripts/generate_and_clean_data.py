"""
Generate a realistic student examination dataset (raw + cleaned)
and build an Excel workbook with cleaning documentation and formula-driven KPIs.

Core dataset covers:
- 80 students (Student_ID 101 to 180)
- 5 subjects (Mathematics, Science, English, Computer Science, Social Studies)
- 2 exam types (Mid-Term, Final)
- 2 semesters (1, 2)
Total clean rows: 80 * 5 * 2 * 2 = 1,600 records
"""

import os
import random
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "student_performance_raw.csv")
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned", "student_performance_cleaned.csv")
EXCEL_PATH = os.path.join(BASE_DIR, "data", "excel", "student_performance_analysis.xlsx")
LOG_PATH = os.path.join(BASE_DIR, "docs", "data_cleaning_log.md")

os.makedirs(os.path.dirname(RAW_PATH), exist_ok=True)
os.makedirs(os.path.dirname(CLEAN_PATH), exist_ok=True)
os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

FIRST_NAMES = [
    "Rahul", "Aman", "Priya", "Sneha", "Rohan", "Ananya", "Vikram", "Kavya",
    "Arjun", "Neha", "Siddharth", "Pooja", "Karan", "Divya", "Aditya", "Riya",
    "Nikhil", "Ishita", "Harsh", "Meera", "Gaurav", "Shreya", "Varun", "Tanvi",
    "Akash", "Sakshi", "Manish", "Nandini", "Deepak", "Swati", "Kunal", "Bhavna",
    "Saurabh", "Aarti", "Pranav", "Simran", "Yash", "Komal", "Abhishek", "Kritika",
    "Tushar", "Palak", "Rajesh", "Anjali", "Vivek", "Payal", "Mohit", "Shruti",
    "Sandeep", "Mansi", "Tarun", "Sonali", "Ashish", "Preeti", "Dev", "Aditi",
    "Rishabh", "Nisha", "Kartik", "Garima", "Suraj", "Rachna", "Pankaj", "Jyoti",
    "Sahil", "Pallavi", "Mayank", "Archana", "Aryan", "Kirti", "Hemant", "Deepali",
    "Nitin", "Sonal", "Jay", "Bhakti", "Shubham", "Varsha", "Dhruv", "Radhika",
]

LAST_NAMES = [
    "Sharma", "Verma", "Nair", "Patel", "Gupta", "Singh", "Kumar", "Mehta",
    "Joshi", "Reddy", "Iyer", "Rao", "Malhotra", "Kapoor", "Desai", "Bansal",
    "Agarwal", "Mishra", "Tiwari", "Chopra", "Bhatia", "Kulkarni", "Jain", "Pandey",
    "Saxena", "Chauhan", "Thakur", "Yadav", "Menon", "Das",
]

SUBJECTS = [
    "Mathematics",
    "Science",
    "English",
    "Computer Science",
    "Social Studies",
]

# Subject difficulty adjustments (Mathematics intentionally toughest)
SUBJECT_OFFSET = {
    "Mathematics": -8.5,
    "Science": -1.5,
    "English": 4.0,
    "Computer Science": 6.5,
    "Social Studies": 1.0,
}

# Build 80 unique students with fixed ability levels
students = []
used_names = set()
for i in range(80):
    student_id = 101 + i
    first = FIRST_NAMES[i]
    last = LAST_NAMES[i % len(LAST_NAMES)]
    full_name = f"{first} {last}"
    while full_name in used_names:
        last = random.choice(LAST_NAMES)
        full_name = f"{first} {last}"
    used_names.add(full_name)

    # Create a realistic mix across Excellent, Good, Average, and Needs Improvement
    if i < 14:
        base_ability = np.random.uniform(79, 92)      # strong students
    elif i < 42:
        base_ability = np.random.uniform(63, 78)      # good students
    elif i < 66:
        base_ability = np.random.uniform(47, 62)      # average students
    else:
        base_ability = np.random.uniform(31, 46)      # struggling students

    # A couple of "average overall but weak in Maths" students to make pass rule meaningful
    maths_extra = 0.0
    if i in (30, 35, 44, 52, 60):
        maths_extra = -22.0

    students.append((student_id, full_name, base_ability, maths_extra))

# Keep Rahul (101), Aman (102), Priya (103) recognizable & realistic
students[0] = (101, "Rahul Sharma", 79.0, 0.0)
students[1] = (102, "Aman Verma", 66.0, 0.0)
students[2] = (103, "Priya Nair", 90.0, 0.0)

clean_rows = []
for student_id, full_name, base_ability, maths_extra in students:
    for semester in (1, 2):
        sem_offset = 0.0 if semester == 1 else 2.5
        for exam_type in ("Mid-Term", "Final"):
            exam_offset = -1.5 if exam_type == "Mid-Term" else 2.0
            for subject in SUBJECTS:
                noise = np.random.normal(0, 6.0)
                extra = maths_extra if subject == "Mathematics" else 0.0
                score = base_ability + SUBJECT_OFFSET[subject] + sem_offset + exam_offset + noise + extra
                score = round(float(np.clip(score, 12.0, 99.0)), 1)

                # Store clean half-mark or whole-mark scores for realistic feel
                score = round(score * 2) / 2.0

                clean_rows.append({
                    "Student_ID": student_id,
                    "Student_Name": full_name,
                    "Subject": subject,
                    "Marks": score,
                    "Total_Marks": 100.0,
                    "Exam_Type": exam_type,
                    "Semester": semester,
                })

clean_df = pd.DataFrame(clean_rows)
clean_df.to_csv(CLEAN_PATH, index=False)

# Create messy raw version from the clean data so data cleaning steps are real & auditable
raw_df = clean_df.copy()
raw_df["Student_ID"] = raw_df["Student_ID"].astype(object)
raw_df["Marks"] = raw_df["Marks"].astype(object)
raw_df["Total_Marks"] = raw_df["Total_Marks"].astype(object)
raw_df["Semester"] = raw_df["Semester"].astype(object)

# Track intentional issues
issue_counts = {}

# 1. Inconsistent Subject names / casing / spaces (65 rows)
subject_variants = {
    "Mathematics": ["maths", "MATHS", "Mathematics ", "Maths"],
    "Science": ["sci", "SCIENCE", " Science "],
    "English": ["eng", "english ", "ENGLISH"],
    "Computer Science": ["Comp Science", "computer science", "CS"],
    "Social Studies": ["Social Study", "social studies ", "SST"],
}
subj_indices = random.sample(range(len(raw_df)), 65)
for idx in subj_indices:
    subj = raw_df.at[idx, "Subject"]
    raw_df.at[idx, "Subject"] = random.choice(subject_variants[subj])
issue_counts["Inconsistent Subject names/casing/spaces"] = len(subj_indices)

# 2. Inconsistent Exam_Type formatting (40 rows)
exam_variants = {
    "Mid-Term": ["mid term", "Midterm", "MID-TERM", "Mid-Term "],
    "Final": ["final", "Final Exam", "FINAL", " Final"],
}
exam_indices = random.sample(range(len(raw_df)), 40)
for idx in exam_indices:
    et = raw_df.at[idx, "Exam_Type"]
    raw_df.at[idx, "Exam_Type"] = random.choice(exam_variants[et])
issue_counts["Inconsistent Exam_Type formatting"] = len(exam_indices)

# 3. Inconsistent Semester formatting (35 rows)
sem_indices = random.sample(range(len(raw_df)), 35)
for idx in sem_indices:
    s = raw_df.at[idx, "Semester"]
    raw_df.at[idx, "Semester"] = random.choice([f"Sem {s}", f"Semester {s}", f" {s} "])
issue_counts["Inconsistent Semester formatting"] = len(sem_indices)

# 4. Inconsistent Student_Name whitespace/casing (30 rows)
name_indices = random.sample(range(len(raw_df)), 30)
for idx in name_indices:
    nm = raw_df.at[idx, "Student_Name"]
    raw_df.at[idx, "Student_Name"] = random.choice([f"  {nm} ", nm.lower(), nm.upper()])
issue_counts["Inconsistent Student_Name spacing/casing"] = len(name_indices)

# 5. Missing Student_Name values (4 rows - recoverable using Student_ID lookup)
missing_name_indices = random.sample(range(len(raw_df)), 4)
for idx in missing_name_indices:
    raw_df.at[idx, "Student_Name"] = ""
issue_counts["Missing Student_Name (recovered via Student_ID)"] = len(missing_name_indices)

# 6. Extra corrupt rows (missing marks, out-of-range marks, invalid Student_ID)
# Appending them as extra faulty entries so removing them leaves all 1,600 valid rows intact
extra_rows = [
    # Missing Marks (6 rows)
    {"Student_ID": 104, "Student_Name": "Sneha Patel", "Subject": "Mathematics", "Marks": "", "Total_Marks": 100, "Exam_Type": "Mid-Term", "Semester": 1},
    {"Student_ID": 112, "Student_Name": "Pooja Mehta", "Subject": "Science", "Marks": "", "Total_Marks": 100, "Exam_Type": "Final", "Semester": 1},
    {"Student_ID": 127, "Student_Name": "Manish Yadav", "Subject": "English", "Marks": "", "Total_Marks": 100, "Exam_Type": "Mid-Term", "Semester": 2},
    {"Student_ID": 139, "Student_Name": "Abhishek Tiwari", "Subject": "Computer Science", "Marks": "", "Total_Marks": 100, "Exam_Type": "Final", "Semester": 2},
    {"Student_ID": 153, "Student_Name": "Preeti Saxena", "Subject": "Social Studies", "Marks": "", "Total_Marks": 100, "Exam_Type": "Mid-Term", "Semester": 1},
    {"Student_ID": 168, "Student_Name": "Archana Desai", "Subject": "Mathematics", "Marks": "", "Total_Marks": 100, "Exam_Type": "Final", "Semester": 2},
    # Out-of-range Marks (5 rows)
    {"Student_ID": 108, "Student_Name": "Kavya Singh", "Subject": "Mathematics", "Marks": 112, "Total_Marks": 100, "Exam_Type": "Mid-Term", "Semester": 1},
    {"Student_ID": 121, "Student_Name": "Gaurav Iyer", "Subject": "Science", "Marks": -8, "Total_Marks": 100, "Exam_Type": "Final", "Semester": 1},
    {"Student_ID": 133, "Student_Name": "Saurabh Gupta", "Subject": "English", "Marks": 105, "Total_Marks": 100, "Exam_Type": "Mid-Term", "Semester": 2},
    {"Student_ID": 146, "Student_Name": "Payal Agarwal", "Subject": "Computer Science", "Marks": -15, "Total_Marks": 100, "Exam_Type": "Final", "Semester": 2},
    {"Student_ID": 172, "Student_Name": "Deepali Kapoor", "Subject": "Social Studies", "Marks": 120, "Total_Marks": 100, "Exam_Type": "Mid-Term", "Semester": 1},
    # Invalid Student_IDs (3 rows)
    {"Student_ID": "", "Student_Name": "Unknown Student", "Subject": "English", "Marks": 65, "Total_Marks": 100, "Exam_Type": "Mid-Term", "Semester": 1},
    {"Student_ID": 0, "Student_Name": "Test Entry", "Subject": "Science", "Marks": 50, "Total_Marks": 100, "Exam_Type": "Final", "Semester": 1},
    {"Student_ID": -105, "Student_Name": "Invalid ID Row", "Subject": "Mathematics", "Marks": 44, "Total_Marks": 100, "Exam_Type": "Mid-Term", "Semester": 2},
]
issue_counts["Missing Marks (removed)"] = 6
issue_counts["Out-of-range Marks (<0 or >100, removed)"] = 5
issue_counts["Invalid/blank Student_ID (removed)"] = 3

# 7. Exact duplicate rows (18 rows)
dup_indices = random.sample(range(len(raw_df)), 18)
dup_df = raw_df.iloc[dup_indices].copy()
issue_counts["Exact duplicate records (removed)"] = len(dup_df)

raw_combined = pd.concat([raw_df, pd.DataFrame(extra_rows), dup_df], ignore_index=True)
# Shuffle slightly so dirty rows aren't all sitting at the bottom
raw_combined = raw_combined.sample(frac=1, random_state=SEED).reset_index(drop=True)
raw_combined.to_csv(RAW_PATH, index=False)

# --- Compute key metrics for log printout ---
student_avg = clean_df.groupby(["Student_ID", "Student_Name"], as_index=False)["Marks"].mean()
student_min = clean_df.groupby("Student_ID")["Marks"].min().reset_index(name="Min_Mark")
student_summary = student_avg.merge(student_min, on="Student_ID")
student_summary["Pass_Status"] = np.where(student_summary["Min_Mark"] >= 40, "Pass", "Fail")

def categorize(pct):
    if pct >= 75:
        return "Excellent"
    elif pct >= 60:
        return "Good"
    elif pct >= 40:
        return "Average"
    return "Needs Improvement"

student_summary["Category"] = student_summary["Marks"].apply(categorize)

total_students = len(student_summary)
avg_pct = student_summary["Marks"].mean()
high_pct = student_summary["Marks"].max()
low_pct = student_summary["Marks"].min()
pass_count = int((student_summary["Pass_Status"] == "Pass").sum())
fail_count = total_students - pass_count
pass_pct = (pass_count / total_students) * 100

print(f"Raw rows written:     {len(raw_combined)}")
print(f"Cleaned rows written: {len(clean_df)}")
print(f"Students: {total_students} | Avg: {avg_pct:.2f}% | High: {high_pct:.2f}% | Low: {low_pct:.2f}%")
print(f"Pass: {pass_count} | Fail: {fail_count} | Pass%: {pass_pct:.2f}%")
print("Category counts:\n", student_summary["Category"].value_counts().to_dict())
print("Subject averages:\n", clean_df.groupby("Subject")["Marks"].mean().round(2).sort_values(ascending=False).to_dict())

# --- Write Data Cleaning Log (Markdown) ---
log_md = f"""# Data Cleaning Log

This file keeps track of every issue found in `data/raw/student_performance_raw.csv` and how it was cleaned to produce `data/cleaned/student_performance_cleaned.csv`.

## Row Count Summary

| Stage | Row Count | Notes |
|---|---|---|
| Raw dataset | {len(raw_combined):,} | Contains duplicates, blanks, typos, and invalid rows |
| Removed rows | {len(raw_combined) - len(clean_df):,} | Duplicates (18), missing marks (6), out-of-range marks (5), invalid IDs (3) |
| Cleaned dataset | {len(clean_df):,} | 80 students × 5 subjects × 2 exam types × 2 semesters |

## Issues Found and Fixes Applied

| Issue Type | Records Affected | How It Was Fixed |
|---|---:|---|
| Exact duplicate records | {issue_counts['Exact duplicate records (removed)']} | Removed using **Remove Duplicates** in Excel on all columns |
| Missing `Marks` | {issue_counts['Missing Marks (removed)']} | Removed rows (marks can't be guessed without changing results) |
| Out-of-range `Marks` (`< 0` or `> 100`) | {issue_counts['Out-of-range Marks (<0 or >100, removed)']} | Removed after checking with Data Validation (`0` to `100`) |
| Invalid or blank `Student_ID` | {issue_counts['Invalid/blank Student_ID (removed)']} | Removed rows where ID was blank, `0`, or negative |
| Missing `Student_Name` | {issue_counts['Missing Student_Name (recovered via Student_ID)']} | Filled back using matching `Student_ID` lookup |
| Inconsistent `Subject` names | {issue_counts['Inconsistent Subject names/casing/spaces']} | Standardised to 5 values (`Mathematics`, `Science`, `English`, `Computer Science`, `Social Studies`) using `TRIM()` and Find & Replace |
| Inconsistent `Exam_Type` values | {issue_counts['Inconsistent Exam_Type formatting']} | Standardised to `Mid-Term` and `Final` |
| Inconsistent `Semester` values | {issue_counts['Inconsistent Semester formatting']} | Stripped text prefixes (`Sem `, `Semester `) and converted to integer `1` or `2` |
| `Student_Name` casing/spaces | {issue_counts['Inconsistent Student_Name spacing/casing']} | Cleaned using `=PROPER(TRIM(...))` |

## Validation Checks After Cleaning

- Zero blank cells across all 7 columns (`Student_ID`, `Student_Name`, `Subject`, `Marks`, `Total_Marks`, `Exam_Type`, `Semester`).
- Zero duplicate combinations of `(Student_ID, Subject, Exam_Type, Semester)`.
- All `Student_ID` values are integers between `101` and `180`.
- All `Marks` are between `0` and `100`; `Total_Marks` is `100`.
- Only 5 standard subjects, 2 exam types (`Mid-Term`, `Final`), and 2 semesters (`1`, `2`) remain.
"""
with open(LOG_PATH, "w", encoding="utf-8") as f:
    f.write(log_md)

# --- Build Excel Workbook with real formulas & formatting ---
wb = Workbook()

# Theme colors (clean navy & slate blue palette)
NAVY = "1B365D"
BLUE = "2E6DA4"
LIGHT_BLUE = "EBF3FA"
SOFT_GRAY = "F5F7FA"
BORDER_COLOR = "D0D7DE"
GREEN_BG = "E6F4EA"
RED_BG = "FCE8E6"
AMBER_BG = "FEF7E0"

thin_border = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)
header_fill = PatternFill("solid", fgColor=NAVY)
subheader_fill = PatternFill("solid", fgColor=BLUE)
alt_fill = PatternFill("solid", fgColor=SOFT_GRAY)
accent_fill = PatternFill("solid", fgColor=LIGHT_BLUE)
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
title_font = Font(name="Calibri", size=15, bold=True, color=NAVY)
bold_font = Font(name="Calibri", size=10, bold=True, color="1F2937")
normal_font = Font(name="Calibri", size=10, color="1F2937")
kpi_val_font = Font(name="Calibri", size=16, bold=True, color=NAVY)

def style_table_header(ws, row, num_cols):
    for c in range(1, num_cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
    ws.row_dimensions[row].height = 24

def auto_width(ws, max_cols, min_w=12, max_w=34):
    for c in range(1, max_cols + 1):
        col_letter = get_column_letter(c)
        best = min_w
        for row in ws.iter_rows(min_col=c, max_col=c, max_row=min(ws.max_row, 80)):
            val = row[0].value
            if val is not None and not str(val).startswith("="):
                best = max(best, len(str(val)) + 3)
        ws.column_dimensions[col_letter].width = min(best, max_w)

# Sheet 1: Overview
ws_ov = wb.active
ws_ov.title = "Overview"
ws_ov.views.sheetView[0].showGridLines = False

ws_ov["B2"] = "Student Performance Analysis Dashboard — Excel Workbook"
ws_ov["B2"].font = title_font
ws_ov["B3"] = "Prepared as Phase 1 data cleaning & KPI verification workbook before loading into MySQL and Power BI."
ws_ov["B3"].font = Font(name="Calibri", size=10, italic=True, color="4B5563")

notes = [
    ("Sheet Name", "What's Inside"),
    ("Overview", "This quick guide and overall project snapshot."),
    ("KPI_Summary", "Formula-driven KPIs, subject averages, performance categories, and pass/fail checks."),
    ("Student_Summary", "One row per student (80 students) with total marks, average %, pass/fail status, rank, and category."),
    ("Cleaning_Log", "Summary of every data quality issue found in the raw file and how it was cleaned."),
    ("Cleaned_Data", "The final validated dataset (1,600 rows) ready for MySQL & Power BI."),
    ("Raw_Data", "Original uncleaned sample dataset (1,632 rows) kept for reference and audit."),
]
for idx, (col1, col2) in enumerate(notes, start=5):
    c1 = ws_ov.cell(row=idx, column=2, value=col1)
    c2 = ws_ov.cell(row=idx, column=3, value=col2)
    c1.border = thin_border
    c2.border = thin_border
    if idx == 5:
        c1.fill = header_fill
        c2.fill = header_fill
        c1.font = header_font
        c2.font = header_font
    else:
        c1.font = bold_font
        c2.font = normal_font
        if idx % 2 == 0:
            c1.fill = alt_fill
            c2.fill = alt_fill

ws_ov["B14"] = "Assumptions Used"
ws_ov["B14"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
assumptions = [
    "• Pass rule: A student must score at least 40% (40 out of 100) in every subject to pass.",
    "• Categories: Excellent (75%+), Good (60%–74.99%), Average (40%–59.99%), Needs Improvement (<40%).",
    "• Scope: 80 students, 5 subjects, 2 semesters (1 & 2), and 2 exams (Mid-Term & Final).",
    "• All summary metrics in KPI_Summary and Student_Summary use live Excel formulas.",
]
for i, text in enumerate(assumptions, start=15):
    ws_ov.cell(row=i, column=2, value=text).font = normal_font

ws_ov.column_dimensions["A"].width = 4
ws_ov.column_dimensions["B"].width = 24
ws_ov.column_dimensions["C"].width = 76

# Sheet 2: KPI_Summary (formulas pointing to Student_Summary & Cleaned_Data)
ws_kpi = wb.create_sheet("KPI_Summary")
ws_kpi.views.sheetView[0].showGridLines = False

ws_kpi["B2"] = "Overall Academic Performance KPIs"
ws_kpi["B2"].font = title_font

kpi_rows = [
    ("Total Students", "=COUNTA(Student_Summary!A2:A81)", "0"),
    ("Average Percentage", "=AVERAGE(Student_Summary!E2:E81)/100", "0.00%"),
    ("Highest Percentage", "=MAX(Student_Summary!E2:E81)/100", "0.00%"),
    ("Lowest Percentage", "=MIN(Student_Summary!E2:E81)/100", "0.00%"),
    ("Total Pass (All Subjects >= 40%)", '=COUNTIF(Student_Summary!G2:G81,"Pass")', "0"),
    ("Total Fail (At Least 1 Subject < 40%)", '=COUNTIF(Student_Summary!G2:G81,"Fail")', "0"),
    ("Pass Percentage", '=COUNTIF(Student_Summary!G2:G81,"Pass")/COUNTA(Student_Summary!A2:A81)', "0.00%"),
]
ws_kpi["B4"] = "KPI"
ws_kpi["C4"] = "Value"
style_table_header(ws_kpi, 4, 3)
ws_kpi["A4"].fill = PatternFill(fill_type=None)
ws_kpi["A4"].border = Border()

for i, (label, formula, num_fmt) in enumerate(kpi_rows, start=5):
    c_lbl = ws_kpi.cell(row=i, column=2, value=label)
    c_val = ws_kpi.cell(row=i, column=3, value=formula)
    c_lbl.font = bold_font
    c_val.font = bold_font
    c_lbl.border = thin_border
    c_val.border = thin_border
    c_val.alignment = Alignment(horizontal="right")
    c_val.number_format = num_fmt
    if i % 2 == 1:
        c_lbl.fill = accent_fill
        c_val.fill = accent_fill

# Subject-wise Summary table
ws_kpi["B14"] = "Subject-wise Performance"
ws_kpi["B14"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
subj_headers = ["Subject", "Records", "Avg Marks", "Highest", "Lowest", "Pass Rate (%)"]
for c_idx, h in enumerate(subj_headers, start=2):
    cell = ws_kpi.cell(row=15, column=c_idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center")
    cell.border = thin_border

for i, subj in enumerate(SUBJECTS, start=16):
    ws_kpi.cell(row=i, column=2, value=subj).font = bold_font
    ws_kpi.cell(row=i, column=3, value=f'=COUNTIF(Cleaned_Data!$C$2:$C$1601,B{i})').number_format = "0"
    ws_kpi.cell(row=i, column=4, value=f'=AVERAGEIF(Cleaned_Data!$C$2:$C$1601,B{i},Cleaned_Data!$D$2:$D$1601)').number_format = "0.00"
    ws_kpi.cell(row=i, column=5, value=f'=AGGREGATE(14,6,Cleaned_Data!$D$2:$D$1601/(Cleaned_Data!$C$2:$C$1601=B{i}),1)').number_format = "0.0"
    ws_kpi.cell(row=i, column=6, value=f'=AGGREGATE(15,6,Cleaned_Data!$D$2:$D$1601/(Cleaned_Data!$C$2:$C$1601=B{i}),1)').number_format = "0.0"
    ws_kpi.cell(row=i, column=7, value=f'=COUNTIFS(Cleaned_Data!$C$2:$C$1601,B{i},Cleaned_Data!$D$2:$D$1601,">=40")/COUNTIF(Cleaned_Data!$C$2:$C$1601,B{i})').number_format = "0.00%"
    for c_idx in range(2, 8):
        cell = ws_kpi.cell(row=i, column=c_idx)
        cell.border = thin_border
        if i % 2 == 1:
            cell.fill = alt_fill
        if c_idx >= 3:
            cell.alignment = Alignment(horizontal="right")

ws_kpi["B22"] = "Note: Subject Highest/Lowest and Student Lowest formulas use AGGREGATE(...) so they work in Excel 2010+ and Excel 365 without Ctrl+Shift+Enter."
ws_kpi["B22"].font = Font(name="Calibri", size=9, italic=True, color="6B7280")

# Performance Category distribution
ws_kpi["B24"] = "Student Performance Categories"
ws_kpi["B24"].font = Font(name="Calibri", size=12, bold=True, color=NAVY)
for c_idx, h in enumerate(["Category", "Rule", "Student Count", "Share (%)"], start=2):
    cell = ws_kpi.cell(row=25, column=c_idx, value=h)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center")
    cell.border = thin_border

cats = [
    ("Excellent", "75% and above"),
    ("Good", "60% - 74.99%"),
    ("Average", "40% - 59.99%"),
    ("Needs Improvement", "Below 40%"),
]
for i, (cat, rule) in enumerate(cats, start=26):
    ws_kpi.cell(row=i, column=2, value=cat).font = bold_font
    ws_kpi.cell(row=i, column=3, value=rule).font = normal_font
    ws_kpi.cell(row=i, column=4, value=f'=COUNTIF(Student_Summary!$H$2:$H$81,B{i})').number_format = "0"
    ws_kpi.cell(row=i, column=5, value=f'=D{i}/COUNTA(Student_Summary!$A$2:$A$81)').number_format = "0.00%"
    for c_idx in range(2, 6):
        cell = ws_kpi.cell(row=i, column=c_idx)
        cell.border = thin_border
        if i % 2 == 1:
            cell.fill = alt_fill

ws_kpi.column_dimensions["A"].width = 4
ws_kpi.column_dimensions["B"].width = 36
ws_kpi.column_dimensions["C"].width = 18
ws_kpi.column_dimensions["D"].width = 16
ws_kpi.column_dimensions["E"].width = 14
ws_kpi.column_dimensions["F"].width = 14
ws_kpi.column_dimensions["G"].width = 16

# Sheet 3: Student_Summary (1 row per student, live formulas)
ws_st = wb.create_sheet("Student_Summary")
st_headers = [
    "Student_ID", "Student_Name", "Total_Marks_Obtained", "Max_Possible_Marks",
    "Average_Percentage", "Lowest_Subject_Mark", "Pass_Status", "Category", "Rank"
]
ws_st.append(st_headers)
style_table_header(ws_st, 1, len(st_headers))

for idx, (sid, sname, _, _) in enumerate(students, start=2):
    ws_st.cell(row=idx, column=1, value=sid)
    ws_st.cell(row=idx, column=2, value=sname)
    ws_st.cell(row=idx, column=3, value=f'=SUMIF(Cleaned_Data!$A$2:$A$1601,A{idx},Cleaned_Data!$D$2:$D$1601)').number_format = "0.0"
    ws_st.cell(row=idx, column=4, value=f'=SUMIF(Cleaned_Data!$A$2:$A$1601,A{idx},Cleaned_Data!$E$2:$E$1601)').number_format = "0"
    ws_st.cell(row=idx, column=5, value=f'=(C{idx}/D{idx})*100').number_format = "0.00"
    ws_st.cell(row=idx, column=6, value=f'=AGGREGATE(15,6,Cleaned_Data!$D$2:$D$1601/(Cleaned_Data!$A$2:$A$1601=A{idx}),1)').number_format = "0.0"
    ws_st.cell(row=idx, column=7, value=f'=IF(F{idx}>=40,"Pass","Fail")')
    ws_st.cell(row=idx, column=8, value=f'=IF(E{idx}>=75,"Excellent",IF(E{idx}>=60,"Good",IF(E{idx}>=40,"Average","Needs Improvement")))')
    ws_st.cell(row=idx, column=9, value=f'=RANK(E{idx},$E$2:$E$81,0)').number_format = "0"
    for c_idx in range(1, len(st_headers) + 1):
        cell = ws_st.cell(row=idx, column=c_idx)
        cell.font = normal_font
        cell.border = thin_border
        if idx % 2 == 1:
            cell.fill = alt_fill

ws_st.freeze_panes = "A2"
ws_st.auto_filter.ref = f"A1:I81"
auto_width(ws_st, len(st_headers))

# Sheet 4: Cleaning_Log
ws_log = wb.create_sheet("Cleaning_Log")
log_headers = ["Step", "Issue Found", "Rows Affected", "Action Taken"]
ws_log.append(log_headers)
style_table_header(ws_log, 1, len(log_headers))

log_rows = [
    (1, "Exact duplicate records", issue_counts["Exact duplicate records (removed)"], "Removed using Data -> Remove Duplicates on all 7 columns"),
    (2, "Missing Marks", issue_counts["Missing Marks (removed)"], "Filtered blank Marks and deleted incomplete records"),
    (3, "Out-of-range Marks (<0 or >100)", issue_counts["Out-of-range Marks (<0 or >100, removed)"], "Flagged with Data Validation / Filter and removed"),
    (4, "Invalid or blank Student_ID", issue_counts["Invalid/blank Student_ID (removed)"], "Removed blank, zero, and negative Student_ID entries"),
    (5, "Missing Student_Name", issue_counts["Missing Student_Name (recovered via Student_ID)"], "Recovered using XLOOKUP / VLOOKUP from Student_ID"),
    (6, "Inconsistent Subject names", issue_counts["Inconsistent Subject names/casing/spaces"], "TRIM + Find & Replace to 5 standard subject names"),
    (7, "Inconsistent Exam_Type formatting", issue_counts["Inconsistent Exam_Type formatting"], "Standardised to 'Mid-Term' and 'Final'"),
    (8, "Inconsistent Semester formatting", issue_counts["Inconsistent Semester formatting"], "Removed 'Sem'/'Semester' text and converted to integer 1 or 2"),
    (9, "Student_Name spacing/casing", issue_counts["Inconsistent Student_Name spacing/casing"], "Standardised with =PROPER(TRIM(name))"),
]
for idx, row_vals in enumerate(log_rows, start=2):
    ws_log.append(list(row_vals))
    for c_idx in range(1, 5):
        cell = ws_log.cell(row=idx, column=c_idx)
        cell.font = normal_font
        cell.border = thin_border
        if idx % 2 == 1:
            cell.fill = alt_fill

ws_log.cell(row=12, column=1, value="Summary:").font = bold_font
ws_log.cell(row=12, column=2, value="Raw rows -> Cleaned rows").font = bold_font
ws_log.cell(row=12, column=3, value=f"{len(raw_combined)} -> {len(clean_df)}").font = bold_font
ws_log.cell(row=12, column=4, value=f"{len(raw_combined) - len(clean_df)} invalid/duplicate rows removed").font = normal_font
ws_log.column_dimensions["A"].width = 8
ws_log.column_dimensions["B"].width = 34
ws_log.column_dimensions["C"].width = 16
ws_log.column_dimensions["D"].width = 58

# Sheet 5: Cleaned_Data
ws_cl = wb.create_sheet("Cleaned_Data")
cl_headers = list(clean_df.columns)
ws_cl.append(cl_headers)
style_table_header(ws_cl, 1, len(cl_headers))
for row_vals in clean_df.itertuples(index=False, name=None):
    ws_cl.append(list(row_vals))
ws_cl.freeze_panes = "A2"
ws_cl.auto_filter.ref = f"A1:G{len(clean_df)+1}"
auto_width(ws_cl, len(cl_headers))

# Sheet 6: Raw_Data
ws_raw = wb.create_sheet("Raw_Data")
raw_headers = list(raw_combined.columns)
ws_raw.append(raw_headers)
style_table_header(ws_raw, 1, len(raw_headers))
for row_vals in raw_combined.itertuples(index=False, name=None):
    ws_raw.append(list(row_vals))
ws_raw.freeze_panes = "A2"
ws_raw.auto_filter.ref = f"A1:G{len(raw_combined)+1}"
auto_width(ws_raw, len(raw_headers))

wb.save(EXCEL_PATH)
print(f"Saved Excel workbook to: {EXCEL_PATH}")
print(f"Saved Cleaning Log to:   {LOG_PATH}")
