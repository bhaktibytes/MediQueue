# MediQueue – Hospital Appointment & Queue Analytics Dashboard

MediQueue is a Streamlit dashboard for reviewing hospital appointment activity. It brings appointment totals, status, department workload, and waiting-time information into one place.

## The problem

Hospital administrators and reception teams need a quick way to see appointment activity across departments and dates. MediQueue summarizes this information so teams can review workload and service patterns without manually combining reports.

MediQueue is an operations reporting dashboard. It does not book appointments, provide clinical advice, or support medical decisions.

## Main features

- Four summary cards: total appointments, completed appointments, cancelled appointments, and average waiting time.
- Charts for daily appointments, appointments by department, appointment status, and average waiting time by department.
- Date-range and department filters that update the cards and charts.
- English and Hindi language options. English is selected by default.
- A simple interface that works across desktop and smaller screens.

## Technology

- Python 3.13.5 (tested)
- Streamlit 1.67.0
- pandas 3.1.1
- Plotly 7.2.0
- SQLite

## Project structure

```text
MediQueue/
├── .gitignore
├── .streamlit/
│   └── config.toml
├── README.md
├── requirements.txt
├── app.py
├── data/
│   ├── mediqueue.db
│   └── raw/
│       ├── cardiology.csv
│       ├── general_medicine.csv
│       ├── neurology.csv
│       ├── orthopedics.csv
│       └── pediatrics.csv
└── src/
    ├── __init__.py
    ├── analytics.py
    ├── charts.py
    ├── db.py
    ├── etl.py
    ├── styles.py
    └── translations.py
```

## Install

Use Python 3.13.5, the version tested for this project. Run these commands from the project folder.

### Windows PowerShell

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### macOS or Linux

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

Then install the project packages:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Prepare the database

The raw CSV files are in `data/raw/`. Build or refresh the SQLite database from them by running this command from the project folder:

```bash
python src/etl.py
```

The pipeline writes the cleaned records to `data/mediqueue.db`. The included database is a sample generated from the included CSV files.

## Launch the dashboard

From the project folder, with the virtual environment active, run:

```bash
streamlit run app.py
```

Streamlit prints a local address to open in your browser. The dashboard reads `data/mediqueue.db`; run the ETL command first if the database is missing or you want to rebuild it.

## Dataset and data quality

The five department CSV files contain **520 fictional raw appointment records**. Valid appointment dates in the processed data range from October 1 through November 30, 2026. The raw files also contain invalid values that the ETL pipeline handles. It:

- assigns departments from the CSV file names;
- standardizes supported appointment statuses;
- removes duplicate appointment IDs;
- rejects records with missing appointment IDs, invalid dates, or unsupported statuses;
- clears invalid timestamps instead of using them to calculate wait time; and
- calculates waiting time only for completed appointments with valid check-in and consultation times.

For the included dataset, the pipeline removes 10 duplicate IDs and rejects 7 invalid records, leaving 503 records in the database. It calculates waiting times for 334 records. Some records have missing or invalid time values; these are not used to calculate waiting time. Five retained records do not have a doctor name; the ETL report includes these as records with missing values.

## Fictional data and intended use

**All data included with MediQueue is fictional and synthetic. It does not represent real patients, doctors, or hospital visits.** The dashboard is intended only for hospital operations reporting and demonstration. Do not use it to make diagnoses, treatment choices, or other medical decisions.