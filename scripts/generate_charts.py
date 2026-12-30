"""
Generate clean dashboard-style preview charts (PNG) and a standalone interactive
HTML dashboard preview powered by the real cleaned CSV dataset.
"""

import json
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned", "student_performance_cleaned.csv")
SHOTS_DIR = os.path.join(BASE_DIR, "screenshots")
HTML_PATH = os.path.join(BASE_DIR, "powerbi", "dashboard_preview.html")
PAGES_INDEX_PATH = os.path.join(BASE_DIR, "index.html")

# Theme palette (matches powerbi/powerbi_theme.json)
NAVY = "#1B365D"
BLUE = "#2E6DA4"
TEAL = "#1F9D8B"
AMBER = "#E69F00"
CORAL = "#D64550"
BG = "#F4F6F9"
TEXT = "#1F2937"
MUTED = "#64748B"
GRID = "#E2E8F0"


def get_cat(p):
    if p >= 75:
        return "Excellent"
    if p >= 60:
        return "Good"
    if p >= 40:
        return "Average"
    return "Needs Improvement"


def short_name(full_name):
    """Safely shorten a name like 'Kavya Mehta' -> 'Kavya M.' without assuming two words."""
    parts = str(full_name).strip().split()
    if len(parts) >= 2:
        return f"{parts[0]} {parts[-1][0]}."
    return parts[0] if parts else "Unknown"


