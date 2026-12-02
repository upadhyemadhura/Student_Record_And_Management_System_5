"""
Academic Performance Analytics Dashboard - Unit 5
Reads a student CSV, cleans data, computes NumPy/Pandas statistics,
exports reports and charts, and builds a local HTML dashboard.

Run:
  pip install -r requirements.txt
  python academic_analytics_unit5.py
  python academic_analytics_unit5.py --input my_students.csv

Expected CSV columns:
student_id,name,department,semester,subject,marks,max_marks,attendance_present,attendance_total
"""
from __future__ import annotations
import argparse
from pathlib import Path
import webbrowser
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

OUTPUT = Path("unit5_output")
REQUIRED = {
    "student_id", "name", "department", "semester", "subject", "marks",
    "max_marks", "attendance_present", "attendance_total"
}

def sample_data() -> pd.DataFrame:
    rows = [
        ("A01","Aarav","AI & DS",1,"Python",88,100,42,45),
        ("A01","Aarav","AI & DS",1,"Maths",78,100,42,45),
        ("A02","Diya","AI & DS",1,"Python",95,100,44,45),
        ("A02","Diya","AI & DS",1,"Maths",91,100,44,45),
        ("A03","Ishaan","AI & DS",1,"Python",56,100,35,45),
        ("A03","Ishaan","AI & DS",1,"Maths",62,100,35,45),
        ("A04","Meera","AI & DS",2,"Python",82,100,40,45),
        ("A04","Meera","AI & DS",2,"Maths",86,100,40,45),
        ("A05","Kabir","AI & DS",2,"Python",73,100,39,45),
        ("A05","Kabir","AI & DS",2,"Maths",69,100,39,45),
        ("A06","Sara","AI & DS",2,"Python",91,100,43,45),
        ("A06","Sara","AI & DS",2,"Maths",88,100,43,45),
    ]
    return pd.DataFrame(rows, columns=[
        "student_id","name","department","semester","subject","marks",
        "max_marks","attendance_present","attendance_total"
    ])

