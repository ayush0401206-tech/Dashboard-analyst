# Student Performance Analysis Dashboard

A beginner-friendly data analytics project that takes raw student exam marks, cleans them in Excel, stores and queries them in MySQL, and turns them into an interactive Power BI dashboard.

The goal is simple: instead of scrolling through messy mark sheets manually, teachers and academic coordinators can quickly see class averages, spot top and struggling students, compare subjects, and check pass/fail numbers in one place.

---

## Dashboard Preview

![Dashboard Overview](screenshots/01_dashboard_overview.png)

> Tip: Open `powerbi/dashboard_preview.html` in any browser to test all four filters (`Semester`, `Exam Type`, `Subject`, `Student Name`) offline, or follow `powerbi/powerbi_build_guide.md` to build the live `.pbix` file in Power BI Desktop.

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

More details are in [docs/insights_and_conclusions.md](docs/insights_and_conclusions.md).

---

## Tools Used

- **Microsoft Excel** — raw data review, cleaning log, validation, and formula-driven KPI checks (`SUMIF`, `AVERAGEIF`, `COUNTIFS`, `RANK`, `AGGREGATE`).
- **MySQL 8.0** — structured table with integrity checks (`CHECK` constraints + unique key), reusable summary view (`vw_student_overall`), and SQL queries for every business question.
- **Power BI** — custom navy/teal theme, dynamic DAX measures, and an interactive dashboard layout with 4 slicers.
- **Python** *(helper only)* — used to generate the sample dataset, cross-check SQL numbers, and render preview charts.

---

## Project Structure

```text
Dashboard-analyst/
├── data/
│   ├── raw/
│   │   └── student_performance_raw.csv        # Messy sample data (1,632 rows)
│   ├── cleaned/
│   │   └── student_performance_cleaned.csv    # Cleaned data ready for SQL/BI (1,600 rows)
│   └── excel/
│       └── student_performance_analysis.xlsx  # Multi-sheet workbook with live formulas
├── sql/
│   ├── 01_create_database.sql                 # Database, table, constraints & view
│   ├── 02_load_data.sql                       # Import guide + quick sanity checks
│   └── 03_analysis_queries.sql                # All KPIs & 8 business questions
├── powerbi/
│   ├── dax_measures.dax                       # Copy-paste DAX measures & helper tables
│   ├── powerbi_theme.json                     # Ready-to-import Power BI theme
│   ├── powerbi_build_guide.md                 # Step-by-step .pbix build checklist
│   └── dashboard_preview.html                 # Interactive offline browser preview
├── docs/
│   ├── data_cleaning_log.md                   # Every issue found & how it was fixed
│   ├── insights_and_conclusions.md            # Findings, answers & recommendations
│   └── verified_metrics.json                  # Cross-checked query outputs
├── screenshots/
│   ├── 01_dashboard_overview.png              # Full dashboard preview
│   ├── 02_subject_performance.png             # Subject avg & pass rate chart
│   └── 03_semester_exam_comparison.png        # Semester & exam progress chart
└── scripts/
    ├── generate_and_clean_data.py             # Generates raw/clean data + Excel file
    ├── verify_sql_logic.py                    # Double-checks SQL math with SQLite
    └── generate_charts.py                     # Builds PNGs + HTML preview
```

---

## How the Project Was Built (in Phases)

1. **Phase 1 — Data Setup & Cleaning:** Created a realistic raw dataset with messy issues on purpose (18 duplicates, 6 blank marks, 5 out-of-range marks, 3 bad student IDs, 4 missing names, and inconsistent subject/exam/semester labels). Cleaned everything down to 1,600 valid rows and built `student_performance_analysis.xlsx` with live formulas. Full details in [docs/data_cleaning_log.md](docs/data_cleaning_log.md).
2. **Phase 2 — MySQL Database & Analysis:** Built the schema with checks to block duplicates or invalid marks, loaded the cleaned data, and wrote SQL queries answering all 8 questions (overall KPIs, top/bottom students, hidden failures, subject comparisons, semester trends, and performance categories).
3. **Phase 3 — Power BI Kit & Previews:** Prepared the theme JSON, dynamic DAX measures, step-by-step build guide, static preview charts, and an interactive offline HTML preview so the dashboard logic can be tested before and after building the `.pbix`.
4. **Phase 4 — Documentation & Findings:** Wrote clear, plain-English insights and verified every metric against the SQL queries.

---

## How to Run It Yourself

1. **Explore the Excel workbook:** Open `data/excel/student_performance_analysis.xlsx` and check the `Overview`, `KPI_Summary`, and `Student_Summary` tabs.
2. **Set up MySQL:**
   - Open MySQL Workbench and run `sql/01_create_database.sql`.
   - Import `data/cleaned/student_performance_cleaned.csv` into `student_marks` using the **Table Data Import Wizard** (or the `LOAD DATA` snippet in `sql/02_load_data.sql`).
   - Run `sql/03_analysis_queries.sql` to see all KPIs and business answers.
3. **Build the Power BI dashboard:** Follow `powerbi/powerbi_build_guide.md` — import the data, load `powerbi/powerbi_theme.json`, paste the DAX measures from `powerbi/dax_measures.dax`, and save your `.pbix` in `powerbi/`.

---

## Quick Peek at Additional Charts

### Subject-wise Performance
![Subject Performance](screenshots/02_subject_performance.png)

### Semester & Exam Progress
![Semester and Exam Comparison](screenshots/03_semester_exam_comparison.png)

---

## Assumptions

- **Pass criteria:** A student needs at least **40%** in *every* subject to pass (easy to change in SQL/DAX if an institution uses a different threshold).
- **Performance categories:**
  - `75% and above` → Excellent
  - `60% – 74.99%` → Good
  - `40% – 59.99%` → Average
  - `Below 40%` → Needs Improvement
- **Dataset:** Synthetic academic data generated specifically for this project so no real student information is exposed.

---

## Future Ideas

- Add attendance data to check how attendance relates to marks.
- Track more than 2 semesters to spot multi-year trends.
- Add department/class comparisons.
- Build automated alert flags for students dropping between Mid-Term and Final exams.