def build_overview_png(student_df, subj_df):
    ranked = student_df.sort_values("Avg_Pct", ascending=False).reset_index(drop=True)
    ranked["Rank"] = ranked.index + 1

    total_students = len(ranked)
    avg_pct = ranked["Avg_Pct"].mean()
    top_row = ranked.iloc[0]
    low_row = ranked.iloc[-1]
    pass_count = int((ranked["Pass_Status"] == "Pass").sum())
    fail_count = total_students - pass_count
    pass_pct = (pass_count / total_students) * 100

    top10_df = ranked.head(10).iloc[::-1]
    cat_order = ["Excellent", "Good", "Average", "Needs Improvement"]
    cat_counts = [int((ranked["Category"] == c).sum()) for c in cat_order]

    fig = plt.figure(figsize=(16, 9.2), facecolor=BG)
    gs = gridspec.GridSpec(3, 3, height_ratios=[0.95, 2.35, 2.1], hspace=0.42, wspace=0.28,
                           left=0.095, right=0.965, top=0.87, bottom=0.07)

    fig.text(0.05, 0.94, "Student Performance Analysis Dashboard", fontsize=20, fontweight="bold", color=NAVY)
    fig.text(0.05, 0.908, f"Preview layout matching Power BI design  •  {total_students} Students  •  {len(subj_df)} Subjects  •  Semesters 1 & 2 (Mid-Term & Final)",
             fontsize=10.5, color=MUTED)
    fig.text(0.965, 0.928, "Filters: All Semesters | All Exams | All Subjects", fontsize=9.5, color=BLUE,
             ha="right", va="center",
             bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor=GRID, linewidth=1))

    # Derive KPI subtitles dynamically from ranked data
    kpi_specs = [
        ("Total Students", f"{total_students}", "Unique enrolled", NAVY),
        ("Average Percentage", f"{avg_pct:.2f}%", "Mean of student avgs", BLUE),
        ("Highest Percentage", f"{top_row['Avg_Pct']:.2f}%", f"{top_row['Student_Name']} (#{int(top_row['Student_ID'])})", TEAL),
        ("Lowest Percentage", f"{low_row['Avg_Pct']:.2f}%", f"{low_row['Student_Name']} (#{int(low_row['Student_ID'])})", CORAL),
        ("Pass Percentage", f"{pass_pct:.2f}%", f"{pass_count} Pass  |  {fail_count} Fail", TEAL),
    ]
    kpi_gs = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for idx, (label, val, sub, color) in enumerate(kpi_specs):
        ax = fig.add_subplot(kpi_gs[idx])
        ax.set_facecolor("white")
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(GRID)
            spine.set_linewidth(1)
        ax.plot([0, 0], [0, 1], color=color, linewidth=6, transform=ax.transAxes, clip_on=False)
        ax.text(0.08, 0.72, label.upper(), fontsize=8.2, fontweight="bold", color=MUTED, transform=ax.transAxes)
        ax.text(0.08, 0.36, val, fontsize=19, fontweight="bold", color=color, transform=ax.transAxes)
        ax.text(0.08, 0.12, sub, fontsize=8.0, color=MUTED, transform=ax.transAxes)

    # Panel B1: Subject-wise Average
    ax1 = fig.add_subplot(gs[1, 0])
    ax1.set_facecolor("white")
    subj_colors = [CORAL if s == "Mathematics" else BLUE for s in subj_df["Subject"]]
    bars = ax1.barh(subj_df["Subject"], subj_df["Avg_Marks"], color=subj_colors, height=0.58)
    ax1.set_xlim(0, 86)
    ax1.set_title("Subject-wise Average Marks", fontsize=11.5, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax1.grid(axis="x", color=GRID, linestyle="--", linewidth=0.7)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)
    for bar, val in zip(bars, subj_df["Avg_Marks"]):
        ax1.text(val + 1.2, bar.get_y() + bar.get_height()/2, f"{val:.1f}", va="center", fontsize=9, fontweight="bold", color=TEXT)
    ax1.tick_params(axis="y", labelsize=9)
    ax1.tick_params(axis="x", labelsize=8.5, colors=MUTED)

    # Panel B2: Top 10 Student Rankings
    ax2 = fig.add_subplot(gs[1, 1])
    ax2.set_facecolor("white")
    labels_top10 = [short_name(n) for n in top10_df["Student_Name"]]
    bars2 = ax2.barh(labels_top10, top10_df["Avg_Pct"], color=TEAL, height=0.62)
    ax2.set_xlim(max(0, float(top10_df["Avg_Pct"].min()) - 5), min(102, float(top10_df["Avg_Pct"].max()) + 5))
    ax2.set_title("Top 10 Performing Students (%)", fontsize=11.5, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax2.grid(axis="x", color=GRID, linestyle="--", linewidth=0.7)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)
    for bar, val in zip(bars2, top10_df["Avg_Pct"]):
        ax2.text(val + 0.35, bar.get_y() + bar.get_height()/2, f"{val:.1f}%", va="center", fontsize=8.3, fontweight="bold", color=TEXT)
    ax2.tick_params(axis="y", labelsize=8.5)
    ax2.tick_params(axis="x", labelsize=8.5, colors=MUTED)

    # Panel B3: Pass vs Fail Donut
    ax3 = fig.add_subplot(gs[1, 2])
    ax3.set_facecolor("white")
    _, _, autotexts = ax3.pie(
        [pass_count, fail_count],
        labels=[f"Pass\n({pass_count})", f"Fail\n({fail_count})"],
        colors=[TEAL, CORAL],
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.74,
        wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
        textprops=dict(fontsize=9.5, color=TEXT),
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontweight("bold")
        at.set_fontsize(9)
    ax3.text(0, 0.05, f"{pass_pct:.2f}%", ha="center", va="center", fontsize=15.5, fontweight="bold", color=NAVY)
    ax3.text(0, -0.16, "Passed All", ha="center", va="center", fontsize=8.5, color=MUTED)
    ax3.set_title("Pass vs Fail Distribution", fontsize=11.5, fontweight="bold", color=NAVY, loc="left", pad=10)

    # Panel C1: Performance Categories
    ax4 = fig.add_subplot(gs[2, 0])
    ax4.set_facecolor("white")
    cat_colors = [TEAL, BLUE, AMBER, CORAL]
    bars4 = ax4.bar(["Excellent\n(75%+)", "Good\n(60–74%)", "Average\n(40–59%)", "Needs\nImprov."],
                    cat_counts, color=cat_colors, width=0.58)
    ax4.set_ylim(0, max(cat_counts) + 7)
    ax4.set_title("Performance Categories (Students)", fontsize=11.5, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax4.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7)
    ax4.set_axisbelow(True)
    ax4.spines["top"].set_visible(False); ax4.spines["right"].set_visible(False)
    for bar, val in zip(bars4, cat_counts):
        ax4.text(bar.get_x() + bar.get_width()/2, val + 0.9, str(val), ha="center", fontsize=9.5, fontweight="bold", color=TEXT)
    ax4.tick_params(axis="x", labelsize=8.5)
    ax4.tick_params(axis="y", labelsize=8.5, colors=MUTED)

    # Panel C2: Sample Student Records Table
    ax5 = fig.add_subplot(gs[2, 1:])
    ax5.set_facecolor("white")
    ax5.axis("off")
    ax5.set_title("Sample Student Records (Top 3, Hidden-Fail Alert & Bottom 2)", fontsize=11.5, fontweight="bold", color=NAVY, loc="left", pad=8)

    hidden_sample = ranked[(ranked["Pass_Status"] == "Fail") & (ranked["Avg_Pct"] >= 40)].head(1)
    table_df = pd.concat([ranked.head(3), hidden_sample, ranked.tail(2)], ignore_index=True)
    rows_text = [
        [int(r.Rank), int(r.Student_ID), r.Student_Name, f"{r.Avg_Pct:.2f}%", f"{r.Min_Mark:.1f}", r.Pass_Status, r.Category]
        for r in table_df.itertuples()
    ]
    tbl = ax5.table(
        cellText=rows_text,
        colLabels=["Rank", "ID", "Student Name", "Avg %", "Lowest", "Status", "Category"],
        loc="center",
        cellLoc="center",
        bbox=[0.0, 0.02, 1.0, 0.90],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.8)
    col_widths = [0.08, 0.08, 0.25, 0.12, 0.10, 0.11, 0.26]
    for (r, c), cell in tbl.get_celld().items():
        cell.set_width(col_widths[c])
        cell.set_edgecolor(GRID)
        if r == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if r % 2 == 0 else "white")
            if c == 5:
                status_val = rows_text[r - 1][5]
                cell.set_text_props(color=TEAL if status_val == "Pass" else CORAL, fontweight="bold")

    fig.savefig(os.path.join(SHOTS_DIR, "01_dashboard_overview.png"), dpi=160, facecolor=BG)
    plt.close(fig)


