-- ============================================================
-- Project: Student Performance Analysis Dashboard
-- File:    02_load_data.sql
-- Purpose: Import the cleaned CSV into MySQL and run quick checks.
-- ============================================================

USE student_performance_db;

-- Option 1 (Recommended for beginners in MySQL Workbench):
--   Right-click the 'student_marks' table in the Navigator panel ->
--   "Table Data Import Wizard" -> select:
--   data/cleaned/student_performance_cleaned.csv
--   Map the 7 CSV columns to the matching table columns and import.

-- Option 2 (Fast CLI / SQL import using LOAD DATA LOCAL INFILE):
--   Update the file path below to match where you cloned this repo.
--   Note: On MySQL 8, local dev setups may need `SET GLOBAL local_infile = 1;`
--   and `--local-infile=1` when connecting. Always turn it back off afterward
--   with `SET GLOBAL local_infile = 0;` so clients cannot leave file access open.
--   If you re-save the CSV in Windows Excel, change '\n' below to '\r\n'.

/*
SET GLOBAL local_infile = 1;

LOAD DATA LOCAL INFILE 'C:/path/to/Dashboard-analyst/data/cleaned/student_performance_cleaned.csv'
INTO TABLE student_marks
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(Student_ID, Student_Name, Subject, Marks, Total_Marks, Exam_Type, Semester);

SET GLOBAL local_infile = 0;
*/

-- Quick sanity checks to run right after importing
SELECT COUNT(*) AS Total_Rows_Loaded FROM student_marks;
SELECT COUNT(DISTINCT Student_ID) AS Unique_Students FROM student_marks;
SELECT COUNT(DISTINCT Subject) AS Unique_Subjects FROM student_marks;

-- Make sure no NULLs or invalid marks slipped in
SELECT
    SUM(CASE WHEN Student_ID IS NULL THEN 1 ELSE 0 END) AS Null_IDs,
    SUM(CASE WHEN Student_Name IS NULL OR TRIM(Student_Name) = '' THEN 1 ELSE 0 END) AS Blank_Names,
    SUM(CASE WHEN Marks < 0 OR Marks > Total_Marks THEN 1 ELSE 0 END) AS Out_Of_Range_Marks
FROM student_marks;

-- Peek at the first 10 records
SELECT * FROM student_marks ORDER BY Student_ID, Semester, Exam_Type, Subject LIMIT 10;
