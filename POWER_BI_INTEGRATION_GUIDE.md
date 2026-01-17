# Power BI Integration Guide - Vaccination Data Analysis

## Quick Start Options

You have **two options** for visualizing the vaccination data:

### Option 1: Interactive Web Dashboard (Recommended - No Setup Required)

The project includes a Plotly Dash dashboard that runs in your browser.

```bash
cd "d:\Vaccination Data Analysis and Visualization"
python dashboard.py
```

Then open **http://127.0.0.1:8050** in your browser.

**Features:**

- 5 KPI cards (Countries, Antigens, Years, Coverage, Cases)
- Interactive filters (Year Range, Countries, Antigens)
- 3 analysis tabs: Overview, Disease Analysis, Comparison
- 8 interactive charts with hover details
- Dark theme with modern design

---

### Option 2: Power BI Desktop Integration

#### Step 1: Install SQLite ODBC Driver (Required for Power BI)

1. **Download** the driver from: [http://www.ch-werner.de/sqliteodbc/](http://www.ch-werner.de/sqliteodbc/)
2. **Install** `sqliteodbc_w64.exe` (for 64-bit Windows)
3. Restart your computer after installation

#### Step 2: Connect Power BI to SQLite Database

1. Open **Power BI Desktop**
2. Click **Get Data** > **More...**
3. Search for **ODBC** and select it
4. Click **Connect**
5. In the connection dialog:
   - Select **Advanced options**
   - Enter this connection string:
   ```
   driver={SQLite3 ODBC Driver};database=D:\Vaccination Data Analysis and Visualization\database\vaccination.db;
   ```
6. Click **OK**
7. Select all tables when prompted:
   - `coverage`
   - `incidence`
   - `reported_cases`
   - `vaccine_introduction`
   - `vaccine_schedule`
8. Click **Load**

#### Alternative: Direct CSV Import (Easier Method)

1. Open **Power BI Desktop**
2. Click **Get Data** > **Text/CSV**
3. Navigate to: `D:\Vaccination Data Analysis and Visualization\cleaned_data\`
4. Import these files:
   - `coverage_cleaned.csv`
   - `incidence_cleaned.csv`
   - `reported_cases_cleaned.csv`
   - `merged_analytical_data.csv` (recommended for quick analysis)

---

## Power BI Dashboard Design Guide

### Recommended Visualizations

#### Page 1: Executive Summary

| Visual     | Data Fields              | Purpose          |
| ---------- | ------------------------ | ---------------- |
| Card       | Count of country_code    | Total countries  |
| Card       | Average of coverage      | Overall coverage |
| Line Chart | Year vs Average Coverage | Coverage trend   |
| Map        | country_name, coverage   | Geographic view  |

#### Page 2: Coverage Analysis

| Visual      | Data Fields                    | Purpose            |
| ----------- | ------------------------------ | ------------------ |
| Stacked Bar | antigen vs coverage by year    | Vaccine comparison |
| Treemap     | country_name, coverage         | Country comparison |
| Gauge       | Average coverage vs 90% target | Goal tracking      |
| Scatter     | coverage vs incidence_rate     | Correlation        |

#### Page 3: Disease Analysis

| Visual         | Data Fields                  | Purpose         |
| -------------- | ---------------------------- | --------------- |
| Area Chart     | Year vs Sum of cases         | Case trends     |
| Horizontal Bar | disease vs cases             | Disease ranking |
| Table          | country_name, disease, cases | Detailed view   |

### Setting Up Relationships

In Power BI Model View, create these relationships:

```
coverage.country_code → incidence.country_code
coverage.year → incidence.year
coverage.country_code → reported_cases.country_code
coverage.year → reported_cases.year
```

### DAX Measures to Create

```dax
// Average Coverage
Avg Coverage = AVERAGE(coverage[coverage])

// Coverage vs Target
Coverage Gap = 90 - [Avg Coverage]

// Year-over-Year Change
YoY Change =
VAR CurrentYear = [Avg Coverage]
VAR PreviousYear = CALCULATE([Avg Coverage], DATEADD(coverage[year], -1, YEAR))
RETURN CurrentYear - PreviousYear

// Countries Above 90%
Countries Above Target =
CALCULATE(
    DISTINCTCOUNT(coverage[country_code]),
    coverage[coverage] >= 90
)
```

---

## Data Summary

| Dataset           | Records | Key Fields                                  |
| ----------------- | ------- | ------------------------------------------- |
| coverage          | 390,820 | country_code, year, antigen, coverage       |
| incidence         | 84,945  | country_code, year, disease, incidence_rate |
| reported_cases    | 84,869  | country_code, year, disease, cases          |
| merged_analytical | 10,375  | Combined metrics per country-year           |

---

## Files Location

```
D:\Vaccination Data Analysis and Visualization\
├── database\
│   └── vaccination.db          # SQLite database for Power BI
├── cleaned_data\
│   ├── coverage_cleaned.csv    # Main coverage data
│   ├── incidence_cleaned.csv   # Disease incidence rates
│   ├── reported_cases_cleaned.csv
│   └── merged_analytical_data.csv  # Best for quick analysis
├── eda_outputs\
│   ├── *.png                   # Pre-generated visualizations
│   └── insights.txt            # Key findings
└── dashboard.py                # Interactive web dashboard
```

---

## Troubleshooting

### ODBC Connection Issues

- Make sure you have the 64-bit version of the driver
- Check that the database path has no extra spaces
- Try using the CSV import method instead

### Data Not Loading

- Run `python scripts/setup_database.py` to refresh the database
- Check that cleaned CSV files exist in `cleaned_data/` folder

### Charts Not Showing

- Ensure year is set as Date type in Power BI
- Check that coverage is set as Decimal Number type

---

## Contact

For issues with the data pipeline, check the scripts in the `scripts/` folder or run the EDA analysis again.
