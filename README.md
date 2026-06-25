# Healthcare Data Engineering — ETL Pipeline for Diabetic Readmission Analysis

**Course:** Data Engineering (DE01) — University of Europe for Applied Sciences, Dubai  
**Dataset:** Diabetes 130-US Hospitals (1999–2008) — UCI Machine Learning Repository  
**Database:** PostgreSQL — `Healthcare_DB`

---

## Team Members

| Name | Role |
|------|------|
| Noor Ul Ain | Database Engineer — ER diagram, data loading, SQL queries & reporting |
| Nived Rathnan Puthusseri Kuniyil | Data Engineer — ETL pipeline, data cleaning, PostgreSQL schema |

---

## Project Summary

This project builds a full ETL pipeline that takes raw hospital data from a 47-column CSV file and transforms it into a clean, normalized PostgreSQL database. The dataset contains 101,766 patient visit records from 130 US hospitals across 10 years. We split the data into 5 normalized tables, loaded them using ACID-compliant transactions, and ran 7 analytical SQL queries to extract insights on diabetic readmission patterns.

---

## Folder Structure

```
Final_Project_Submission/
├── Final_Report.docx
├── data/
│   ├── raw/
│   │   ├── diabetic_data.csv
│   │   └── IDS_mapping.csv
│   └── processed/
│       ├── patients.csv
│       ├── encounters.csv
│       ├── admissions.csv
│       ├── diagnoses.csv
│       └── medications.csv
├── notebooks/
│   └── Mainpipeline.ipynb
├── scripts/
│   └── db_schema.sql
├── diagrams/
│   ├── erd_model.png
│   └── architecture.png
├── dashboards/
│   └── dashboard.pbix
├── documentation/
│   ├── README.md
│   └── tools_used.docx
└── references/
    └── citation_list.bib
```

---

## Setup Instructions

### Step 1 — Install requirements

Make sure you have the following installed:

- Python 3.x
- Jupyter Notebook
- PostgreSQL (running locally)
- Required Python libraries:

```bash
pip install pandas numpy psycopg2-binary
```

### Step 2 — Set up the database

Open pgAdmin or psql and run:

```sql
CREATE DATABASE Healthcare_DB;
```

Then run the schema file to create all 5 tables:

```bash
psql -U postgres -d Healthcare_DB -f scripts/db_schema.sql
```

### Step 3 — Add the dataset

Place the raw data files in the `data/raw/` folder:

- `diabetic_data.csv`
- `IDS_mapping.csv`

Download from: https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008

### Step 4 — Update the file path

Open `Mainpipeline.ipynb` and find the `BASE_PATH` variable at the top of the notebook. Change it to match your local project folder:

```python
BASE_PATH = r'C:\Your\Local\Path\To\Healthcare-Analysis--DE-Project'
```

Also update the PostgreSQL connection details if your password or username is different:

```python
conn = psycopg2.connect(
    host="localhost",
    database="Healthcare_DB",
    user="postgres",
    password="your_password"
)
```

### Step 5 — Run the notebook

Open `Mainpipeline.ipynb` in Jupyter and run all cells from top to bottom.

The notebook is organized by week:

| Week | Steps | What happens |
|------|-------|--------------|
| Week 1 | Steps 1–9 | Dataset exploration and missing value check |
| Week 2 | Schema design | ER diagram, db_schema.sql, PostgreSQL setup |
| Week 3 | Steps 10–13 | Cleaning, decoding, feature engineering, table split |
| Week 4 | Steps 14–22 | Load all 5 tables into PostgreSQL, verify row counts |
| Week 5 | Steps 23–30 | Run 7 analytical SQL queries |

---

## Database Schema

Five normalized tables are created from the original dataset:

| Table | Primary Key | Foreign Key | Rows |
|-------|-------------|-------------|------|
| patients | patient_nbr | — | 71,518 |
| encounters | encounter_id | patient_nbr | 101,766 |
| admissions | admission_id | encounter_id | 101,766 |
| diagnoses | diagnosis_id | encounter_id | 101,766 |
| medications | medication_id | encounter_id | 101,766 |

Four engineered columns were added during transformation:

- `age_encoded` — numeric midpoint of age bracket (in patients)
- `readmitted_binary` — 1 if readmitted within 30 days, 0 otherwise (in encounters)
- `medication_change_flag` — 1 if medication was changed during visit (in encounters)
- `diagnosis_complexity` — Low / Medium / High based on number of diagnoses (in diagnoses)

---

## Analytical Queries

7 SQL queries are run against the loaded database:

1. Readmission rates by age group
2. Admission types and early readmission rates
3. Average hospital stay by readmission status
4. Insulin usage and readmission correlation
5. Top 10 medical specialties with most early readmissions
6. Medication frequency and readmission patterns
7. Diagnosis complexity vs readmission rate

---

## Tools Used

| Tool | Purpose |
|------|---------|
| Python 3.x | ETL pipeline scripting |
| Pandas | Data extraction, cleaning, transformation |
| PostgreSQL | Relational database storage |
| psycopg2 | Python-PostgreSQL connection |
| Jupyter Notebook | Pipeline development and documentation |
| SQL | Schema design and analytical queries |
| draw.io | ER diagram and architecture diagram |
| Power BI | Dashboard and visualizations |
| GitHub | Version control |

---

## Notes

- The pipeline uses row-by-row insertion which may take several minutes on large tables. This is intentional for clear ACID transaction control per row.
- The admissions table required a VARCHAR size fix during loading. This is documented in Step 19 of the notebook.
- All processed CSV files are saved to `data/processed/` after transformation in case re-loading is needed without re-running the cleaning steps.