def load_dataset(path: Path) -> pd.DataFrame:
    if not path.exists():
        print(f"Input file {path} not found; creating sample dataset.")
        df = sample_data()
        df.to_csv(path, index=False)
        return df
    return pd.read_csv(path)

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    data = df.copy()
    for col in ["student_id","name","department","subject"]:
        data[col] = data[col].astype("string").str.strip()
    for col in ["semester","marks","max_marks","attendance_present","attendance_total"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data = data.dropna(subset=["student_id","name","subject","marks","max_marks"])
    data = data[(data["max_marks"] > 0) & (data["marks"] >= 0) &
                (data["marks"] <= data["max_marks"])]
    data["semester"] = data["semester"].fillna(0).astype(int)
    data["attendance_present"] = data["attendance_present"].fillna(0).clip(lower=0)
    data["attendance_total"] = data["attendance_total"].fillna(0).clip(lower=0)
    data = data[data["attendance_present"] <= data["attendance_total"]]
    data = data.drop_duplicates(subset=["student_id","semester","subject"], keep="last")
    data["percentage"] = data["marks"] / data["max_marks"] * 100
    data["attendance_percentage"] = np.where(
        data["attendance_total"] > 0,
        data["attendance_present"] / data["attendance_total"] * 100, 0
    )
    return data

def assign_grade(value: float) -> str:
    if value >= 90: return "A+"
    if value >= 80: return "A"
    if value >= 70: return "B"
    if value >= 60: return "C"
    if value >= 50: return "D"
    return "F"

def analyze(df: pd.DataFrame) -> dict[str, pd.DataFrame | float | str]:
    student_summary = (df.groupby(["student_id","name","department"], as_index=False)
        .agg(average_marks=("percentage","mean"),
             attendance=("attendance_percentage","mean"),
             subjects=("subject","nunique")))
    student_summary["grade"] = student_summary["average_marks"].apply(assign_grade)
    subject_summary = (df.groupby("subject", as_index=False)
        .agg(average_marks=("percentage","mean"), records=("percentage","size"))
        .sort_values("average_marks", ascending=False))
    semester_summary = (df.groupby("semester", as_index=False)
        .agg(average_marks=("percentage","mean")))
    grade_distribution = student_summary["grade"].value_counts().rename_axis("grade").reset_index(name="students")
    numeric = df["percentage"].to_numpy(dtype=float)
    return {
        "students": student_summary.sort_values("average_marks", ascending=False),
        "subjects": subject_summary,
        "semesters": semester_summary,
        "grades": grade_distribution,
        "mean": float(np.mean(numeric)) if len(numeric) else 0.0,
        "median": float(np.median(numeric)) if len(numeric) else 0.0,
        "maximum": float(np.max(numeric)) if len(numeric) else 0.0,
        "minimum": float(np.min(numeric)) if len(numeric) else 0.0,
        "std": float(np.std(numeric)) if len(numeric) else 0.0,
    }

def create_charts(df: pd.DataFrame, result: dict) -> list[str]:
    OUTPUT.mkdir(exist_ok=True)
    sns.set_theme(style="whitegrid")
    files = []
    def save(name: str):
        path = OUTPUT / name
        plt.tight_layout()
        plt.savefig(path, dpi=140, bbox_inches="tight")
        plt.close()
        files.append(name)
    plt.figure(figsize=(8,5))
    sns.barplot(data=result["subjects"], x="subject", y="average_marks")
    plt.title("Subject-wise Average Marks"); plt.ylabel("Average (%)"); save("subject_averages.png")
    plt.figure(figsize=(7,5))
    sns.countplot(data=result["students"], x="grade", order=["A+","A","B","C","D","F"])
    plt.title("Grade Distribution"); plt.xlabel("Grade"); save("grade_distribution.png")
    plt.figure(figsize=(8,5))
    sns.histplot(data=df, x="percentage", bins=10, kde=True)
    plt.title("Marks Distribution"); plt.xlabel("Marks (%)"); save("marks_histogram.png")
    plt.figure(figsize=(8,5))
    sns.boxplot(data=df, x="subject", y="percentage")
    plt.title("Subject-wise Marks Spread"); plt.ylabel("Marks (%)"); save("marks_boxplot.png")
    plt.figure(figsize=(8,5))
    sns.lineplot(data=result["semesters"], x="semester", y="average_marks", marker="o")
    plt.title("Semester Performance Trend"); plt.ylabel("Average (%)"); save("semester_trend.png")
    plt.figure(figsize=(8,5))
    pivot = df.pivot_table(index="student_id", columns="subject", values="percentage", aggfunc="mean")
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlGnBu")
    plt.title("Student–Subject Performance Heatmap"); save("performance_heatmap.png")
    return files

def write_dashboard(result: dict, chart_files: list[str]) -> Path:
    students = result["students"]
    subjects = result["subjects"]
    total = len(students)
    avg = float(students["average_marks"].mean()) if total else 0.0
    topper = students.iloc[0] if total else None
    topper_text = f"{topper['name']} ({topper['average_marks']:.2f}%)" if topper is not None else "N/A"
    low = students[students["average_marks"] < 50]["name"].tolist()
    cards = f"""
    <section class="cards">
      <article><small>Total Students</small><h2>{total}</h2></article>
      <article><small>Average Marks</small><h2>{avg:.2f}%</h2></article>
      <article><small>Highest Scorer</small><h2>{topper_text}</h2></article>
      <article><small>Mean Attendance</small><h2>{students['attendance'].mean():.2f}%</h2></article>
    </section>"""
    table = students.to_html(index=False, classes="data", float_format=lambda x: f"{x:.2f}")
    subject_table = subjects.to_html(index=False, classes="data", float_format=lambda x: f"{x:.2f}")
    images = "".join(f'<figure><img src="{name}" alt="{name}"><figcaption>{name.replace("_"," ").replace(".png","").title()}</figcaption></figure>' for name in chart_files)
    insights = f"<p>Students below 50% average: {', '.join(low) if low else 'None in this dataset'}.</p>"
    html = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
    <title>Academic Performance Dashboard</title><style>
    body{{font-family:Arial,sans-serif;margin:30px;background:#f5f7fb;color:#202938}}
    h1,h2{{color:#183153}} .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px}}
    article,.panel{{background:white;padding:18px;border-radius:10px;box-shadow:0 2px 8px #0001;margin-bottom:18px}}
    article h2{{font-size:25px}} small{{color:#566}} .data{{border-collapse:collapse;width:100%;background:white}}
    .data th,.data td{{padding:9px;border:1px solid #ddd;text-align:left}} .data th{{background:#e8eef7}}
    .charts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:15px}}
    img{{width:100%;height:auto}} figure{{margin:0;background:white;padding:12px;border-radius:10px}}
    </style></head><body><h1>Academic Performance Dashboard</h1>
    <p>Generated from the cleaned student academic dataset.</p>{cards}
    <div class="panel"><h2>Academic Insights</h2>{insights}
    <p>NumPy summary — mean: {result['mean']:.2f}%, median: {result['median']:.2f}%,
    maximum: {result['maximum']:.2f}%, minimum: {result['minimum']:.2f}%,
    standard deviation: {result['std']:.2f}%.</p></div>
    <div class="panel"><h2>Student Performance</h2>{table}</div>
    <div class="panel"><h2>Subject Performance</h2>{subject_table}</div>
    <h2>Visualizations</h2><div class="charts">{images}</div></body></html>"""
    path = OUTPUT / "dashboard.html"
    path.write_text(html, encoding="utf-8")
    return path

def main() -> None:
    parser = argparse.ArgumentParser(description="Academic performance analytics")
    parser.add_argument("--input", default="student_dataset.csv", help="Input CSV path")
    parser.add_argument("--no-open", action="store_true", help="Do not open dashboard in browser")
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    raw = load_dataset(Path(args.input))
    clean = clean_data(raw)
    if clean.empty:
        raise SystemExit("No valid records remain after cleaning. Check the input CSV.")
    clean.to_csv(OUTPUT / "cleaned_dataset.csv", index=False)
    result = analyze(clean)
    result["students"].to_csv(OUTPUT / "student_summary.csv", index=False)
    result["subjects"].to_csv(OUTPUT / "subject_summary.csv", index=False)
    charts = create_charts(clean, result)
    dashboard = write_dashboard(result, charts)
    print("\nNUMPY STATISTICS")
    for key in ["mean","median","maximum","minimum","std"]:
        print(f"{key.title()}: {result[key]:.2f}%")
    print("\nTOP STUDENTS")
    print(result["students"].head(5).to_string(index=False))
    print(f"\nDashboard: {dashboard.resolve()}")
    if not args.no_open:
        webbrowser.open(dashboard.resolve().as_uri())

if __name__ == "__main__":
    main()