def build_subject_png(df):
    # Vectorized unique-student failure count (avoids global df lookup inside groupby lambda)
    unique_fail = df[df["Marks"] < 40].groupby("Subject")["Student_ID"].nunique()
    subj_full = (
        df.groupby("Subject", as_index=False)
          .agg(
              Avg_Marks=("Marks", "mean"),
              Pass_Rate=("Marks", lambda s: (s >= 40).mean() * 100),
          )
          .sort_values("Avg_Marks", ascending=False)
    )
    subj_full["Unique_Fail"] = subj_full["Subject"].map(unique_fail).fillna(0).astype(int)

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(13, 5.2), facecolor=BG)
    fig.suptitle("Subject-wise Performance Breakdown", fontsize=16, fontweight="bold", color=NAVY, y=0.97)

    colors_l = [CORAL if s == "Mathematics" else BLUE for s in subj_full["Subject"]]
    b1 = ax_l.bar(subj_full["Subject"], subj_full["Avg_Marks"], color=colors_l, width=0.58)
    ax_l.set_ylim(0, 86)
    ax_l.axhline(40, color=CORAL, linestyle="--", linewidth=1, label="Pass Mark (40)")
    ax_l.set_title("Average Marks per Subject (out of 100)", fontsize=11, fontweight="bold", color=NAVY)
    ax_l.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7); ax_l.set_axisbelow(True)
    ax_l.spines["top"].set_visible(False); ax_l.spines["right"].set_visible(False)
    for bar, val in zip(b1, subj_full["Avg_Marks"]):
        ax_l.text(bar.get_x() + bar.get_width()/2, val + 1.5, f"{val:.2f}", ha="center", fontsize=9, fontweight="bold", color=TEXT)
    ax_l.tick_params(axis="x", rotation=15, labelsize=9)
    ax_l.legend(fontsize=8.5)

    colors_r = [CORAL if p < 85 else (AMBER if p < 92 else TEAL) for p in subj_full["Pass_Rate"]]
    b2 = ax_r.bar(subj_full["Subject"], subj_full["Pass_Rate"], color=colors_r, width=0.58)
    ax_r.set_ylim(60, 106)
    ax_r.set_title("Subject Exam-Entry Pass Rate (%)", fontsize=11, fontweight="bold", color=NAVY)
    ax_r.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7); ax_r.set_axisbelow(True)
    ax_r.spines["top"].set_visible(False); ax_r.spines["right"].set_visible(False)
    for bar, val, uf in zip(b2, subj_full["Pass_Rate"], subj_full["Unique_Fail"]):
        ax_r.text(bar.get_x() + bar.get_width()/2, val + 0.9, f"{val:.1f}%\n({uf} stu. failed)", ha="center", fontsize=8, fontweight="bold", color=TEXT)
    ax_r.tick_params(axis="x", rotation=15, labelsize=9)

    fig.tight_layout(rect=[0, 0.02, 1, 0.92])
    fig.savefig(os.path.join(SHOTS_DIR, "02_subject_performance.png"), dpi=160, facecolor=BG)
    plt.close(fig)


def build_semester_png(df):
    sem_exam_map = df.groupby(["Semester", "Exam_Type"])["Marks"].mean().to_dict()
    semesters = sorted(df["Semester"].unique())
    mid_vals = [float(sem_exam_map.get((s, "Mid-Term"), 0.0)) for s in semesters]
    fin_vals = [float(sem_exam_map.get((s, "Final"), 0.0)) for s in semesters]

    sem_pass = []
    for s in semesters:
        sub = df[df["Semester"] == s]
        st_min = sub.groupby("Student_ID")["Marks"].min()
        sem_pass.append(float((st_min >= 40).mean() * 100) if len(st_min) else 0.0)

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(12.2, 4.8), facecolor=BG)
    fig.suptitle("Semester & Exam-Type Progress", fontsize=16, fontweight="bold", color=NAVY, y=0.97)

    x = np.arange(len(semesters))
    w = 0.34
    b_m = ax_l.bar(x - w/2, mid_vals, w, label="Mid-Term", color=BLUE)
    b_f = ax_l.bar(x + w/2, fin_vals, w, label="Final", color=TEAL)
    ax_l.set_xticks(x)
    ax_l.set_xticklabels([f"Semester {s}" for s in semesters], fontsize=10)
    ax_l.set_ylim(50, 76)
    ax_l.set_title("Average Marks: Mid-Term vs Final", fontsize=11, fontweight="bold", color=NAVY)
    ax_l.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7); ax_l.set_axisbelow(True)
    ax_l.spines["top"].set_visible(False); ax_l.spines["right"].set_visible(False)
    for bar in list(b_m) + list(b_f):
        ax_l.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, f"{bar.get_height():.2f}", ha="center", fontsize=8.8, fontweight="bold", color=TEXT)
    ax_l.legend(fontsize=9)

    bp = ax_r.bar([f"Semester {s}" for s in semesters], sem_pass, color=[BLUE, TEAL][:len(semesters)], width=0.48)
    ax_r.set_ylim(50, 86)
    ax_r.set_title("Overall Pass Percentage by Semester", fontsize=11, fontweight="bold", color=NAVY)
    ax_r.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7); ax_r.set_axisbelow(True)
    ax_r.spines["top"].set_visible(False); ax_r.spines["right"].set_visible(False)
    for bar, val in zip(bp, sem_pass):
        ax_r.text(bar.get_x() + bar.get_width()/2, val + 0.8, f"{val:.2f}%", ha="center", fontsize=9.5, fontweight="bold", color=TEXT)

    fig.tight_layout(rect=[0, 0.02, 1, 0.92])
    fig.savefig(os.path.join(SHOTS_DIR, "03_semester_exam_comparison.png"), dpi=160, facecolor=BG)
    plt.close(fig)


def build_html_preview(df):
    records_compact = [
        [int(r.Student_ID), r.Student_Name, r.Subject, float(r.Marks), float(r.Total_Marks), r.Exam_Type, int(r.Semester)]
        for r in df.itertuples(index=False)
    ]
    # Escape closing script tags so embedded JSON can never break out of <script>
    data_json = json.dumps(records_compact).replace("</", "<\\/")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Student Performance Analysis Dashboard</title>
