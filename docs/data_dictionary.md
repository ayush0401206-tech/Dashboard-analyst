# Data Dictionary

This document defines every column, table, validation rule, and KPI used across Excel, MySQL, and Power BI.

## 1. Core Dataset (`student_performance_cleaned.csv` & `student_marks`)

Each row represents **one student's score in one subject for a specific exam and semester**.

| Column | Type | Required | Allowed Values / Rule | Description |
|---|---|---|---|---|
| `Student_ID` | Integer | Yes | `> 0` (currently `101–180`) | Unique identifier for each student. Repeats across subjects and exams. |
| `Student_Name` | Text (`VARCHAR(100)`) | Yes | Non-blank, trimmed, Title Case | Full name of the student. |
| `Subject` | Text (`VARCHAR(60)`) | Yes | `Mathematics`, `Science`, `English`, `Computer Science`, `Social Studies` | Standardised subject name. |
| `Marks` | Decimal (`5,2`) | Yes | `0 <= Marks <= Total_Marks` | Score obtained by the student. |
| `Total_Marks` | Decimal (`5,2`) | Yes | `> 0` (currently `100.00`) | Maximum possible marks for the exam entry. |
| `Exam_Type` | Text (`VARCHAR(20)`) | Yes | `Mid-Term`, `Final` | Exam category within a semester. |
| `Semester` | Integer (`TINYINT`) | Yes | `1`, `2` | Academic semester number. |

**Uniqueness rule (grain):** `(Student_ID, Subject, Exam_Type, Semester)` must be unique.

## 2. Star Schema (`sql/04_star_schema.sql`)

| Table | Role | Primary Key | Key Columns |
|---|---|---|---|
| `dim_students` | Dimension | `student_id` | `student_name` |
| `dim_subjects` | Dimension | `subject_id` | `subject_name` (unique) |
| `dim_exams` | Dimension | `exam_id` | `exam_type`, `semester` (unique pair) |
| `fact_marks` | Fact | `fact_id` | `student_id`, `subject_id`, `exam_id`, `marks`, `total_marks` |

Stored procedures included:
- `sp_student_report(p_student_id)` — full subject/exam report card for one student.
- `sp_at_risk_students(p_pass_threshold)` — lists every student failing at least one entry under a custom pass threshold, tagging **Hidden Fail** vs **Below Pass Overall**.

## 3. KPI Formulas

All KPIs respect the active filters (`Semester`, `Exam_Type`, `Subject`, `Student`).

| KPI | Definition |
|---|---|
| **Total Students** | Count of unique `Student_ID` values in the filtered data. |
| **Student Percentage** | `(SUM(Marks) / SUM(Total_Marks)) * 100` for each student. |
| **Average Percentage** | Mean of individual student percentages (not weighted by row count). |
| **Highest Percentage** | Maximum individual student percentage. |
| **Lowest Percentage** | Minimum individual student percentage. |
| **Pass / Fail Status** | **Pass** if every filtered exam entry for the student is `>= pass_threshold` (default `40%`); otherwise **Fail**. |
| **Pass Percentage** | `(Total Pass / Total Students) * 100`. |
| **Subject Entry Pass Rate** | `(Entries with % >= pass_threshold / Total Entries) * 100`. |

## 4. Performance Categories

| Overall Student Percentage | Category |
|---|---|
| `75%` and above | `Excellent` |
| `60% – 74.99%` | `Good` |
| `40% – 59.99%` | `Average` |
| Below `40%` | `Needs Improvement` |
