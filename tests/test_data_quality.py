"""
Automated data quality and KPI parity checks for the Student Performance dataset.
Run with: pytest -v
"""

import json
import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "student_performance_raw.csv")
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned", "student_performance_cleaned.csv")
METRICS_PATH = os.path.join(BASE_DIR, "docs", "verified_metrics.json")

EXPECTED_COLUMNS = [
    "Student_ID", "Student_Name", "Subject", "Marks", "Total_Marks", "Exam_Type", "Semester"
]
EXPECTED_SUBJECTS = {
    "Mathematics", "Science", "English", "Computer Science", "Social Studies"
}
EXPECTED_EXAMS = {"Mid-Term", "Final"}
EXPECTED_SEMESTERS = {1, 2}


def test_clean_csv_schema_and_completeness():
    df = pd.read_csv(CLEAN_PATH)
    assert list(df.columns) == EXPECTED_COLUMNS
    assert len(df) == 1600
    assert df.isna().sum().sum() == 0
    assert (df["Student_Name"].astype(str).str.strip() != "").all()


def test_clean_csv_uniqueness_and_ranges():
    df = pd.read_csv(CLEAN_PATH)
    assert df.duplicated(subset=["Student_ID", "Subject", "Exam_Type", "Semester"]).sum() == 0
    assert (df["Student_ID"] > 0).all()
    assert (df["Total_Marks"] > 0).all()
    assert (df["Marks"] >= 0).all()
    assert (df["Marks"] <= df["Total_Marks"]).all()
    assert set(df["Subject"].unique()) == EXPECTED_SUBJECTS
    assert set(df["Exam_Type"].unique()) == EXPECTED_EXAMS
    assert set(df["Semester"].unique()) == EXPECTED_SEMESTERS


def test_one_name_per_student_id():
    df = pd.read_csv(CLEAN_PATH)
    names_per_id = df.groupby("Student_ID")["Student_Name"].nunique()
    assert (names_per_id == 1).all()


def test_raw_csv_contains_expected_messy_records():
    raw = pd.read_csv(RAW_PATH)
    assert len(raw) == 1632
    assert raw.duplicated().sum() == 18
    marks_num = pd.to_numeric(raw["Marks"], errors="coerce")
    assert marks_num.isna().sum() == 6
    assert ((marks_num < 0) | (marks_num > 100)).sum() == 5


def test_csv_uses_lf_line_endings():
    for path in (RAW_PATH, CLEAN_PATH):
        with open(path, "rb") as f:
            assert b"\r\n" not in f.read()


def test_kpi_parity_between_pandas_sqlite_and_json():
    df = pd.read_csv(CLEAN_PATH)
    with open(METRICS_PATH, encoding="utf-8") as f:
        saved = json.load(f)["kpis"]

    # Pandas calculation
    grp = df.groupby("Student_ID").agg(
        got=("Marks", "sum"),
        total=("Total_Marks", "sum"),
        min_pct=("Marks", lambda s: (s / df.loc[s.index, "Total_Marks"]).min() * 100),
    )
    grp["pct"] = (grp["got"] / grp["total"]) * 100
    pd_pass = int((grp["min_pct"] >= 40).sum())
    pd_total = len(grp)

    # SQLite calculation
    conn = sqlite3.connect(":memory:")
    df.to_sql("student_marks", conn, index=False, if_exists="replace")
    row = conn.execute("""
        WITH student_exact AS (
            SELECT
                Student_ID,
                (SUM(Marks) / SUM(Total_Marks)) * 100.0 AS pct,
                CASE WHEN MIN((Marks / Total_Marks) * 100.0) >= 40 THEN 1 ELSE 0 END AS passed
            FROM student_marks
            GROUP BY Student_ID
        )
        SELECT COUNT(*), ROUND(AVG(pct), 2), ROUND(MAX(pct), 2), ROUND(MIN(pct), 2), SUM(passed)
        FROM student_exact
    """).fetchone()
    conn.close()

    assert pd_total == row[0] == saved["Total_Students"]
    assert round(grp["pct"].mean(), 2) == row[1] == saved["Average_Percentage"]
    assert round(grp["pct"].max(), 2) == row[2] == saved["Highest_Percentage"]
    assert round(grp["pct"].min(), 2) == row[3] == saved["Lowest_Percentage"]
    assert pd_pass == row[4] == saved["Total_Pass"]
    assert (pd_total - pd_pass) == saved["Total_Fail"]
