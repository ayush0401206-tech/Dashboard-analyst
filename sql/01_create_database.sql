-- ============================================================
-- Project: Student Performance Analysis Dashboard
-- File:    01_create_database.sql
-- Purpose: Create database, table with validation rules, and
--          a reusable view for overall student summaries.
-- MySQL:   8.0+
-- ============================================================

CREATE DATABASE IF NOT EXISTS student_performance_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE student_performance_db;

-- Drop old objects if re-running the script from scratch
DROP VIEW IF EXISTS vw_student_overall;
DROP TABLE IF EXISTS student_marks;

-- Main fact table: one row per student, subject, exam, and semester
CREATE TABLE student_marks (
    record_id       INT AUTO_INCREMENT PRIMARY KEY,
    Student_ID      INT            NOT NULL,
    Student_Name    VARCHAR(100)   NOT NULL,
    Subject         VARCHAR(60)    NOT NULL,
    Marks           DECIMAL(5, 2)  NOT NULL,
    Total_Marks     DECIMAL(5, 2)  NOT NULL DEFAULT 100.00,
    Exam_Type       VARCHAR(20)    NOT NULL,
    Semester        TINYINT        NOT NULL,

    -- Basic data integrity checks so bad rows cannot enter the database
    CONSTRAINT chk_student_id_positive CHECK (Student_ID > 0),
    CONSTRAINT chk_total_marks_pos     CHECK (Total_Marks > 0),
    CONSTRAINT chk_marks_range         CHECK (Marks >= 0 AND Marks <= Total_Marks),
    CONSTRAINT chk_exam_type           CHECK (Exam_Type IN ('Mid-Term', 'Final')),
    CONSTRAINT chk_semester_valid      CHECK (Semester IN (1, 2)),

    -- Prevent duplicate exam records for the same student and subject
    CONSTRAINT uq_student_subject_exam UNIQUE (Student_ID, Subject, Exam_Type, Semester)
);

-- Helpful indexes for filtering and Power BI / analytical queries
-- (Student_ID is already covered as the leftmost column of uq_student_subject_exam)
CREATE INDEX idx_subject      ON student_marks (Subject);
CREATE INDEX idx_exam_sem     ON student_marks (Semester, Exam_Type);

-- Reusable view: one row per student with overall totals, pass/fail, and category
CREATE VIEW vw_student_overall AS
SELECT
    Student_ID,
    Student_Name,
    COUNT(*) AS Total_Records,
    ROUND(SUM(Marks), 2) AS Total_Marks_Obtained,
    ROUND(SUM(Total_Marks), 2) AS Total_Max_Marks,
    ROUND((SUM(Marks) / SUM(Total_Marks)) * 100, 2) AS Average_Percentage,
    ROUND(MIN((Marks / Total_Marks) * 100), 2) AS Lowest_Subject_Pct,
    CASE
        WHEN MIN((Marks / Total_Marks) * 100) >= 40 THEN 'Pass'
        ELSE 'Fail'
    END AS Pass_Status,
    CASE
        WHEN (SUM(Marks) / SUM(Total_Marks)) * 100 >= 75 THEN 'Excellent'
        WHEN (SUM(Marks) / SUM(Total_Marks)) * 100 >= 60 THEN 'Good'
        WHEN (SUM(Marks) / SUM(Total_Marks)) * 100 >= 40 THEN 'Average'
        ELSE 'Needs Improvement'
    END AS Performance_Category
FROM student_marks
GROUP BY Student_ID, Student_Name;
