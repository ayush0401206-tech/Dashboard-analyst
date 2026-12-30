-- ============================================================
-- Project: Student Performance Analysis Dashboard
-- File:    04_star_schema.sql
-- Purpose: Normalised Star Schema built from student_marks
--          (dim_students, dim_subjects, dim_exams, fact_marks)
--          plus two reusable stored procedures for reporting.
-- MySQL:   8.0+
-- Prereq:  Run 01_create_database.sql and load data via
--          02_load_data.sql first.
-- ============================================================

USE student_performance_db;

-- Drop old objects in dependency order (fact table first)
DROP PROCEDURE IF EXISTS sp_at_risk_students;
DROP PROCEDURE IF EXISTS sp_student_report;
DROP TABLE IF EXISTS fact_marks;
DROP TABLE IF EXISTS dim_exams;
DROP TABLE IF EXISTS dim_subjects;
DROP TABLE IF EXISTS dim_students;

-- ------------------------------------------------------------
-- 1. DIMENSION TABLES
-- ------------------------------------------------------------
CREATE TABLE dim_students (
    student_id   INT          PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    CONSTRAINT chk_dim_student_id CHECK (student_id > 0)
);

CREATE TABLE dim_subjects (
    subject_id   INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE dim_exams (
    exam_id   INT AUTO_INCREMENT PRIMARY KEY,
    exam_type VARCHAR(20) NOT NULL,
    semester  TINYINT     NOT NULL,
    CONSTRAINT chk_dim_exam_type CHECK (exam_type IN ('Mid-Term', 'Final')),
    CONSTRAINT chk_dim_semester  CHECK (semester IN (1, 2)),
    CONSTRAINT uq_dim_exam       UNIQUE (exam_type, semester)
);

-- ------------------------------------------------------------
-- 2. FACT TABLE
-- ------------------------------------------------------------
CREATE TABLE fact_marks (
    fact_id     INT AUTO_INCREMENT PRIMARY KEY,
    student_id  INT           NOT NULL,
    subject_id  INT           NOT NULL,
    exam_id     INT           NOT NULL,
    marks       DECIMAL(5, 2) NOT NULL,
    total_marks DECIMAL(5, 2) NOT NULL DEFAULT 100.00,

    CONSTRAINT chk_fact_total_pos CHECK (total_marks > 0),
    CONSTRAINT chk_fact_marks_rng CHECK (marks >= 0 AND marks <= total_marks),
    CONSTRAINT uq_fact_grain      UNIQUE (student_id, subject_id, exam_id),

    CONSTRAINT fk_fact_student FOREIGN KEY (student_id) REFERENCES dim_students (student_id),
    CONSTRAINT fk_fact_subject FOREIGN KEY (subject_id) REFERENCES dim_subjects (subject_id),
    CONSTRAINT fk_fact_exam    FOREIGN KEY (exam_id)    REFERENCES dim_exams (exam_id)
);

CREATE INDEX idx_fact_subject ON fact_marks (subject_id);
CREATE INDEX idx_fact_exam    ON fact_marks (exam_id);

-- ------------------------------------------------------------
-- 3. LOAD STAR SCHEMA FROM STAGING TABLE (student_marks)
-- ------------------------------------------------------------
INSERT INTO dim_students (student_id, student_name)
SELECT DISTINCT Student_ID, Student_Name
FROM student_marks
ORDER BY Student_ID;

INSERT INTO dim_subjects (subject_name)
SELECT DISTINCT Subject
FROM student_marks
ORDER BY Subject;

INSERT INTO dim_exams (exam_type, semester)
SELECT DISTINCT Exam_Type, Semester
FROM student_marks
ORDER BY Semester, Exam_Type;

INSERT INTO fact_marks (student_id, subject_id, exam_id, marks, total_marks)
SELECT
    sm.Student_ID,
    ds.subject_id,
    de.exam_id,
    sm.Marks,
    sm.Total_Marks
FROM student_marks sm
INNER JOIN dim_subjects ds ON ds.subject_name = sm.Subject
INNER JOIN dim_exams de    ON de.exam_type = sm.Exam_Type AND de.semester = sm.Semester;

-- Quick row-count check (fact_marks should match student_marks)
SELECT
    (SELECT COUNT(*) FROM student_marks) AS Staging_Rows,
    (SELECT COUNT(*) FROM fact_marks)    AS Fact_Rows,
    (SELECT COUNT(*) FROM dim_students)  AS Students,
    (SELECT COUNT(*) FROM dim_subjects)  AS Subjects,
    (SELECT COUNT(*) FROM dim_exams)     AS Exam_Periods;

-- ------------------------------------------------------------
-- 4. REUSABLE STORED PROCEDURES
-- ------------------------------------------------------------
DELIMITER $$

-- Example usage: CALL sp_student_report(108);
CREATE PROCEDURE sp_student_report(IN p_student_id INT)
BEGIN
    SELECT
        st.student_id,
        st.student_name,
        de.semester,
        de.exam_type,
        sb.subject_name,
        fm.marks,
        fm.total_marks,
        ROUND((fm.marks / fm.total_marks) * 100, 2) AS percentage,
        CASE WHEN (fm.marks / fm.total_marks) * 100 >= 40 THEN 'Pass' ELSE 'Fail' END AS subject_status
    FROM fact_marks fm
    INNER JOIN dim_students st ON st.student_id = fm.student_id
    INNER JOIN dim_subjects sb ON sb.subject_id = fm.subject_id
    INNER JOIN dim_exams de    ON de.exam_id = fm.exam_id
    WHERE fm.student_id = p_student_id
    ORDER BY de.semester, de.exam_type, sb.subject_name;
END $$

-- Example usage: CALL sp_at_risk_students(40);
CREATE PROCEDURE sp_at_risk_students(IN p_pass_threshold DECIMAL(5, 2))
BEGIN
    SELECT
        st.student_id,
        st.student_name,
        ROUND((SUM(fm.marks) / SUM(fm.total_marks)) * 100, 2) AS overall_pct,
        ROUND(MIN((fm.marks / fm.total_marks) * 100), 2) AS lowest_subject_pct,
        SUM(CASE WHEN (fm.marks / fm.total_marks) * 100 < p_pass_threshold THEN 1 ELSE 0 END) AS failed_entries,
        CASE
            WHEN (SUM(fm.marks) / SUM(fm.total_marks)) * 100 >= p_pass_threshold THEN 'Hidden Fail (Avg OK, Subject < Pass)'
            ELSE 'Below Pass Overall'
        END AS risk_type
    FROM fact_marks fm
    INNER JOIN dim_students st ON st.student_id = fm.student_id
    GROUP BY st.student_id, st.student_name
    HAVING MIN((fm.marks / fm.total_marks) * 100) < p_pass_threshold
    ORDER BY overall_pct ASC, st.student_id;
END $$

DELIMITER ;
