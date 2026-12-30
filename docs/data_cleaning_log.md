# Data Cleaning Log

This file keeps track of every issue found in `data/raw/student_performance_raw.csv` and how it was cleaned to produce `data/cleaned/student_performance_cleaned.csv`.

## Row Count Summary

| Stage | Row Count | Notes |
|---|---|---|
| Raw dataset | 1,632 | Contains duplicates, blanks, typos, and invalid rows |
| Removed rows | 32 | Duplicates (18), missing marks (6), out-of-range marks (5), invalid IDs (3) |
| Cleaned dataset | 1,600 | 80 students × 5 subjects × 2 exam types × 2 semesters |

## Issues Found and Fixes Applied

| Issue Type | Records Affected | How It Was Fixed |
|---|---:|---|
| Exact duplicate records | 18 | Removed using **Remove Duplicates** in Excel on all columns |
| Missing `Marks` | 6 | Removed rows (marks can't be guessed without changing results) |
| Out-of-range `Marks` (`< 0` or `> 100`) | 5 | Removed after checking with Data Validation (`0` to `100`) |
| Invalid or blank `Student_ID` | 3 | Removed rows where ID was blank, `0`, or negative |
| Missing `Student_Name` | 4 | Filled back using matching `Student_ID` lookup |
| Inconsistent `Subject` names | 65 | Standardised to 5 values (`Mathematics`, `Science`, `English`, `Computer Science`, `Social Studies`) using `TRIM()` and Find & Replace |
| Inconsistent `Exam_Type` values | 40 | Standardised to `Mid-Term` and `Final` |
| Inconsistent `Semester` values | 35 | Stripped text prefixes (`Sem `, `Semester `) and converted to integer `1` or `2` |
| `Student_Name` casing/spaces | 30 | Cleaned using `=PROPER(TRIM(...))` |

## Validation Checks After Cleaning

- Zero blank cells across all 7 columns (`Student_ID`, `Student_Name`, `Subject`, `Marks`, `Total_Marks`, `Exam_Type`, `Semester`).
- Zero duplicate combinations of `(Student_ID, Subject, Exam_Type, Semester)`.
- All `Student_ID` values are integers between `101` and `180`.
- All `Marks` are between `0` and `100`; `Total_Marks` is `100`.
- Only 5 standard subjects, 2 exam types (`Mid-Term`, `Final`), and 2 semesters (`1`, `2`) remain.
