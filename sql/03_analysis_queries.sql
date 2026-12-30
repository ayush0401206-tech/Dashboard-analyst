-- ============================================================
-- Project: Student Performance Analysis Dashboard
-- File:    03_analysis_queries.sql
-- Purpose: Answer all 8 PRD business questions and calculate KPIs.
-- MySQL:   8.0+
-- ============================================================

USE student_performance_db;

-- ------------------------------------------------------------
-- 1. OVERALL KPI SUMMARY
--    Answers: Q1 (Overall performance) & Q6 (Pass percentage)
--    (Uses unrounded per-student percentages to avoid double-rounding)
-- ------------------------------------------------------------
WITH student_exact AS (
    SELECT
        Student_ID,
        (SUM(Marks) / SUM(Total_Marks)) * 100 AS Exact_Pct,
        CASE WHEN MIN((Marks / Total_Marks) * 100) >= 40 THEN 'Pass' ELSE 'Fail' END AS Pass_Status
    FROM student_marks
    GROUP BY Student_ID
)
SELECT
    COUNT(*) AS Total_Students,
    ROUND(AVG(Exact_Pct), 2) AS Average_Percentage,
    ROUND(MAX(Exact_Pct), 2) AS Highest_Percentage,
    ROUND(MIN(Exact_Pct), 2) AS Lowest_Percentage,
    SUM(CASE WHEN Pass_Status = 'Pass' THEN 1 ELSE 0 END) AS Total_Pass,
    SUM(CASE WHEN Pass_Status = 'Fail' THEN 1 ELSE 0 END) AS Total_Fail,
    ROUND(
        (SUM(CASE WHEN Pass_Status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*)) * 100,
        2
    ) AS Pass_Percentage
FROM student_exact;

-- ------------------------------------------------------------
-- 2. TOP 10 PERFORMING STUDENTS WITH RANKING
--    Answers: Q2 (Highest average percentage)
-- ------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY Average_Percentage DESC) AS Student_Rank,
    Student_ID,
    Student_Name,
    Total_Marks_Obtained,
    Total_Max_Marks,
    Average_Percentage,
    Pass_Status,
    Performance_Category
FROM vw_student_overall
ORDER BY Student_Rank, Student_ID
LIMIT 10;

-- ------------------------------------------------------------
-- 3. STUDENTS NEEDING ACADEMIC SUPPORT
--    Answers: Q3 (Low-performing students & failing students)
-- ------------------------------------------------------------
-- 3a. Bottom 10 students by overall average percentage
SELECT
    RANK() OVER (ORDER BY Average_Percentage ASC) AS Bottom_Rank,
    Student_ID,
    Student_Name,
    Average_Percentage,
    Lowest_Subject_Pct,
    Pass_Status,
    Performance_Category
FROM vw_student_overall
ORDER BY Average_Percentage ASC, Student_ID
LIMIT 10;

-- 3b. Students with >= 40% overall average who STILL failed at least one subject
--     (Useful for teachers to catch "hidden" single-subject gaps)
SELECT
    Student_ID,
    Student_Name,
    Average_Percentage,
    Lowest_Subject_Pct,
    Performance_Category
FROM vw_student_overall
WHERE Pass_Status = 'Fail'
  AND Average_Percentage >= 40
ORDER BY Average_Percentage DESC;

-- ------------------------------------------------------------
-- 4. SUBJECT-WISE PERFORMANCE & PASS RATES
--    Answers: Q4 (Highest subject) & Q5 (Lowest subject)
-- ------------------------------------------------------------
SELECT
    Subject,
    COUNT(*) AS Total_Entries,
    ROUND(AVG(Marks), 2) AS Avg_Marks,
    ROUND(MAX(Marks), 2) AS Highest_Mark,
    ROUND(MIN(Marks), 2) AS Lowest_Mark,
    SUM(CASE WHEN (Marks / Total_Marks) * 100 >= 40 THEN 1 ELSE 0 END) AS Passed_Entries,
    SUM(CASE WHEN (Marks / Total_Marks) * 100 < 40 THEN 1 ELSE 0 END) AS Failed_Entries,
    ROUND(
        (SUM(CASE WHEN (Marks / Total_Marks) * 100 >= 40 THEN 1 ELSE 0 END) / COUNT(*)) * 100,
        2
    ) AS Subject_Pass_Percentage
