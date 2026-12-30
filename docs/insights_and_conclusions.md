# Insights & Conclusions

These findings come straight from the cleaned dataset (80 students, 5 subjects, 2 semesters, Mid-Term and Final exams — 1,600 valid records total). Every number below matches `sql/03_analysis_queries.sql` and was cross-checked with `scripts/verify_sql_logic.py`.

## Answers to the 8 Business Questions

### 1. How is the class performing overall?
Pretty steady, with room to grow. Across all 80 students, the **average percentage is 63.62%**. Over 61% of the class sits in the *Good* or *Excellent* band.

### 2. Who are the top-performing students?
Here are the top 5 students overall:

| Rank | ID | Student Name | Average % | Category |
|---:|---:|---|---:|---|
| 1 | 108 | Kavya Mehta | 93.08% | Excellent |
| 2 | 112 | Pooja Rao | 92.97% | Excellent |
| 3 | 113 | Karan Malhotra | 92.67% | Excellent |
| 4 | 103 | Priya Nair | 90.65% | Excellent |
| 5 | 110 | Neha Reddy | 89.78% | Excellent |

### 3. Which students need academic improvement?
- **7 students** have an overall average below 40% (*Needs Improvement*), with the lowest being **Nitin Malhotra (#173)** at **33.40%**, followed by **Varsha Mishra (#178)** at **34.17%** and **Aryan Joshi (#169)** at **34.80%**.
- More importantly, **22 other students have an overall average of 40% or higher yet still failed** because they dropped below 40% in at least one subject. Looking only at overall averages would have missed these students.

### 4. Which subject has the highest average marks?
**Computer Science** leads with an average of **69.66 / 100** and a **96.56%** pass rate across exam entries. Only **6 students** scored below 40% in it at any point.

### 5. Which subject has the lowest average marks?
**Mathematics** is clearly the toughest subject, averaging **53.87 / 100** — nearly **16 points behind Computer Science**. Its exam-entry pass rate is **77.19%** (73 failed entries out of 320), and **28 unique students** failed Mathematics at least once.

### 6. What percentage of students passed?
Using the strict PRD rule (at least 40% in *every* subject):
- **Passed:** 51 students (**63.75%**)
- **Failed:** 29 students (**36.25%**)

### 7. How did performance change across semesters and exams?
The class improved steadily from Semester 1 to Semester 2:

| Semester | Avg Percentage | Pass Rate (Students) | Mid-Term Avg | Final Avg |
|---|---:|---:|---:|---:|
| Semester 1 | 62.43% | 67.50% (54/80) | 61.08% | 63.79% |
| Semester 2 | 64.82% | 73.75% (59/80) | 62.82% | 66.81% |

Students scored higher in **Final** exams than **Mid-Term** exams in both semesters, and overall pass rate went up by **6.25 percentage points** in Semester 2.

### 8. How are students spread across performance categories?

| Category | Criteria | Students | Share |
|---|---|---:|---:|
| Excellent | 75% and above | 18 | 22.50% |
| Good | 60% – 74.99% | 31 | 38.75% |
| Average | 40% – 59.99% | 24 | 30.00% |
| Needs Improvement | Below 40% | 7 | 8.75% |

## Practical Takeaways for Teachers & Admins

1. **Prioritise Mathematics support first.** Since 28 out of the 29 failing students struggled in Maths at least once, targeted doubt-clearing sessions or practice tests in Maths would lift the overall pass rate faster than anything else.
2. **Don't rely on overall average alone.** Tracking the *lowest subject mark* catches the 22 "hidden fail" students who look fine on paper (40%+ average) but still need help in one weak subject.
3. **Check in early after Mid-Terms.** Because Mid-Term scores consistently sit 2–4 points below Finals, running quick revision plans right after Mid-Terms gives struggling students time to recover.
4. **Watch the 7 lowest-scoring students closely.** Regular check-ins and one-on-one mentoring for the *Needs Improvement* group would make the biggest difference for them.

## Limitations & Assumptions

- This project uses a realistic synthetic sample dataset (80 students) built to match the PRD schema.
- Pass criteria is set to 40% in every subject and can easily be adjusted in the SQL view and DAX measures.
- Attendance, study hours, and teacher feedback aren't included yet — those are good ideas for a future version.
