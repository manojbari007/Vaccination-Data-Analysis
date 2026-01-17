# Project Title: Vaccination Data Analysis and Visualization

## Domain
Public Health and Epidemiology

## Problem Statement
Analyze global vaccination data to understand trends in vaccination coverage, disease incidence, and effectiveness. Data will be cleaned, and stored in a SQL database. Power BI will be used to connect to the SQL database and create interactive dashboards that provide insights on vaccination strategies and their impact on disease control.

## Skills Used
Python script, Data cleaning, EDA, SQL, Power BI

## Business Use Cases
- **Public Health Strategy**: Assess effectiveness, prioritize low-coverage areas.
- **Disease Prevention**: Identify outbreaks, support policy.
- **Resource Allocation**: Distribute vaccines effectively.
- **Global Health Policy**: Evidence-based recommendations.

## Approach Steps

### 1. Data Cleaning (Python)
- **Handle Missing Data**: Impute or remove.
- **Normalize Units**: Ensure consistency.
- **Date Consistency**: Uniform formatting.
- **Output**: Cleaned CSV files ready for SQL import.

### 2. SQL Database Setup
- **Create Tables**: Define schema for Coverage, Incidence, Cases, Introduction, and Schedule.
- **Normalize Data**: Ensure efficient structure (primary/foreign keys).
- **Import Data**: Load cleaned data into the database.

### 3. Exploratory Data Analysis (EDA - Python)
- **Correlation Analysis**: Vaccination vs. Disease Incidence.
- **Trend Analysis**: Coverage over years.
- **Statistical Summaries**: Regional disparities.

### 4. Power BI Integration (Instructions)
- **Connect**: Link Power BI to the SQL Database (or cleaned CSVs if DB is local).
- **Visualize**: Heatmaps, Trend Lines, Scatter Plots.
- **Dashboard**: Create interactive reports.

## Project Structure
- `dataset/`: Raw Excel files.
- `cleaned_data/`: (Generated) Cleaned CSV files.
- `database/`: (Generated) SQLite database file.
- `scripts/`:
    - `data_cleaning.py`: Cleans raw data.
    - `setup_database.py`: Creates SQL DB and tables.
    - `eda_analysis.py`: Performs statistical analysis and answers key questions.

## Running the Project
1. Install dependencies: `pip install -r requirements.txt`
2. Run data cleaning: `python scripts/data_cleaning.py`
3. Setup Database: `python scripts/setup_database.py`
4. Run Analysis: `python scripts/eda_analysis.py`