FROM student_marks
GROUP BY Subject
ORDER BY Avg_Marks DESC;

-- 4b. Which subjects cause the most individual student failures?
--     (Counts unique students who scored < 40% at least once in each subject)
SELECT
    Subject,
    COUNT(DISTINCT CASE WHEN (Marks / Total_Marks) * 100 < 40 THEN Student_ID END) AS Students_Failed_At_Least_Once
FROM student_marks
GROUP BY Subject
ORDER BY Students_Failed_At_Least_Once DESC;

-- ------------------------------------------------------------
-- 5. PASS VS FAIL BREAKDOWN (OVERALL)
--    Answers: Q6 (Pass percentage & counts)
-- ------------------------------------------------------------
SELECT
    Pass_Status,
    COUNT(*) AS Student_Count,
    ROUND((COUNT(*) / SUM(COUNT(*)) OVER ()) * 100, 2) AS Share_Percentage
FROM vw_student_overall
GROUP BY Pass_Status
ORDER BY Pass_Status DESC;

-- ------------------------------------------------------------
-- 6. SEMESTER-WISE PERFORMANCE COMPARISON
--    Answers: Q7 (How performance differs across semesters)
-- ------------------------------------------------------------
WITH sem_student AS (
    SELECT
        Semester,
        Student_ID,
        ROUND((SUM(Marks) / SUM(Total_Marks)) * 100, 2) AS Sem_Percentage,
        CASE WHEN MIN((Marks / Total_Marks) * 100) >= 40 THEN 'Pass' ELSE 'Fail' END AS Sem_Pass_Status
    FROM student_marks
    GROUP BY Semester, Student_ID
)
SELECT
    Semester,
    COUNT(*) AS Total_Students,
    ROUND(AVG(Sem_Percentage), 2) AS Avg_Percentage,
    ROUND(MAX(Sem_Percentage), 2) AS Highest_Percentage,
    ROUND(MIN(Sem_Percentage), 2) AS Lowest_Percentage,
    SUM(CASE WHEN Sem_Pass_Status = 'Pass' THEN 1 ELSE 0 END) AS Passed_Students,
    ROUND(
        (SUM(CASE WHEN Sem_Pass_Status = 'Pass' THEN 1 ELSE 0 END) / COUNT(*)) * 100,
        2
    ) AS Pass_Percentage
FROM sem_student
GROUP BY Semester
ORDER BY Semester;

-- 6b. Exam-type comparison inside each semester (Mid-Term vs Final)
SELECT
    Semester,
    Exam_Type,
    ROUND(AVG((Marks / Total_Marks) * 100), 2) AS Avg_Percentage,
    ROUND(
        (SUM(CASE WHEN (Marks / Total_Marks) * 100 >= 40 THEN 1 ELSE 0 END) / COUNT(*)) * 100,
        2
    ) AS Entry_Pass_Rate
FROM student_marks
GROUP BY Semester, Exam_Type
ORDER BY Semester, Exam_Type;

-- ------------------------------------------------------------
-- 7. PERFORMANCE CATEGORY DISTRIBUTION
--    Answers: Q8 (Distribution across performance categories)
-- ------------------------------------------------------------
SELECT
    Performance_Category,
    COUNT(*) AS Student_Count,
    ROUND((COUNT(*) / SUM(COUNT(*)) OVER ()) * 100, 2) AS Percentage_Of_Class
FROM vw_student_overall
GROUP BY Performance_Category
ORDER BY FIELD(Performance_Category, 'Excellent', 'Good', 'Average', 'Needs Improvement');

-- ------------------------------------------------------------
-- 8. FULL STUDENT REPORT CARD (ORDERED BY RANK)
--    Helpful for validating Power BI table & rankings
-- ------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY Average_Percentage DESC) AS Student_Rank,
    Student_ID,
    Student_Name,
    Total_Marks_Obtained,
    Total_Max_Marks,
    Average_Percentage,
    Lowest_Subject_Pct,
    Pass_Status,
    Performance_Category
FROM vw_student_overall
ORDER BY Student_Rank, Student_ID;
