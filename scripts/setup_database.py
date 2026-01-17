import sqlite3
import pandas as pd
import os

DB_PATH = r"d:\Vaccination Data Analysis and Visualization\database\vaccination.db"
CLEANED_DIR = r"d:\Vaccination Data Analysis and Visualization\cleaned_data"

def create_connection():
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        print(f"Connected to {DB_PATH}")
    except Exception as e:
        print(e)
    return conn

def create_tables(conn):
    cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Table 1: Coverage
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS coverage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        group_name TEXT,
        country_code TEXT,
        country_name TEXT,
        year INTEGER,
        antigen TEXT,
        antigen_description TEXT,
        coverage_category TEXT,
        coverage_category_description TEXT,
        target_number REAL,
        doses REAL,
        coverage REAL
    );
    """)

    # Table 2: Incidence
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidence (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        country_code TEXT,
        country_name TEXT,
        year INTEGER,
        disease TEXT,
        disease_description TEXT,
        denominator REAL,
        incidence_rate REAL
    );
    """)

    # Table 3: Reported Cases
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reported_cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        country_code TEXT,
        country_name TEXT,
        year INTEGER,
        disease TEXT,
        disease_description TEXT,
        cases INTEGER
    );
    """)
    
    # Table 4: Vaccine Introduction
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vaccine_introduction (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        iso_3_code TEXT,
        country_name TEXT,
        who_region TEXT,
        year INTEGER,
        description TEXT,
        intro TEXT
    );
    """)
    
    # Table 5: Vaccine Schedule
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vaccine_schedule (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        iso_3_code TEXT,
        country_name TEXT,
        who_region TEXT,
        year INTEGER,
        vaccine_code TEXT,
        vaccine_description TEXT,
        schedule_rounds TEXT,
        target_pop TEXT,
        target_pop_description TEXT,
        geoarea TEXT,
        age_administered TEXT,
        source_comment TEXT
    );
    """)
    
    conn.commit()
    print("Tables created.")

def load_data(conn):
    # Mapping CSV columns to DB columns if necessary, but pandas to_sql is smart.
    # We just need to ensure column names match or we select/rename them.
    
    # Load Coverage
    try:
        df = pd.read_csv(os.path.join(CLEANED_DIR, "coverage_cleaned.csv"))
        # Rename columns to match DB schema if slightly different, but clean_data script standardised them.
        # Let's inspect columns from clean script (lowercase, underscores).
        # DB columns: group_name, country_code, ...
        # Cleaned columns likely: group, code, name, year, ...
        
        # Renaming for Coverage
        df.rename(columns={
            'group': 'group_name',
            'code': 'country_code',
            'name': 'country_name'
            # others usually match: year, antigen...
        }, inplace=True)
        df.to_sql('coverage', conn, if_exists='replace', index=False)
        print("Loaded coverage data.")
    except Exception as e:
        print(f"Error loading coverage: {e}")

    # Load Incidence
    try:
        df = pd.read_csv(os.path.join(CLEANED_DIR, "incidence_cleaned.csv"))
        df.rename(columns={
            'code': 'country_code',
            'name': 'country_name'
        }, inplace=True)
        df.to_sql('incidence', conn, if_exists='replace', index=False)
        print("Loaded incidence data.")
    except Exception as e:
        print(f"Error loading incidence: {e}")

    # Load Reported Cases
    try:
        df = pd.read_csv(os.path.join(CLEANED_DIR, "reported_cases_cleaned.csv"))
        df.rename(columns={
            'code': 'country_code',
            'name': 'country_name'
        }, inplace=True)
        df.to_sql('reported_cases', conn, if_exists='replace', index=False)
        print("Loaded reported_cases data.")
    except Exception as e:
        print(f"Error loading reported_cases: {e}")
        
    # Load Vaccine Introduction
    try:
        df = pd.read_csv(os.path.join(CLEANED_DIR, "vaccine_introduction_cleaned.csv"))
        # Cleaned script ensures 'iso_3_code' is present
        df.to_sql('vaccine_introduction', conn, if_exists='replace', index=False)
        print("Loaded vaccine_introduction data.")
    except Exception as e:
        print(f"Error loading vaccine_introduction: {e}")

    # Load Vaccine Schedule
    try:
        df = pd.read_csv(os.path.join(CLEANED_DIR, "vaccine_schedule_cleaned.csv"))
        df.to_sql('vaccine_schedule', conn, if_exists='replace', index=False)
        print("Loaded vaccine_schedule data.")
    except Exception as e:
        print(f"Error loading vaccine_schedule: {e}")

if __name__ == "__main__":
    conn = create_connection()
    if conn:
        create_tables(conn)
        load_data(conn)
        conn.close()
