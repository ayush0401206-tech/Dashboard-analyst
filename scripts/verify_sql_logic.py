"""
Cross-check all KPIs and SQL business-question results using SQLite + Python.
This lets us verify every number in docs/insights_and_conclusions.md and README.md
even when a local MySQL server isn't running on PATH.
"""

import json
import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned", "student_performance_cleaned.csv")
OUT_JSON = os.path.join(BASE_DIR, "docs", "verified_metrics.json")


def run_query(conn, sql):
    return pd.read_sql_query(sql, conn)


def main():
    df = pd.read_csv(CLEAN_PATH)

    conn = sqlite3.connect(":memory:")
    df.to_sql("student_marks", conn, index=False, if_exists="replace")

    conn.execute("""
    CREATE VIEW vw_student_overall AS
    SELECT
        Student_ID,
        Student_Name,
        COUNT(*) AS Total_Records,
        ROUND(SUM(Marks), 2) AS Total_Marks_Obtained,
        ROUND(SUM(Total_Marks), 2) AS Total_Max_Marks,
        ROUND((SUM(Marks) / SUM(Total_Marks)) * 100.0, 2) AS Average_Percentage,
        ROUND(MIN((Marks / Total_Marks) * 100.0), 2) AS Lowest_Subject_Pct,
        CASE WHEN MIN((Marks / Total_Marks) * 100.0) >= 40 THEN 'Pass' ELSE 'Fail' END AS Pass_Status,
        CASE
            WHEN (SUM(Marks) / SUM(Total_Marks)) * 100.0 >= 75 THEN 'Excellent'
            WHEN (SUM(Marks) / SUM(Total_Marks)) * 100.0 >= 60 THEN 'Good'
            WHEN (SUM(Marks) / SUM(Total_Marks)) * 100.0 >= 40 THEN 'Average'
            ELSE 'Needs Improvement'
        END AS Performance_Category
    FROM student_marks
    GROUP BY Student_ID, Student_Name;
    """)

    # 1. Overall KPIs (computed from unrounded per-student percentages)
    kpis = run_query(conn, """
    WITH student_exact AS (
        SELECT
            Student_ID,
            (SUM(Marks) / SUM(Total_Marks)) * 100.0 AS Exact_Pct,
            CASE WHEN MIN((Marks / Total_Marks) * 100.0) >= 40 THEN 'Pass' ELSE 'Fail' END AS Pass_Status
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
        ROUND((SUM(CASE WHEN Pass_Status = 'Pass' THEN 1 ELSE 0 END) * 100.0) / COUNT(*), 2) AS Pass_Percentage
    FROM student_exact;
    """).to_dict(orient="records")[0]

    # 2. Top 10 students
    top10 = run_query(conn, """
    SELECT
        RANK() OVER (ORDER BY Average_Percentage DESC) AS Student_Rank,
        Student_ID, Student_Name, Total_Marks_Obtained, Total_Max_Marks,
        Average_Percentage, Pass_Status, Performance_Category
    FROM vw_student_overall
    ORDER BY Average_Percentage DESC, Student_ID
    LIMIT 10;
    """).to_dict(orient="records")

    # 3. Bottom 10 students
    bottom10 = run_query(conn, """
    SELECT
        RANK() OVER (ORDER BY Average_Percentage ASC) AS Bottom_Rank,
        Student_ID, Student_Name, Average_Percentage, Lowest_Subject_Pct,
        Pass_Status, Performance_Category
    FROM vw_student_overall
    ORDER BY Average_Percentage ASC, Student_ID
    LIMIT 10;
    """).to_dict(orient="records")

    # 3b. Hidden failures (overall >= 40% but failed at least one subject)
    hidden_fail = run_query(conn, """
    SELECT Student_ID, Student_Name, Average_Percentage, Lowest_Subject_Pct, Performance_Category
    FROM vw_student_overall
    WHERE Pass_Status = 'Fail' AND Average_Percentage >= 40
    ORDER BY Average_Percentage DESC;
    """).to_dict(orient="records")

    # 4. Subject-wise stats
    subjects = run_query(conn, """
    SELECT
        Subject,
        COUNT(*) AS Total_Entries,
        ROUND(AVG(Marks), 2) AS Avg_Marks,
        ROUND(MAX(Marks), 2) AS Highest_Mark,
        ROUND(MIN(Marks), 2) AS Lowest_Mark,
        SUM(CASE WHEN (Marks / Total_Marks) * 100.0 >= 40 THEN 1 ELSE 0 END) AS Passed_Entries,
        SUM(CASE WHEN (Marks / Total_Marks) * 100.0 < 40 THEN 1 ELSE 0 END) AS Failed_Entries,
        ROUND((SUM(CASE WHEN (Marks / Total_Marks) * 100.0 >= 40 THEN 1 ELSE 0 END) * 100.0) / COUNT(*), 2) AS Subject_Pass_Percentage
    FROM student_marks
    GROUP BY Subject
    ORDER BY Avg_Marks DESC;
    """).to_dict(orient="records")

    subject_student_fails = run_query(conn, """
    SELECT
        Subject,
        COUNT(DISTINCT CASE WHEN (Marks / Total_Marks) * 100.0 < 40 THEN Student_ID END) AS Students_Failed_At_Least_Once
    FROM student_marks
    GROUP BY Subject
    ORDER BY Students_Failed_At_Least_Once DESC;
    """).to_dict(orient="records")

    # 5. Pass/Fail share (single scan via window function)
    pass_fail = run_query(conn, """
    SELECT
        Pass_Status,
        COUNT(*) AS Student_Count,
        ROUND((COUNT(*) * 100.0) / SUM(COUNT(*)) OVER (), 2) AS Share_Percentage
    FROM vw_student_overall
    GROUP BY Pass_Status
    ORDER BY Pass_Status DESC;
    """).to_dict(orient="records")

    # 6. Semester comparison
    semesters = run_query(conn, """
    WITH sem_student AS (
        SELECT
            Semester,
            Student_ID,
            (SUM(Marks) / SUM(Total_Marks)) * 100.0 AS Sem_Percentage,
            CASE WHEN MIN((Marks / Total_Marks) * 100.0) >= 40 THEN 'Pass' ELSE 'Fail' END AS Sem_Pass_Status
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
        ROUND((SUM(CASE WHEN Sem_Pass_Status = 'Pass' THEN 1 ELSE 0 END) * 100.0) / COUNT(*), 2) AS Pass_Percentage
    FROM sem_student
    GROUP BY Semester
    ORDER BY Semester;
    """).to_dict(orient="records")

    sem_exam = run_query(conn, """
    SELECT
        Semester,
        Exam_Type,
        ROUND(AVG((Marks / Total_Marks) * 100.0), 2) AS Avg_Percentage,
        ROUND((SUM(CASE WHEN (Marks / Total_Marks) * 100.0 >= 40 THEN 1 ELSE 0 END) * 100.0) / COUNT(*), 2) AS Entry_Pass_Rate
    FROM student_marks
    GROUP BY Semester, Exam_Type
    ORDER BY Semester, Exam_Type;
    """).to_dict(orient="records")

    # 7. Categories (single scan via window function)
    categories = run_query(conn, """
    SELECT
        Performance_Category,
        COUNT(*) AS Student_Count,
        ROUND((COUNT(*) * 100.0) / SUM(COUNT(*)) OVER (), 2) AS Percentage_Of_Class
    FROM vw_student_overall
    GROUP BY Performance_Category
    ORDER BY CASE Performance_Category
        WHEN 'Excellent' THEN 1
        WHEN 'Good' THEN 2
        WHEN 'Average' THEN 3
        ELSE 4 END;
    """).to_dict(orient="records")

    conn.close()

    results = {
        "kpis": kpis,
        "top10": top10,
        "bottom10": bottom10,
        "hidden_fail_count": len(hidden_fail),
        "hidden_fail_sample": hidden_fail[:10],
        "subjects": subjects,
        "subject_student_fails": subject_student_fails,
        "pass_fail": pass_fail,
        "semesters": semesters,
        "sem_exam": sem_exam,
        "categories": categories,
    }

    with open(OUT_JSON, "w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=2)

    print("=== VERIFIED KPIs ===")
    print(json.dumps(kpis, indent=2))
    print("\n=== PASS/FAIL ===")
    print(json.dumps(pass_fail, indent=2))
    print("\n=== CATEGORIES ===")
    print(json.dumps(categories, indent=2))
    print(f"\nHidden failures (avg >= 40% but failed >= 1 subject): {len(hidden_fail)}")


if __name__ == "__main__":
    main()
