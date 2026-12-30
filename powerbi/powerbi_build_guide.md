# Power BI Dashboard Build Guide

Since `.pbix` files can only be saved from **Power BI Desktop**, this guide walks you through putting the dashboard together in about 15–20 minutes using the ready-made files in this folder.

## 1. Load the Data

You have two options:

- **Option A — From MySQL (recommended for the full PRD flow):**
  1. Run `sql/01_create_database.sql` and import the CSV via `sql/02_load_data.sql`.
  2. In Power BI Desktop: **Get Data → Database → MySQL Database**.
  3. Server: `localhost` | Database: `student_performance_db`.
  4. Select the `student_marks` table (you don't need `vw_student_overall` for dynamic filtering because our DAX measures calculate everything live under any slicer!).
- **Option B — Directly from CSV (quickest):**
  1. **Get Data → Text/CSV** → choose `data/cleaned/student_performance_cleaned.csv`.
  2. Rename the query to `student_marks` so every DAX formula in `dax_measures.dax` works without editing.

Check column data types in **Power Query**:
- `Student_ID` → Whole Number
- `Student_Name` → Text
- `Subject` → Text
- `Marks` → Decimal Number
- `Total_Marks` → Decimal Number
- `Exam_Type` → Text
- `Semester` → Whole Number

Click **Close & Apply**.

## 2. Import the Custom Theme

1. Go to **View → Themes → Browse for themes**.
2. Select `powerbi/powerbi_theme.json`.

This gives you the clean navy/teal/coral look and rounded white visual cards automatically.

## 3. Add the DAX Measures & Helper Tables

1. Optional (keeps things tidy): click **Enter Data**, create a blank table named `_Measures`, and delete its dummy column after adding your first measure.
2. Open `powerbi/dax_measures.dax` and paste each measure via **Modeling → New Measure**.
3. Create the two tiny disconnected tables at the bottom of `dax_measures.dax` (`Category_List` and `Pass_Fail_List`) using **Modeling → New Table**.
4. Sort `Category_List[Category]` by `Category_List[SortOrder]` (**Column tools → Sort by column**) so bars always appear in order: *Excellent → Good → Average → Needs Improvement*.
5. Add the two measures (`Students In Category` and `Students In Pass Status`) so both charts dynamically react to every slicer!

## 4. Build the Dashboard Layout (16:9 Canvas)

Match the layout shown in `screenshots/01_dashboard_overview.png` or `powerbi/dashboard_preview.html`:

- **Top Header Bar:** Title (`Student Performance Analysis Dashboard`) + subtitle on the left, **4 slicers** on the right (Dropdown style):
  - `Semester`
  - `Exam_Type`
  - `Subject`
  - `Student_Name`
- **Row 1 — 5 KPI Cards (Section A):**
  - `Total Students`
  - `Average Percentage`
  - `Highest Percentage`
  - `Lowest Percentage`
  - `Pass Percentage` (subtitle/tooltip: `Total Pass` & `Total Fail`)
- **Row 2 — 3 Visuals (Section B):**
  - **Left — Horizontal Bar Chart:** Subject-wise Average (`Subject` on Y-axis, `Average Marks` on X-axis, turn on Data Labels).
  - **Middle — Horizontal Bar Chart:** Top 10 Student Rankings (`Student_Name` on Y-axis, `Average Percentage` on X-axis; apply a Visual Filter → Top N = 10 by `Average Percentage`).
  - **Right — Donut Chart:** Pass vs Fail (`Pass_Fail_List[Status]` as Legend, `Students In Pass Status` as Values; set Pass = `#1F9D8B`, Fail = `#D64550`).
- **Row 3 — 2 Visuals (Section B):**
  - **Left — Clustered Column Chart:** Performance Categories (`Category_List[Category]` on X-axis, `Students In Category` on Y-axis).
  - **Right — Table Visual:** Student Records (`Student_ID`, `Student Rank`, `Student_Name`, `Student Percentage`, `Student Status`, `Performance Category`). Keeping `Student_ID` in the table ensures `Student Rank` stays accurate even if two students ever share the same name. Add conditional formatting on `Student Status` (green text for Pass, red text for Fail).

## 5. Quick Validation Check (Unfiltered)

Before saving, clear all slicers and verify your Power BI cards match `sql/03_analysis_queries.sql`:

| KPI | Expected Value |
|---|---:|
| Total Students | 80 |
| Average Percentage | 63.62% |
| Highest Percentage | 93.08% |
| Lowest Percentage | 33.40% |
| Total Pass | 51 |
| Total Fail | 29 |
| Pass Percentage | 63.75% |

Also test each filter one by one:
- Filter `Semester = 1` → Avg **62.43%**, Pass Rate **67.50%** (54/80)
- Filter `Semester = 2` → Avg **64.82%**, Pass Rate **73.75%** (59/80)
- Filter `Subject = Mathematics` → Avg **53.87**

## 6. Save & Push

Save the file as `powerbi/student_performance_dashboard.pbix`, export or screenshot the final page to `screenshots/`, and commit/push to GitHub.
