# November Attendance

A pipeline of Python scripts for processing, enriching, and reporting on student attendance at a TU Delft Speed Dating career event.

## Overview

Raw participant exports from JobTeaser (`.xls`) flow through a sequence of scripts that parse, classify, and aggregate attendance records, then produce sign-in sheets, a live schedule overview, and statistical reports.

```
jobteaser_csvs/*.xls
        │
        ▼
   process-csv.py
        │
        ▼
   event_txt/*.txt   ──► normalize-names.py (cleanup)
        │
        ├──► generate-attendance-sheets.py  →  attendance_sheets/*.docx
        ├──► generate-live-speeddates-sheet.py  →  schedule.csv
        │
        ▼
get-all-participants.py
        │
        ▼
combine_attendance_stats.py  →  ALL_STATS_COMBINED.CSV
        │
        ▼
generate_statistics.py  →  stats/STATISTICS.TXT + charts
```

---

## Scripts

### `process-csv.py`
Converts JobTeaser `.xls` exports into intermediate `.txt` files (comma-delimited).

Extracts: Last Name, First Name, time slot, programmes, study level (BSc/MSc/PhD/PDEng), Dutch-speaking

```
python process-csv.py <input_folder> <output_folder> [--languages] [--study] [--faculty] [--non-slotted]
```

| Flag | Effect |
|---|---|
| `--study` | Include Study Level and Dutch-speaking columns |
| `--languages` | Include Dutch-speaking column |
| `--faculty` | Include Faculty column |
| `--non-slotted` | Process files without time-slot columns |

---

### `normalize-names.py`
Renames files in a folder by stripping the "with ..." suffix (and trailing digits) from filenames.

```
python normalize-names.py <folder_path>
```

---

### `get-all-participants.py`
Aggregates all unique participants from a folder of `.txt` files into a single CSV, sorted by last name.

```
python get-all-participants.py <input_folder> <output.csv> [unknown.csv]
python get-all-participants.py --as-is <input_folder> <output.csv> [unknown.csv]
```

`--as-is` preserves all columns (Programmes, Study Level, Dutch-Speaking). Without it, only Last Name and First Name are kept.

The optional `unknown.csv` path captures records with unknown study levels.

---

### `combine_attendance_stats.py`
Concatenates multiple semicolon-delimited CSV files into one.

```
python combine_attendance_stats.py <source1.csv> <source2.csv> ... <output.csv>
```

---

### `generate-attendance-sheets.py`
Produces one `.docx` sign-in sheet per company from the `.txt` attendance files. Each document contains a table with Last Name, First Name, time slot, programmes, and a checkbox column for staff to mark attendance.

```
python generate-attendance-sheets.py <input_folder> <output_folder>
```

Font: Aptos 11–12 pt. Modifies the source `.txt` files in-place during preprocessing.

---

### `generate-live-speeddates-sheet.py`
Produces a CSV overview of which time slots each company occupies, with `X` marks in the relevant columns (14:00–14:15 through 16:15–16:30).

```
python generate-live-speeddates-sheet.py <input_folder> <output.csv>
```

---

### `generate_statistics.py`
Reads `ALL_STATS_COMBINED.CSV` from the current directory and produces a text report plus six PNG charts in `stats/`.

```
python generate_statistics.py
```

**Outputs**

| File | Content |
|---|---|
| `stats/STATISTICS.TXT` | Counts by study level, Dutch-Speaking; cross-tabulations |
| `stats/study_level_distribution.png` | Bar chart of BSc / MSc / PhD counts |
| `stats/programme_distribution_top10.png` | Top-10 programmes by enrolment |

**MSc rule**: if a participant is enrolled in at least one MSc programme, all their BSc entries are removed before counting.

---

### `fetch-company-contacts.py`
Extracts company contact names (up to 5 per company) from an `.xlsx` file and writes a flat CSV.

```
python fetch-company-contacts.py -i input.xlsx -o output.csv
```

---

### `split_names.py`
Splits a participant CSV into four files grouped by last-name initial: A–G, H–L, M–S, T–Z. Normalises accented characters to ASCII before grouping.

```
python split_names.py <input.csv>
```

Output files are written alongside the input with suffixes `_A-G.csv`, `_H-L.csv`, `_M-S.csv`, `_T-Z.csv`.

---

## Dependencies

```
pip install pandas openpyxl python-docx matplotlib seaborn xlrd
```

| Package | Used by |
|---|---|
| pandas | all scripts except `split_names.py`, `normalize-names.py` |
| openpyxl | `fetch-company-contacts.py` |
| python-docx | `generate-attendance-sheets.py` |
| matplotlib + seaborn | `generate_statistics.py` |
| xlrd | `process-csv.py` (`.xls` reading) |

---

## Typical Workflow

```bash
# 1. Parse JobTeaser exports
python process-csv.py jobteaser_csvs event_txt --study --languages

# 2. (Optional) Clean up filenames
python normalize-names.py event_txt

# 3. Collect all unique participants with full columns
python get-all-participants.py --as-is event_txt ATT_STATS.CSV ALL_STATS_UNKNOWN.CSV

# 4. Generate company sign-in sheets
python generate-attendance-sheets.py event_txt attendance_sheets

# 5. Generate live schedule overview
python generate-live-speeddates-sheet.py event_txt live_schedule.csv

# 6. Combine stats from multiple events (if applicable)
python combine_attendance_stats.py ALL_STATS.CSV ... ALL_STATS_COMBINED.CSV

# 7. Generate statistics report
python generate_statistics.py
```