<style>
  :root {{
    --navy: #1B365D;
    --blue: #2E6DA4;
    --teal: #1F9D8B;
    --amber: #E69F00;
    --coral: #D64550;
    --bg: #F4F6F9;
    --card: #FFFFFF;
    --border: #E2E8F0;
    --text: #1F2937;
    --muted: #64748B;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); padding: 18px 22px; }}
  header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; }}
  header h1 {{ font-size: 21px; color: var(--navy); }}
  header p {{ font-size: 12.5px; color: var(--muted); margin-top: 2px; }}
  .filters {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: flex-end; }}
  .filters label {{ display: flex; flex-direction: column; font-size: 11px; font-weight: 600; color: var(--muted); gap: 3px; }}
  .filters select, .filters button, .toolbar input, .toolbar button {{
    padding: 6px 10px; border: 1px solid var(--border); border-radius: 6px;
    background: var(--card); color: var(--text); font-size: 12.5px; cursor: pointer;
  }}
  .filters select {{ min-width: 125px; }}
  .btn-primary {{ background: var(--navy) !important; color: white !important; border: none !important; font-weight: 600; }}
  .btn-primary:hover {{ opacity: 0.92; }}
  .slider-wrap {{ display: flex; flex-direction: column; font-size: 11px; font-weight: 600; color: var(--muted); gap: 3px; min-width: 145px; }}
  .slider-wrap span strong {{ color: var(--navy); }}
  .slider-wrap input[type="range"] {{ accent-color: var(--teal); cursor: pointer; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 12px; margin-bottom: 14px; }}
  .kpi {{
    background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px;
    border-left: 5px solid var(--navy);
  }}
  .kpi.blue {{ border-left-color: var(--blue); }}
  .kpi.teal {{ border-left-color: var(--teal); }}
  .kpi.coral {{ border-left-color: var(--coral); }}
  .kpi .lbl {{ font-size: 11px; font-weight: 700; text-transform: uppercase; color: var(--muted); letter-spacing: 0.4px; }}
  .kpi .val {{ font-size: 26px; font-weight: 700; color: var(--navy); margin: 4px 0 2px; }}
  .kpi .sub {{ font-size: 11.5px; color: var(--muted); }}
  .grid-2 {{ display: grid; grid-template-columns: 1.15fr 1.15fr 0.9fr; gap: 14px; margin-bottom: 14px; }}
  .grid-bottom {{ display: grid; grid-template-columns: 0.85fr 1.65fr; gap: 14px; }}
  @media (max-width: 1024px) {{
    .grid-2, .grid-bottom {{ grid-template-columns: 1fr; }}
  }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; }}
  .card h2 {{ font-size: 13.5px; color: var(--navy); margin-bottom: 10px; }}
  .card-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; }}
  .card-head h2 {{ margin-bottom: 0; }}
  .toolbar {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .toolbar input {{ cursor: text; min-width: 165px; padding: 5px 9px; font-size: 12px; }}
  .chip {{ padding: 4px 10px; border: 1px solid var(--border); border-radius: 999px; background: #F8FAFC; font-size: 11.5px; color: var(--text); cursor: pointer; }}
  .chip.active {{ background: var(--navy); color: white; border-color: var(--navy); font-weight: 600; }}
  .bar-row {{ display: grid; grid-template-columns: 128px 1fr 52px; align-items: center; gap: 8px; margin-bottom: 7px; font-size: 12px; }}
  .bar-track {{ background: #EEF2F6; height: 16px; border-radius: 4px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 4px; transition: width 0.25s ease; }}
  .bar-val {{ text-align: right; font-weight: 700; font-size: 11.8px; }}
  .donut-wrap {{ display: flex; flex-direction: column; align-items: center; gap: 10px; }}
  .legend {{ display: flex; gap: 16px; font-size: 12.5px; }}
  .dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; margin-right: 5px; }}
  .col-chart {{ display: flex; align-items: flex-end; justify-content: space-around; height: 185px; padding-top: 18px; border-bottom: 1px solid var(--border); }}
  .col-item {{ display: flex; flex-direction: column; align-items: center; gap: 5px; width: 22%; height: 100%; justify-content: flex-end; }}
  .col-bar {{ width: 70%; border-radius: 5px 5px 0 0; transition: height 0.25s ease; }}
  .col-count {{ font-size: 12px; font-weight: 700; }}
  .col-lbl {{ font-size: 11px; color: var(--muted); text-align: center; margin-top: 6px; line-height: 1.2; }}
  .table-wrap {{ max-height: 265px; overflow-y: auto; border: 1px solid var(--border); border-radius: 6px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.2px; }}
  th {{ position: sticky; top: 0; background: var(--navy); color: white; padding: 7px 8px; text-align: left; cursor: pointer; user-select: none; white-space: nowrap; }}
  th:hover {{ background: #25487A; }}
  td {{ padding: 6px 8px; border-bottom: 1px solid var(--border); }}
  tbody tr {{ cursor: pointer; }}
  tbody tr:hover td {{ background: #EBF3FA !important; }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  .badge-pass {{ color: var(--teal); font-weight: 700; }}
  .badge-fail {{ color: var(--coral); font-weight: 700; }}
  .hint {{ font-size: 11px; color: var(--muted); margin-top: 6px; }}
  footer {{ margin-top: 14px; font-size: 11.5px; color: var(--muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }}
  /* Modal */
  .modal-bg {{ display: none; position: fixed; inset: 0; background: rgba(15, 23, 42, 0.45); align-items: center; justify-content: center; padding: 16px; z-index: 50; }}
  .modal-bg.open {{ display: flex; }}
  .modal {{ background: white; border-radius: 10px; max-width: 600px; width: 100%; padding: 20px 22px; box-shadow: 0 20px 45px rgba(15, 23, 42, 0.25); max-height: 90vh; overflow-y: auto; }}
  .modal-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; margin-bottom: 14px; }}
  .modal-head h3 {{ color: var(--navy); font-size: 18px; }}
  .modal-close {{ background: #EEF2F6; border: none; border-radius: 6px; padding: 4px 10px; font-size: 13px; cursor: pointer; font-weight: 700; color: var(--navy); }}
  .modal-stats {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 14px; }}
  .mstat {{ background: #F8FAFC; border: 1px solid var(--border); border-radius: 6px; padding: 8px 10px; }}
  .mstat .k {{ font-size: 10.5px; color: var(--muted); text-transform: uppercase; font-weight: 700; }}
  .mstat .v {{ font-size: 17px; color: var(--navy); font-weight: 700; margin-top: 2px; }}
  .modal-section {{ margin-top: 12px; }}
  .modal-section h4 {{ font-size: 12.5px; color: var(--navy); margin-bottom: 8px; }}
</style>
</head>
<body>
  <header>
    <div>
      <h1>Student Performance Analysis Dashboard</h1>
      <p>Interactive analytics preview &bull; Click any student row for a subject &amp; exam breakdown</p>
    </div>
    <div class="filters">
      <label>Semester
        <select id="fSem"><option value="ALL">All Semesters</option><option value="1">Semester 1</option><option value="2">Semester 2</option></select>
      </label>
      <label>Exam Type
        <select id="fExam"><option value="ALL">All Exams</option><option value="Mid-Term">Mid-Term</option><option value="Final">Final</option></select>
      </label>
      <label>Subject
        <select id="fSubj"><option value="ALL">All Subjects</option></select>
      </label>
      <label>Student
        <select id="fStu"><option value="ALL">All Students</option></select>
      </label>
      <div class="slider-wrap">
        <span>Pass Mark: <strong id="passLbl">40%</strong></span>
        <input id="passSlider" type="range" min="30" max="60" step="1" value="40" />
      </div>
      <button id="btnReset" class="btn-primary" title="Reset all filters">Reset</button>
    </div>
  </header>

  <section class="kpis">
    <div class="kpi"><div class="lbl">Total Students</div><div class="val" id="kStudents">-</div><div class="sub">Unique in selection</div></div>
    <div class="kpi blue"><div class="lbl">Average Percentage</div><div class="val" id="kAvg">-</div><div class="sub">Mean student average</div></div>
    <div class="kpi teal"><div class="lbl">Highest Percentage</div><div class="val" id="kHigh">-</div><div class="sub" id="kHighName">-</div></div>
    <div class="kpi coral"><div class="lbl">Lowest Percentage</div><div class="val" id="kLow">-</div><div class="sub" id="kLowName">-</div></div>
    <div class="kpi teal"><div class="lbl">Pass Percentage</div><div class="val" id="kPassPct">-</div><div class="sub" id="kPassSplit">-</div></div>
  </section>

  <section class="grid-2">
    <div class="card">
      <h2>Subject-wise Average Marks</h2>
      <div id="chartSubjects"></div>
    </div>
    <div class="card">
      <h2>Top 10 Performing Students</h2>
      <div id="chartTop"></div>
    </div>
    <div class="card">
      <h2>Pass vs Fail Distribution</h2>
      <div class="donut-wrap">
        <svg id="donutSvg" width="170" height="170" viewBox="0 0 170 170"></svg>
        <div class="legend">
          <span><i class="dot" style="background: var(--teal);"></i>Pass: <strong id="legPass">0</strong></span>
          <span><i class="dot" style="background: var(--coral);"></i>Fail: <strong id="legFail">0</strong></span>
        </div>
      </div>
    </div>
  </section>

  <section class="grid-bottom">
    <div class="card">
      <h2>Performance Categories</h2>
      <div class="col-chart" id="chartCats"></div>
      <div style="display:flex;justify-content:space-around;">
        <div class="col-lbl" style="width:22%">Excellent<br/>(75%+)</div>
        <div class="col-lbl" style="width:22%">Good<br/>(60–74%)</div>
        <div class="col-lbl" style="width:22%">Average<br/>(40–59%)</div>
        <div class="col-lbl" style="width:22%">Needs<br/>Improv.</div>
      </div>
    </div>
    <div class="card">
      <div class="card-head">
        <h2>Student Records (<span id="tblCount">0</span>)</h2>
        <div class="toolbar">
          <input id="searchBox" type="search" placeholder="Search name or ID..." />
          <button class="chip active" data-mode="all">All</button>
          <button class="chip" data-mode="fail">At-Risk (Fail)</button>
          <button class="chip" data-mode="hidden">Hidden Fails</button>
          <button id="btnExport" class="btn-primary">Export CSV</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th data-sort="rank">Rank &#x25B4;&#x25BE;</th>
              <th data-sort="id">ID</th>
              <th data-sort="name">Student Name</th>
              <th data-sort="avg">Avg %</th>
              <th data-sort="minPct">Min Subject</th>
              <th data-sort="status">Status</th>
              <th data-sort="cat">Category</th>
            </tr>
          </thead>
          <tbody id="tblBody"></tbody>
        </table>
      </div>
      <div class="hint">Tip: Click column headers to sort, drag the Pass Mark slider for What-If analysis, or click a student row to inspect details.</div>
    </div>
  </section>

  <footer>
    <span>Pass rule: student must score &ge; <strong id="footPass">40%</strong> in every exam entry within the active filters.</span>
    <span>Student Performance Analysis Dashboard &bull; Excel / MySQL / Power BI</span>
  </footer>

  <!-- Student Deep-Dive Modal -->
  <div class="modal-bg" id="modalBg" role="dialog" aria-modal="true" aria-labelledby="modalTitle">
    <div class="modal">
      <div class="modal-head">
        <div>
          <h3 id="modalTitle">Student Report</h3>
          <p id="modalSub" style="font-size:12px;color:var(--muted);margin-top:2px;"></p>
        </div>
        <button class="modal-close" id="modalClose" aria-label="Close">Close</button>
      </div>
      <div class="modal-stats">
        <div class="mstat"><div class="k">Overall Avg</div><div class="v" id="mAvg">-</div></div>
        <div class="mstat"><div class="k">Lowest Entry</div><div class="v" id="mMin">-</div></div>
        <div class="mstat"><div class="k">Status</div><div class="v" id="mStatus">-</div></div>
      </div>
      <div class="modal-section">
        <h4>Subject-wise Average (in current filters)</h4>
        <div id="modalSubjects"></div>
      </div>
      <div class="modal-section">
        <h4>Semester &amp; Exam Progress (Mid-Term &rarr; Final)</h4>
        <div id="modalExams" style="font-size:12.2px;color:var(--text);"></div>
      </div>
    </div>
  </div>

<script>
const RAW = {data_json};
// Columns: [0:id, 1:name, 2:subject, 3:marks, 4:total, 5:exam, 6:sem]

function escapeHtml(val) {{
  return String(val)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}}

function csvCell(val) {{
  const s = String(val ?? '');
  const safe = /^[=+\\-@]/.test(s) ? "'" + s : s;
  return `"${{safe.replace(/"/g, '""')}}"`;
}}

function shortName(fullName) {{
  const parts = String(fullName || '').trim().split(/\\s+/);
  if (parts.length >= 2) return `${{parts[0]}} ${{parts[parts.length - 1][0]}}.`;
  return parts[0] || 'Unknown';
}}

function categoryOf(p) {{
  if (p >= 75) return 'Excellent';
  if (p >= 60) return 'Good';
  if (p >= 40) return 'Average';
  return 'Needs Improvement';
}}

const subjects = [...new Set(RAW.map(r => r[2]))].sort();
const stuMap = new Map();
RAW.forEach(r => {{ if (!stuMap.has(r[0])) stuMap.set(r[0], r[1]); }});
const studentEntries = [...stuMap.entries()].sort((a, b) => a[1].localeCompare(b[1]) || a[0] - b[0]);

const fSem = document.getElementById('fSem');
const fExam = document.getElementById('fExam');
const fSubj = document.getElementById('fSubj');
const fStu = document.getElementById('fStu');
const passSlider = document.getElementById('passSlider');
const searchBox = document.getElementById('searchBox');
const modalBg = document.getElementById('modalBg');

subjects.forEach(s => fSubj.add(new Option(s, s)));
studentEntries.forEach(([id, name]) => fStu.add(new Option(`${{name}} (#${{id}})`, String(id))));

let viewMode = 'all';
let sortKey = 'rank';
let sortDir = 1; // 1 = asc, -1 = desc
let lastFilteredRows = [];
let lastTableRows = [];

function getActiveRows() {{
  const sem = fSem.value, exam = fExam.value, subj = fSubj.value, stu = fStu.value;
  return RAW.filter(r =>
    (sem === 'ALL' || String(r[6]) === sem) &&
    (exam === 'ALL' || r[5] === exam) &&
    (subj === 'ALL' || r[2] === subj) &&
    (stu === 'ALL' || String(r[0]) === stu)
  );
}}

function openStudentModal(studentId) {{
  const passMark = Number(passSlider.value);
  const sRows = lastFilteredRows.filter(r => r[0] === studentId && r[4] > 0);
  if (!sRows.length) return;
  const name = sRows[0][1];
  const totM = sRows.reduce((a, r) => a + r[3], 0);
  const totMax = sRows.reduce((a, r) => a + r[4], 0);
  const avg = (totM / totMax) * 100;
  const minPct = Math.min(...sRows.map(r => (r[3] / r[4]) * 100));
  const passed = minPct >= passMark;

  document.getElementById('modalTitle').textContent = `${{name}} (#${{studentId}})`;
  document.getElementById('modalSub').textContent = `${{sRows.length}} exam entries in active filter selection • Pass threshold: ${{passMark}}%`;
  document.getElementById('mAvg').textContent = avg.toFixed(2) + '%';
  document.getElementById('mMin').textContent = minPct.toFixed(1) + '%';
  const mStatus = document.getElementById('mStatus');
  mStatus.textContent = passed ? 'Pass' : 'Fail';
  mStatus.style.color = passed ? 'var(--teal)' : 'var(--coral)';

  const bySubj = new Map();
  sRows.forEach(r => {{
    if (!bySubj.has(r[2])) bySubj.set(r[2], {{ sum: 0, tot: 0 }});
    const b = bySubj.get(r[2]); b.sum += r[3]; b.tot += r[4];
  }});
  const subjArr = [...bySubj.entries()].map(([s, v]) => ({{ s, pct: (v.sum / v.tot) * 100 }})).sort((a, b) => b.pct - a.pct);
  document.getElementById('modalSubjects').innerHTML = subjArr.map(item => `
    <div class="bar-row">
      <span>${{escapeHtml(item.s)}}</span>
      <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, Math.max(0, item.pct)).toFixed(1)}}%;background:${{item.pct < passMark ? '#D64550' : '#1F9D8B'}}"></div></div>
      <span class="bar-val">${{item.pct.toFixed(1)}}%</span>
    </div>`).join('');

  const byExam = new Map();
  sRows.forEach(r => {{
    const key = `Sem ${{r[6]}} — ${{r[5]}}`;
    if (!byExam.has(key)) byExam.set(key, {{ sum: 0, tot: 0 }});
    const b = byExam.get(key); b.sum += r[3]; b.tot += r[4];
  }});
  document.getElementById('modalExams').innerHTML = [...byExam.entries()].sort().map(([k, v]) => {{
    const pct = (v.sum / v.tot) * 100;
    return `<div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid var(--border);"><span>${{escapeHtml(k)}}</span><strong>${{pct.toFixed(2)}}%</strong></div>`;
  }}).join('');

  modalBg.classList.add('open');
}}

function render() {{
  const passMark = Number(passSlider.value);
  document.getElementById('passLbl').textContent = `${{passMark}}%`;
  document.getElementById('footPass').textContent = `${{passMark}}%`;

  const rows = getActiveRows();
  lastFilteredRows = rows;

  const byStu = new Map();
  const bySubj = new Map();
  rows.forEach(r => {{
    if (!byStu.has(r[0])) byStu.set(r[0], {{ id: r[0], name: r[1], sum: 0, tot: 0, minPct: 100 }});
    const st = byStu.get(r[0]);
    if (r[4] > 0) {{
      st.sum += r[3];
      st.tot += r[4];
      const pct = (r[3] / r[4]) * 100;
      if (pct < st.minPct) st.minPct = pct;
    }}
    if (!bySubj.has(r[2])) bySubj.set(r[2], {{ sum: 0, count: 0 }});
    const sb = bySubj.get(r[2]);
    sb.sum += r[3];
    sb.count += 1;
  }});

  const stuList = [...byStu.values()].filter(s => s.tot > 0).map(s => {{
    const avg = (s.sum / s.tot) * 100;
    return {{ ...s, avg, status: s.minPct >= passMark ? 'Pass' : 'Fail', cat: categoryOf(avg) }};
  }}).sort((a, b) => b.avg - a.avg || a.id - b.id);
  stuList.forEach((s, i) => s.rank = i + 1);

  const n = stuList.length;
  const avgAll = n ? stuList.reduce((acc, s) => acc + s.avg, 0) / n : 0;
  const passN = stuList.filter(s => s.status === 'Pass').length;
  const failN = n - passN;
  const passPct = n ? (passN / n) * 100 : 0;

  document.getElementById('kStudents').textContent = n;
  document.getElementById('kAvg').textContent = avgAll.toFixed(2) + '%';
  document.getElementById('kHigh').textContent = n ? stuList[0].avg.toFixed(2) + '%' : '-';
  document.getElementById('kHighName').textContent = n ? `${{stuList[0].name}} (#${{stuList[0].id}})` : '-';
  document.getElementById('kLow').textContent = n ? stuList[n - 1].avg.toFixed(2) + '%' : '-';
  document.getElementById('kLowName').textContent = n ? `${{stuList[n - 1].name}} (#${{stuList[n - 1].id}})` : '-';
  document.getElementById('kPassPct').textContent = passPct.toFixed(2) + '%';
  document.getElementById('kPassSplit').textContent = `${{passN}} Pass  |  ${{failN}} Fail`;

  // Subject chart
  const subjList = [...bySubj.entries()].map(([name, v]) => ({{ name, avg: v.sum / v.count }}))
    .sort((a, b) => b.avg - a.avg);
  document.getElementById('chartSubjects').innerHTML = subjList.map(s => `
    <div class="bar-row">
      <span>${{escapeHtml(s.name)}}</span>
      <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, Math.max(0, s.avg)).toFixed(1)}}%;background:${{s.avg < passMark + 15 ? '#D64550' : '#2E6DA4'}}"></div></div>
      <span class="bar-val">${{s.avg.toFixed(1)}}</span>
    </div>`).join('');

  // Top 10 students chart
  document.getElementById('chartTop').innerHTML = stuList.slice(0, 10).map(s => `
    <div class="bar-row">
      <span title="${{escapeHtml(s.name)}} (#${{escapeHtml(s.id)}})">#${{s.rank}} ${{escapeHtml(shortName(s.name))}}</span>
      <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, Math.max(0, s.avg)).toFixed(1)}}%;background:#1F9D8B"></div></div>
      <span class="bar-val">${{s.avg.toFixed(1)}}%</span>
    </div>`).join('');

  // Donut chart
  document.getElementById('legPass').textContent = passN;
  document.getElementById('legFail').textContent = failN;
  const r = 64, circ = 2 * Math.PI * r;
  const passLen = n ? (passN / n) * circ : 0;
  document.getElementById('donutSvg').innerHTML = `
    <circle cx="85" cy="85" r="${{r}}" fill="none" stroke="#D64550" stroke-width="24"></circle>
    <circle cx="85" cy="85" r="${{r}}" fill="none" stroke="#1F9D8B" stroke-width="24"
      stroke-dasharray="${{passLen}} ${{circ}}" transform="rotate(-90 85 85)"></circle>
    <text x="85" y="83" text-anchor="middle" font-size="20" font-weight="700" fill="#1B365D">${{passPct.toFixed(2)}}%</text>
    <text x="85" y="102" text-anchor="middle" font-size="11" fill="#64748B">Passed All</text>
  `;

  // Category column chart (single pass count)
  const cats = [
    ['Excellent', '#1F9D8B'],
    ['Good', '#2E6DA4'],
    ['Average', '#E69F00'],
    ['Needs Improvement', '#D64550'],
  ];
  const catTotals = Object.create(null);
  stuList.forEach(s => {{ catTotals[s.cat] = (catTotals[s.cat] || 0) + 1; }});
  const counts = cats.map(([c]) => catTotals[c] || 0);
  const maxC = Math.max(1, ...counts);
  document.getElementById('chartCats').innerHTML = cats.map(([_, col], i) => `
    <div class="col-item">
      <div class="col-count">${{counts[i]}}</div>
      <div class="col-bar" style="height:${{(counts[i] / maxC) * 140}}px;background:${{col}}"></div>
    </div>`).join('');

  // Table search, quick view chip, and sorting
  const q = searchBox.value.trim().toLowerCase();
  let tblRows = stuList.filter(s => {{
    if (viewMode === 'fail' && s.status !== 'Fail') return false;
    if (viewMode === 'hidden' && !(s.status === 'Fail' && s.avg >= passMark)) return false;
    if (q && !s.name.toLowerCase().includes(q) && !String(s.id).includes(q)) return false;
    return true;
  }});

  tblRows.sort((a, b) => {{
    const va = a[sortKey], vb = b[sortKey];
    if (typeof va === 'string') return va.localeCompare(vb) * sortDir;
    return (va - vb) * sortDir;
  }});

  lastTableRows = tblRows;
  document.getElementById('tblCount').textContent = tblRows.length;
  document.getElementById('tblBody').innerHTML = tblRows.map(s => `
    <tr data-sid="${{s.id}}">
      <td>${{s.rank}}</td>
      <td>${{escapeHtml(s.id)}}</td>
      <td>${{escapeHtml(s.name)}}</td>
      <td>${{s.avg.toFixed(2)}}%</td>
      <td>${{s.minPct.toFixed(1)}}%</td>
      <td class="${{s.status === 'Pass' ? 'badge-pass' : 'badge-fail'}}">${{escapeHtml(s.status)}}</td>
      <td>${{escapeHtml(s.cat)}}</td>
    </tr>`).join('');
}}

// Event listeners
[fSem, fExam, fSubj, fStu].forEach(el => el.addEventListener('change', render));
passSlider.addEventListener('input', render);
searchBox.addEventListener('input', render);

document.querySelectorAll('.chip').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.chip').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    viewMode = btn.dataset.mode;
    render();
  }});
}});

document.querySelectorAll('th[data-sort]').forEach(th => {{
  th.addEventListener('click', () => {{
    const key = th.dataset.sort;
    if (sortKey === key) sortDir *= -1;
    else {{ sortKey = key; sortDir = 1; }}
    render();
  }});
}});

document.getElementById('tblBody').addEventListener('click', (e) => {{
  const tr = e.target.closest('tr[data-sid]');
  if (tr) openStudentModal(Number(tr.dataset.sid));
}});

document.getElementById('modalClose').addEventListener('click', () => modalBg.classList.remove('open'));
modalBg.addEventListener('click', (e) => {{ if (e.target === modalBg) modalBg.classList.remove('open'); }});
document.addEventListener('keydown', (e) => {{ if (e.key === 'Escape') modalBg.classList.remove('open'); }});

document.getElementById('btnExport').addEventListener('click', () => {{
  const header = ['Rank', 'Student_ID', 'Student_Name', 'Average_Percentage', 'Min_Subject_Pct', 'Status', 'Category'];
  const lines = [header.join(',')];
  lastTableRows.forEach(s => {{
    lines.push([s.rank, s.id, csvCell(s.name), s.avg.toFixed(2), s.minPct.toFixed(2), csvCell(s.status), csvCell(s.cat)].join(','));
  }});
  const blob = new Blob([lines.join('\\n') + '\\n'], {{ type: 'text/csv;charset=utf-8;' }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'student_performance_filtered.csv';
  a.click();
  URL.revokeObjectURL(url);
}});

document.getElementById('btnReset').addEventListener('click', () => {{
  fSem.value = 'ALL'; fExam.value = 'ALL'; fSubj.value = 'ALL'; fStu.value = 'ALL';
  passSlider.value = '40'; searchBox.value = '';
  viewMode = 'all'; sortKey = 'rank'; sortDir = 1;
  document.querySelectorAll('.chip').forEach(b => b.classList.toggle('active', b.dataset.mode === 'all'));
  render();
}});

render();
</script>
</body>
</html>
"""
    for out_path in (HTML_PATH, PAGES_INDEX_PATH):
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)


def main():
    os.makedirs(SHOTS_DIR, exist_ok=True)
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        "axes.edgecolor": GRID,
        "axes.linewidth": 0.8,
    })

    df = pd.read_csv(CLEAN_PATH)
    student_df = (
        df.groupby(["Student_ID", "Student_Name"], as_index=False)
          .agg(Total_Marks_Obt=("Marks", "sum"), Total_Max=("Total_Marks", "sum"), Min_Mark=("Marks", "min"))
    )
    student_df["Avg_Pct"] = (student_df["Total_Marks_Obt"] / student_df["Total_Max"]) * 100
    student_df["Pass_Status"] = np.where(student_df["Min_Mark"] >= 40, "Pass", "Fail")
    student_df["Category"] = student_df["Avg_Pct"].apply(get_cat)

    subj_df = (
        df.groupby("Subject", as_index=False)
          .agg(Avg_Marks=("Marks", "mean"), Pass_Rate=("Marks", lambda s: (s >= 40).mean() * 100))
          .sort_values("Avg_Marks", ascending=True)
    )

    build_overview_png(student_df, subj_df)
    build_subject_png(df)
    build_semester_png(df)
    build_html_preview(df)

    print("Generated screenshots in:", SHOTS_DIR)
    print("Generated interactive preview:", HTML_PATH)


if __name__ == "__main__":
    main()
