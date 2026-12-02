# Unit 5 — Academic Performance Analytics Dashboard

**Student:** Madhura Amit Upadhye  
**PRN:** 2126UDSF1102  
**Department:** AI & DS  
**Language:** Python

## Overview
This project extends a student academic record system into an analytics workflow using NumPy, Pandas, Matplotlib, and Seaborn. It imports a CSV dataset, validates and cleans records, calculates statistical summaries, identifies toppers and students needing support, creates visualizations, and exports a local HTML dashboard.

## Requirements
Python 3.10 or later. Install packages:
```bash
pip install -r requirements.txt
```

## Run
```bash
python code.py
```
If `student_dataset.csv` is not present, the program creates a small demonstration dataset. To use your own:
```bash
python code.py --input path/to/your_file.csv
```
Use `--no-open` to prevent automatic browser launch.

## CSV columns
`student_id,name,department,semester,subject,marks,max_marks,attendance_present,attendance_total`

Marks must be between zero and `max_marks`; attendance present must not exceed total sessions.

## Outputs
The `unit5_output/` folder contains:
- `cleaned_dataset.csv`
- `student_summary.csv`
- `subject_summary.csv`
- PNG charts: subject averages, grade distribution, marks histogram, box plot, semester trend, and performance heatmap
- `dashboard.html`

## Analysis
NumPy calculates mean, median, maximum, minimum, and population standard deviation. Pandas performs inspection, missing-value handling, filtering, duplicate removal, grouping, aggregation, sorting, grade assignment, and attendance analysis.

## Testing checklist
1. Run with the generated sample dataset.
2. Confirm a cleaned CSV and summary files are exported.
3. Check the student count and highest scorer in the dashboard.
4. Compare NumPy mean/median with a manual calculation on a small sample.
5. Test missing required columns and invalid marks.
6. Confirm all chart PNGs and `dashboard.html` are created.
7. Run with `--no-open` to test non-interactive execution.

## Files
- `code.py` — complete analytics source
- `requirements.txt` — dependencies
- `documentation.docx` — documentation

## Limitations and future work
The supplied dataset is synthetic and intended for demonstration, not real institutional decisions. Future improvements include database integration, authentication, interactive filters, richer semester/course modeling, export to PDF, and privacy controls.
