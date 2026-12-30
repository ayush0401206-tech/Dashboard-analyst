# Student Performance Analysis Dashboard

[![Data Quality & SQL Checks](https://github.com/ayush0401206-tech/Dashboard-analyst/actions/workflows/ci.yml/badge.svg)](https://github.com/ayush0401206-tech/Dashboard-analyst/actions/workflows/ci.yml)

A practical data analytics project that takes raw student exam marks, cleans them in Excel, models and queries them in MySQL (both a staging table and a normalised Star Schema), and presents them in an interactive dashboard built for Power BI and the web.

Instead of scrolling through messy spreadsheets manually, teachers and academic coordinators can check class averages, compare subjects, test different pass thresholds, inspect individual students, and spot at-risk learners right away.

---

## Live Interactive Dashboard

- **GitHub Pages (after enabling Pages):** `https://ayush0401206-tech.github.io/Dashboard-analyst/` *(serves [index.html](index.html))*
- **Offline:** Open [index.html](index.html) or [powerbi/dashboard_preview.html](powerbi/dashboard_preview.html) in any browser — no server or internet required.

What you can do inside the interactive dashboard:
- Filter by **Semester**, **Exam Type**, **Subject**, and **Student**
- Drag the **Pass Mark What-If Slider** (`30%`–`60%`) to watch Pass/Fail KPIs update live
- **Search** students by name or ID, and **sort** by any table column
- Switch between **All**, **At-Risk (Fail)**, and **Hidden Fails** (avg ≥ pass mark, failed ≥ 1 subject)
- **Click any student row** to open a deep-dive report card with subject averages & Mid-Term → Final progress
- Click **Export CSV** to download whatever slice you're looking at

![Dashboard Overview](screenshots/01_dashboard_overview.png)

---

## Key Numbers at a Glance

From the cleaned dataset (**80 students**, **5 subjects**, **2 semesters**, **Mid-Term & Final** = **1,600 records**):

| KPI | Value |
|---|---:|
| Total Students | 80 |
| Average Percentage | 63.62% |
| Highest Percentage | 93.08% (Kavya Mehta, #108) |
| Lowest Percentage | 33.40% (Nitin Malhotra, #173) |
| Total Pass (all subjects ≥ 40%) | 51 |
| Total Fail (at least 1 subject < 40%) | 29 |
| Overall Pass Percentage | 63.75% |

One interesting thing that popped out of the data: only **7 students** have an overall average below 40%, yet **29 students failed overall**. The other **22 students** passed on average, but stumbled in one subject — almost always **Mathematics** (average **53.87**, with **28 students** failing it at least once).

See [docs/insights_and_conclusions.md](docs/insights_and_conclusions.md) for all 8 business question answers and recommendations.

---

## Tools Used

- **Microsoft Excel** — raw data review, cleaning log, validation, and formula-driven KPI checks (`SUMIF`, `AVERAGEIF`, `COUNTIFS`, `RANK`, `AGGREGATE`).
- **MySQL 8.0** — staging table with integrity checks, analytical SQL queries, plus a normalised **Star Schema** (`dim_students`, `dim_subjects`, `dim_exams`, `fact_marks`) and stored procedures (`sp_student_report`, `sp_at_risk_students`).
- **Power BI** — custom navy/teal theme, reusable dynamic DAX measures, and step-by-step `.pbix` build guide.
- **Web Preview & CI** — standalone HTML/JS dashboard (GitHub Pages ready), `pytest` data-quality suite, and GitHub Actions workflow.
- **Python** *(helper only)* — generates the sample dataset, cross-checks SQL math, and renders preview charts/HTML.

---

## Project Structure

```text
Dashboard-analyst/
├── index.html                                 # GitHub Pages interactive dashboard
├── requirements.txt                           # Python helper dependencies
├── .gitattributes                             # Enforces LF line endings for CSV/SQL/code
├── .github/workflows/ci.yml                   # Automated pytest & SQL verification CI
├── data/
│   ├── raw/student_performance_raw.csv        # Messy sample data (1,632 rows)
│   ├── cleaned/student_performance_cleaned.csv# Cleaned data ready for SQL/BI (1,600 rows)
│   └── excel/student_performance_analysis.xlsx# Multi-sheet workbook with live formulas
├── sql/
│   ├── 01_create_database.sql                 # Staging table, constraints & view
│   ├── 02_load_data.sql                       # Import guide + sanity checks
│   ├── 03_analysis_queries.sql                # All KPIs & 8 business questions
│   └── 04_star_schema.sql                     # Star Schema + 2 stored procedures
├── powerbi/
│   ├── dax_measures.dax                       # Copy-paste DAX measures & helper tables
│   ├── powerbi_theme.json                     # Ready-to-import Power BI theme
│   ├── powerbi_build_guide.md                 # Step-by-step .pbix build checklist
│   └── dashboard_preview.html                 # Offline copy of the interactive dashboard
├── docs/
│   ├── data_cleaning_log.md                   # Every issue found & how it was fixed
│   ├── data_dictionary.md                     # Columns, Star Schema, KPI & rule definitions
│   ├── insights_and_conclusions.md            # Findings, answers & recommendations
│   └── verified_metrics.json                  # Cross-checked query outputs
├── tests/
│   └── test_data_quality.py                   # Automated schema, quality & KPI parity tests
├── screenshots/
│   ├── 01_dashboard_overview.png              # Full dashboard preview
│   ├── 02_subject_performance.png             # Subject avg & pass rate chart
│   └── 03_semester_exam_comparison.png        # Semester & exam progress chart
└── scripts/
    ├── generate_and_clean_data.py             # Generates raw/clean data + Excel file
    ├── verify_sql_logic.py                    # Double-checks SQL math with SQLite
    └── generate_charts.py                     # Builds PNGs + interactive HTML dashboard
```

---

## How to Run It

1. **Try the interactive dashboard:** Open `index.html` in your browser (or visit the GitHub Pages link once enabled).
2. **Explore the Excel workbook:** Open `data/excel/student_performance_analysis.xlsx` (`Overview`, `KPI_Summary`, `Student_Summary`, `Cleaning_Log`).
3. **Set up MySQL (optional):**
   - Run `sql/01_create_database.sql`.
   - Import `data/cleaned/student_performance_cleaned.csv` via Workbench's **Table Data Import Wizard** (or `sql/02_load_data.sql`).
   - Run `sql/03_analysis_queries.sql` for all KPIs and business answers.
   - Run `sql/04_star_schema.sql` to build the Star Schema and try:
     ```sql
     CALL sp_student_report(108);
     CALL sp_at_risk_students(40);
     ```
4. **Run automated tests:**
   ```bash
   pip install -r requirements.txt pytest
   pytest -v
   ```
5. **Build the Power BI `.pbix`:** Follow [powerbi/powerbi_build_guide.md](powerbi/powerbi_build_guide.md).

---

## Additional Charts

### Subject-wise Performance
![Subject Performance](screenshots/02_subject_performance.png)

### Semester & Exam Progress
![Semester and Exam Comparison](screenshots/03_semester_exam_comparison.png)

---

## Assumptions & Future Ideas

- **Default pass criteria:** at least **40%** in *every* subject (adjustable via the slider in the web dashboard, `p_pass_threshold` in MySQL stored procedures, or in DAX).
- **Performance categories:** Excellent (`75%+`), Good (`60%–74.99%`), Average (`40%–59.99%`), Needs Improvement (`<40%`).
- **Dataset:** Synthetic academic data generated specifically for this project — no real student data is included.
- **Next ideas:** Add attendance/study hours for correlation analysis, multi-year semester trends, PDF report card exports, or an at-risk prediction model.
