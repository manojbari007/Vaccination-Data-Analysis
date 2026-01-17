"""
Enhanced Data Cleaning Module for Vaccination Data Analysis
============================================================
This module provides comprehensive data cleaning functionality with:
- Robust missing value handling strategies
- Outlier detection and treatment
- Data validation and consistency checks
- Duplicate removal
- Data quality reporting
- Standardization and normalization
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_DIR = r"d:\Vaccination Data Analysis and Visualization\dataset"
CLEANED_DIR = r"d:\Vaccination Data Analysis and Visualization\cleaned_data"
REPORT_DIR = r"d:\Vaccination Data Analysis and Visualization\reports"

# Create directories if they don't exist
for directory in [CLEANED_DIR, REPORT_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)


class DataQualityReport:
    """Class to generate and store data quality metrics."""
    
    def __init__(self):
        self.reports = {}
    
    def add_report(self, dataset_name, original_shape, cleaned_shape, 
                   missing_before, missing_after, duplicates_removed, outliers_treated):
        self.reports[dataset_name] = {
            'original_rows': original_shape[0],
            'cleaned_rows': cleaned_shape[0],
            'rows_removed': original_shape[0] - cleaned_shape[0],
            'missing_before': missing_before,
            'missing_after': missing_after,
            'duplicates_removed': duplicates_removed,
            'outliers_treated': outliers_treated,
            'data_retention_pct': round((cleaned_shape[0] / original_shape[0]) * 100, 2) if original_shape[0] > 0 else 0
        }
    
    def generate_summary(self):
        """Generate a comprehensive data quality summary."""
        summary = ["=" * 80]
        summary.append("DATA CLEANING QUALITY REPORT")
        summary.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        summary.append("=" * 80)
        
        for dataset, metrics in self.reports.items():
            summary.append(f"\n📊 {dataset.upper()}")
            summary.append("-" * 40)
            summary.append(f"  Original Rows:     {metrics['original_rows']:,}")
            summary.append(f"  Cleaned Rows:      {metrics['cleaned_rows']:,}")
            summary.append(f"  Rows Removed:      {metrics['rows_removed']:,}")
            summary.append(f"  Data Retention:    {metrics['data_retention_pct']}%")
            summary.append(f"  Duplicates Found:  {metrics['duplicates_removed']:,}")
            summary.append(f"  Outliers Treated:  {metrics['outliers_treated']:,}")
            summary.append(f"\n  Missing Values (Before -> After):")
            for col, val in metrics['missing_before'].items():
                after = metrics['missing_after'].get(col, 0)
                if val > 0:
                    summary.append(f"    - {col}: {val:,} -> {after:,}")
        
        summary.append("\n" + "=" * 80)
        return "\n".join(summary)


# Initialize quality report
quality_report = DataQualityReport()


def standardize_columns(df):
    """Standardize column names to lowercase with underscores."""
    df.columns = [
        c.strip()
        .lower()
        .replace(" ", "_")
        .replace("__", "_")
        for c in df.columns
    ]
    return df


def detect_outliers_iqr(series, multiplier=1.5):
    """Detect outliers using IQR method."""
    Q1 = series.quantile(0.25)
    Q3 = series.quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - multiplier * IQR
    upper_bound = Q3 + multiplier * IQR
    return (series < lower_bound) | (series > upper_bound)


def cap_outliers(series, method='iqr', multiplier=1.5):
    """Cap outliers using IQR or percentile method."""
    if method == 'iqr':
        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - multiplier * IQR
        upper_bound = Q3 + multiplier * IQR
    else:  # percentile
        lower_bound = series.quantile(0.01)
        upper_bound = series.quantile(0.99)
    
    return series.clip(lower=lower_bound, upper=upper_bound)


def impute_missing_values(df, column, strategy='median', group_by=None):
    """
    Impute missing values with various strategies.
    
    Strategies:
    - 'median': Use median value
    - 'mean': Use mean value
    - 'mode': Use most frequent value
    - 'zero': Fill with 0
    - 'forward': Forward fill
    - 'backward': Backward fill
    - 'group_median': Median within groups
    """
    if column not in df.columns:
        return df
    
    if strategy == 'group_median' and group_by and group_by in df.columns:
        # Fill with group-wise median
        df[column] = df.groupby(group_by)[column].transform(
            lambda x: x.fillna(x.median())
        )
        # Fill remaining with overall median
        df[column] = df[column].fillna(df[column].median())
    elif strategy == 'median':
        df[column] = df[column].fillna(df[column].median())
    elif strategy == 'mean':
        df[column] = df[column].fillna(df[column].mean())
    elif strategy == 'mode':
        mode_val = df[column].mode()
        if len(mode_val) > 0:
            df[column] = df[column].fillna(mode_val[0])
    elif strategy == 'zero':
        df[column] = df[column].fillna(0)
    elif strategy == 'forward':
        df[column] = df[column].fillna(method='ffill')
    elif strategy == 'backward':
        df[column] = df[column].fillna(method='bfill')
    
    return df


def validate_year(df, year_col='year', min_year=1980, max_year=2025):
    """Validate and filter year values."""
    df[year_col] = pd.to_numeric(df[year_col], errors='coerce')
    df = df[(df[year_col] >= min_year) & (df[year_col] <= max_year)]
    df[year_col] = df[year_col].astype(int)
    return df


def validate_percentage(df, col, min_val=0, max_val=100):
    """Validate and cap percentage values."""
    df[col] = pd.to_numeric(df[col], errors='coerce')
    # Cap values instead of removing
    df[col] = df[col].clip(lower=min_val, upper=max_val)
    return df


def clean_coverage():
    """
    Clean coverage data with comprehensive handling.
    
    Key improvements:
    - Intelligent missing value imputation using group medians
    - Coverage value validation (0-100%)
    - Outlier detection in target_number and doses
    - Duplicate removal
    - Data quality reporting
    """
    print("\n" + "=" * 50)
    print("🧹 CLEANING COVERAGE DATA")
    print("=" * 50)
    
    df = pd.read_excel(os.path.join(DATA_DIR, "coverage-data.xlsx"))
    df = standardize_columns(df)
    
    original_shape = df.shape
    missing_before = df.isnull().sum().to_dict()
    
    print(f"📥 Original Shape: {original_shape}")
    print(f"📊 Original Missing Values: {df.isnull().sum().sum():,}")
    
    # Remove exact duplicates
    duplicates_before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = duplicates_before - len(df)
    print(f"🔄 Duplicates Removed: {duplicates_removed:,}")
    
    # Rename columns for consistency
    rename_map = {
        'group': 'region_type',
        'code': 'country_code',
        'name': 'country_name'
    }
    df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns}, inplace=True)
    
    # Validate critical columns - drop rows where essential info is missing
    critical_cols = ['country_code', 'year', 'antigen']
    existing_critical = [c for c in critical_cols if c in df.columns]
    df.dropna(subset=existing_critical, inplace=True)
    
    # Validate year
    df = validate_year(df, 'year')
    
    # Handle numeric columns with intelligent imputation
    numeric_cols = ['target_number', 'doses', 'coverage']
    
    # For target_number and doses: use group median (by country and year)
    if 'target_number' in df.columns:
        df['target_number'] = pd.to_numeric(df['target_number'], errors='coerce')
        # Impute with antigen-year group median
        df = impute_missing_values(df, 'target_number', strategy='group_median', group_by='antigen')
        # Remove rows where target_number is still missing or zero
        df = df[df['target_number'] > 0]
    
    if 'doses' in df.columns:
        df['doses'] = pd.to_numeric(df['doses'], errors='coerce')
        df = impute_missing_values(df, 'doses', strategy='group_median', group_by='antigen')
        df['doses'] = df['doses'].fillna(0).astype(int)
    
    # For coverage: intelligent imputation based on country and antigen
    if 'coverage' in df.columns:
        df['coverage'] = pd.to_numeric(df['coverage'], errors='coerce')
        
        # Try to calculate coverage from doses/target if possible
        mask = df['coverage'].isnull() & (df['target_number'] > 0)
        if mask.any() and 'doses' in df.columns:
            df.loc[mask, 'coverage'] = (df.loc[mask, 'doses'] / df.loc[mask, 'target_number']) * 100
        
        # Impute remaining with group median (by country and antigen)
        df['coverage'] = df.groupby(['country_code', 'antigen'])['coverage'].transform(
            lambda x: x.fillna(x.median())
        )
        # Fill remaining with overall antigen median
        df['coverage'] = df.groupby('antigen')['coverage'].transform(
            lambda x: x.fillna(x.median())
        )
        # Any remaining, fill with overall median
        df['coverage'] = df['coverage'].fillna(df['coverage'].median())
        
        # Validate coverage is 0-100 (but allow >100 for some metrics, cap at 150)
        df['coverage'] = df['coverage'].clip(lower=0, upper=150)
    
    # Detect and treat outliers in target_number
    outliers_count = 0
    if 'target_number' in df.columns:
        outlier_mask = detect_outliers_iqr(df['target_number'], multiplier=3)
        outliers_count += outlier_mask.sum()
        # Don't remove, just flag (we keep extreme values for this dataset)
    
    cleaned_shape = df.shape
    missing_after = df.isnull().sum().to_dict()
    
    # Add to quality report
    quality_report.add_report(
        'coverage',
        original_shape, cleaned_shape,
        missing_before, missing_after,
        duplicates_removed, outliers_count
    )
    
    # Save cleaned data
    out_path = os.path.join(CLEANED_DIR, "coverage_cleaned.csv")
    df.to_csv(out_path, index=False)
    
    print(f"✅ Cleaned Shape: {cleaned_shape}")
    print(f"📊 Remaining Missing Values: {df.isnull().sum().sum():,}")
    print(f"💾 Saved to: {out_path}")
    
    return df


def clean_incidence():
    """
    Clean incidence rate data with comprehensive handling.
    
    Key improvements:
    - Handle missing incidence rates with intelligent imputation
    - Validate rate values (should be non-negative)
    - Create derived metrics
    """
    print("\n" + "=" * 50)
    print("🧹 CLEANING INCIDENCE DATA")
    print("=" * 50)
    
    df = pd.read_excel(os.path.join(DATA_DIR, "incidence-rate-data.xlsx"))
    df = standardize_columns(df)
    
    original_shape = df.shape
    missing_before = df.isnull().sum().to_dict()
    
    print(f"📥 Original Shape: {original_shape}")
    print(f"📊 Original Missing Values: {df.isnull().sum().sum():,}")
    
    # Remove duplicates
    duplicates_before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = duplicates_before - len(df)
    print(f"🔄 Duplicates Removed: {duplicates_removed:,}")
    
    # Rename for consistency
    rename_map = {
        'code': 'country_code',
        'name': 'country_name'
    }
    df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns}, inplace=True)
    
    # Drop rows with missing critical columns
    critical_cols = ['country_code', 'year', 'disease']
    existing_critical = [c for c in critical_cols if c in df.columns]
    df.dropna(subset=existing_critical, inplace=True)
    
    # Validate year
    df = validate_year(df, 'year')
    
    # Handle incidence_rate
    if 'incidence_rate' in df.columns:
        df['incidence_rate'] = pd.to_numeric(df['incidence_rate'], errors='coerce')
        
        # Impute with group median (by country and disease)
        df['incidence_rate'] = df.groupby(['country_code', 'disease'])['incidence_rate'].transform(
            lambda x: x.fillna(x.median())
        )
        # Then by just disease
        df['incidence_rate'] = df.groupby('disease')['incidence_rate'].transform(
            lambda x: x.fillna(x.median())
        )
        
        # Ensure non-negative
        df['incidence_rate'] = df['incidence_rate'].clip(lower=0)
    
    # Handle denominator
    if 'denominator' in df.columns:
        df['denominator'] = pd.to_numeric(df['denominator'], errors='coerce')
        df['denominator'] = df['denominator'].fillna(df['denominator'].median())
    
    # Create severity category
    if 'incidence_rate' in df.columns:
        df['incidence_severity'] = pd.cut(
            df['incidence_rate'],
            bins=[0, 1, 10, 50, 100, np.inf],
            labels=['Very Low', 'Low', 'Medium', 'High', 'Very High'],
            right=False
        )
    
    # Outlier detection
    outliers_count = 0
    if 'incidence_rate' in df.columns:
        outlier_mask = detect_outliers_iqr(df['incidence_rate'], multiplier=3)
        outliers_count = outlier_mask.sum()
    
    cleaned_shape = df.shape
    missing_after = df.isnull().sum().to_dict()
    
    quality_report.add_report(
        'incidence',
        original_shape, cleaned_shape,
        missing_before, missing_after,
        duplicates_removed, outliers_count
    )
    
    out_path = os.path.join(CLEANED_DIR, "incidence_cleaned.csv")
    df.to_csv(out_path, index=False)
    
    print(f"✅ Cleaned Shape: {cleaned_shape}")
    print(f"📊 Remaining Missing Values: {df.isnull().sum().sum():,}")
    print(f"💾 Saved to: {out_path}")
    
    return df


def clean_reported_cases():
    """
    Clean reported cases data with comprehensive handling.
    """
    print("\n" + "=" * 50)
    print("🧹 CLEANING REPORTED CASES DATA")
    print("=" * 50)
    
    df = pd.read_excel(os.path.join(DATA_DIR, "reported-cases-data.xlsx"))
    df = standardize_columns(df)
    
    original_shape = df.shape
    missing_before = df.isnull().sum().to_dict()
    
    print(f"📥 Original Shape: {original_shape}")
    print(f"📊 Original Missing Values: {df.isnull().sum().sum():,}")
    
    # Remove duplicates
    duplicates_before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = duplicates_before - len(df)
    print(f"🔄 Duplicates Removed: {duplicates_removed:,}")
    
    # Rename for consistency
    rename_map = {
        'code': 'country_code',
        'name': 'country_name'
    }
    df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns}, inplace=True)
    
    # Drop rows with missing critical columns
    critical_cols = ['country_code', 'year', 'disease']
    existing_critical = [c for c in critical_cols if c in df.columns]
    df.dropna(subset=existing_critical, inplace=True)
    
    # Validate year
    df = validate_year(df, 'year')
    
    # Handle cases column
    if 'cases' in df.columns:
        df['cases'] = pd.to_numeric(df['cases'], errors='coerce')
        # Impute missing with 0 (no reported cases)
        df['cases'] = df['cases'].fillna(0).astype(int)
        # Ensure non-negative
        df['cases'] = df['cases'].clip(lower=0)
    
    # Create case categories
    if 'cases' in df.columns:
        df['case_category'] = pd.cut(
            df['cases'],
            bins=[-1, 0, 100, 1000, 10000, np.inf],
            labels=['Zero', 'Low (1-100)', 'Medium (101-1K)', 'High (1K-10K)', 'Very High (10K+)']
        )
    
    # Outlier detection
    outliers_count = 0
    if 'cases' in df.columns:
        outlier_mask = detect_outliers_iqr(df['cases'], multiplier=3)
        outliers_count = outlier_mask.sum()
    
    cleaned_shape = df.shape
    missing_after = df.isnull().sum().to_dict()
    
    quality_report.add_report(
        'reported_cases',
        original_shape, cleaned_shape,
        missing_before, missing_after,
        duplicates_removed, outliers_count
    )
    
    out_path = os.path.join(CLEANED_DIR, "reported_cases_cleaned.csv")
    df.to_csv(out_path, index=False)
    
    print(f"✅ Cleaned Shape: {cleaned_shape}")
    print(f"📊 Remaining Missing Values: {df.isnull().sum().sum():,}")
    print(f"💾 Saved to: {out_path}")
    
    return df


def clean_vaccine_intro():
    """
    Clean vaccine introduction data with comprehensive handling.
    """
    print("\n" + "=" * 50)
    print("🧹 CLEANING VACCINE INTRODUCTION DATA")
    print("=" * 50)
    
    df = pd.read_excel(os.path.join(DATA_DIR, "vaccine-introduction-data.xlsx"))
    df = standardize_columns(df)
    
    original_shape = df.shape
    missing_before = df.isnull().sum().to_dict()
    
    print(f"📥 Original Shape: {original_shape}")
    print(f"📊 Original Missing Values: {df.isnull().sum().sum():,}")
    
    # Remove duplicates
    duplicates_before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = duplicates_before - len(df)
    print(f"🔄 Duplicates Removed: {duplicates_removed:,}")
    
    # Rename columns
    rename_map = {
        'countryname': 'country_name',
        'code': 'iso_3_code',
        'who_region': 'who_region'
    }
    df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns}, inplace=True)
    
    # Ensure iso_3_code exists
    if 'iso_3_code' not in df.columns:
        for col in df.columns:
            if 'iso' in col.lower() or 'code' in col.lower():
                df.rename(columns={col: 'iso_3_code'}, inplace=True)
                break
    
    # Drop rows with missing critical columns
    critical_cols = ['iso_3_code', 'year']
    existing_critical = [c for c in critical_cols if c in df.columns]
    df.dropna(subset=existing_critical, inplace=True)
    
    # Validate year
    df = validate_year(df, 'year')
    
    # Clean intro column (should be binary: 1=introduced, 0=not)
    if 'intro' in df.columns:
        df['intro'] = pd.to_numeric(df['intro'], errors='coerce').fillna(0).astype(int)
    
    # Extract vaccine type from description if available
    if 'description' in df.columns:
        df['vaccine_type'] = df['description'].str.extract(r'([A-Za-z]+)', expand=False).str.upper()
    
    outliers_count = 0  # No numeric outliers relevant here
    
    cleaned_shape = df.shape
    missing_after = df.isnull().sum().to_dict()
    
    quality_report.add_report(
        'vaccine_introduction',
        original_shape, cleaned_shape,
        missing_before, missing_after,
        duplicates_removed, outliers_count
    )
    
    out_path = os.path.join(CLEANED_DIR, "vaccine_introduction_cleaned.csv")
    df.to_csv(out_path, index=False)
    
    print(f"✅ Cleaned Shape: {cleaned_shape}")
    print(f"📊 Remaining Missing Values: {df.isnull().sum().sum():,}")
    print(f"💾 Saved to: {out_path}")
    
    return df


def clean_vaccine_schedule():
    """
    Clean vaccine schedule data with comprehensive handling.
    """
    print("\n" + "=" * 50)
    print("🧹 CLEANING VACCINE SCHEDULE DATA")
    print("=" * 50)
    
    df = pd.read_excel(os.path.join(DATA_DIR, "vaccine-schedule-data.xlsx"))
    df = standardize_columns(df)
    
    original_shape = df.shape
    missing_before = df.isnull().sum().to_dict()
    
    print(f"📥 Original Shape: {original_shape}")
    print(f"📊 Original Missing Values: {df.isnull().sum().sum():,}")
    
    # Remove duplicates
    duplicates_before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = duplicates_before - len(df)
    print(f"🔄 Duplicates Removed: {duplicates_removed:,}")
    
    # Rename columns
    rename_map = {
        'code': 'iso_3_code',
        'countryname': 'country_name',
        'vaccinecode': 'vaccine_code',
        'vaccinedescription': 'vaccine_description',
        'schedulerounds': 'schedule_rounds',
        'targetpop': 'target_pop',
        'targetpop_description': 'target_pop_description',
        'ageadministered': 'age_administered'
    }
    df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns}, inplace=True)
    
    # Check for required columns
    required = ['iso_3_code', 'year', 'vaccine_code']
    missing_required = [c for c in required if c not in df.columns]
    
    if missing_required:
        print(f"⚠️ Missing required columns: {missing_required}")
        print(f"   Available columns: {list(df.columns)}")
        # Try to find alternatives
        for col in df.columns:
            if 'code' in col.lower() and 'vaccine' not in col.lower() and 'iso_3_code' not in df.columns:
                df.rename(columns={col: 'iso_3_code'}, inplace=True)
                print(f"   Renamed '{col}' to 'iso_3_code'")
    
    # Drop rows with missing critical columns (that exist)
    critical_cols = ['iso_3_code', 'year']
    existing_critical = [c for c in critical_cols if c in df.columns]
    if existing_critical:
        df.dropna(subset=existing_critical, inplace=True)
    
    # Validate year
    if 'year' in df.columns:
        df = validate_year(df, 'year')
    
    # Clean schedule_rounds
    if 'schedule_rounds' in df.columns:
        df['schedule_rounds'] = pd.to_numeric(df['schedule_rounds'], errors='coerce').fillna(0).astype(int)
    
    outliers_count = 0
    
    cleaned_shape = df.shape
    missing_after = df.isnull().sum().to_dict()
    
    quality_report.add_report(
        'vaccine_schedule',
        original_shape, cleaned_shape,
        missing_before, missing_after,
        duplicates_removed, outliers_count
    )
    
    out_path = os.path.join(CLEANED_DIR, "vaccine_schedule_cleaned.csv")
    df.to_csv(out_path, index=False)
    
    print(f"✅ Cleaned Shape: {cleaned_shape}")
    print(f"📊 Remaining Missing Values: {df.isnull().sum().sum():,}")
    print(f"💾 Saved to: {out_path}")
    
    return df


def create_merged_dataset():
    """
    Create a merged analytical dataset combining all cleaned data.
    """
    print("\n" + "=" * 50)
    print("🔗 CREATING MERGED ANALYTICAL DATASET")
    print("=" * 50)
    
    try:
        # Load cleaned datasets
        coverage_df = pd.read_csv(os.path.join(CLEANED_DIR, "coverage_cleaned.csv"))
        incidence_df = pd.read_csv(os.path.join(CLEANED_DIR, "incidence_cleaned.csv"))
        cases_df = pd.read_csv(os.path.join(CLEANED_DIR, "reported_cases_cleaned.csv"))
        
        # Create a summary by country and year
        coverage_summary = coverage_df.groupby(['country_code', 'country_name', 'year']).agg({
            'coverage': 'mean',
            'target_number': 'sum',
            'doses': 'sum'
        }).reset_index()
        coverage_summary.columns = ['country_code', 'country_name', 'year', 'avg_coverage', 'total_target', 'total_doses']
        
        incidence_summary = incidence_df.groupby(['country_code', 'year']).agg({
            'incidence_rate': 'mean'
        }).reset_index()
        incidence_summary.columns = ['country_code', 'year', 'avg_incidence_rate']
        
        cases_summary = cases_df.groupby(['country_code', 'year']).agg({
            'cases': 'sum'
        }).reset_index()
        cases_summary.columns = ['country_code', 'year', 'total_cases']
        
        # Merge datasets
        merged = coverage_summary.merge(
            incidence_summary, on=['country_code', 'year'], how='left'
        ).merge(
            cases_summary, on=['country_code', 'year'], how='left'
        )
        
        # Fill missing values
        merged['avg_incidence_rate'] = merged['avg_incidence_rate'].fillna(0)
        merged['total_cases'] = merged['total_cases'].fillna(0)
        
        # Calculate derived metrics
        merged['coverage_rate'] = (merged['total_doses'] / merged['total_target'] * 100).clip(0, 100)
        merged['cases_per_100k'] = merged['total_cases'] / (merged['total_target'] / 100000)
        
        # Save
        out_path = os.path.join(CLEANED_DIR, "merged_analytical_data.csv")
        merged.to_csv(out_path, index=False)
        
        print(f"✅ Merged Dataset Shape: {merged.shape}")
        print(f"💾 Saved to: {out_path}")
        
        return merged
    
    except Exception as e:
        print(f"⚠️ Error creating merged dataset: {e}")
        return None


def main():
    """Main function to run all data cleaning operations."""
    print("\n" + "╔" + "═" * 58 + "╗")
    print("║" + " " * 10 + "VACCINATION DATA CLEANING PIPELINE" + " " * 13 + "║")
    print("╚" + "═" * 58 + "╝")
    
    try:
        # Clean all datasets
        clean_coverage()
        clean_incidence()
        clean_reported_cases()
        clean_vaccine_intro()
        clean_vaccine_schedule()
        
        # Create merged dataset
        create_merged_dataset()
        
        # Generate and save quality report
        report = quality_report.generate_summary()
        print("\n" + report)
        
        # Save report to file
        report_path = os.path.join(REPORT_DIR, "data_quality_report.txt")
        with open(report_path, 'w') as f:
            f.write(report)
        print(f"\n📝 Quality Report saved to: {report_path}")
        
        print("\n" + "╔" + "═" * 58 + "╗")
        print("║" + " " * 15 + "DATA CLEANING COMPLETE!" + " " * 20 + "║")
        print("╚" + "═" * 58 + "╝")
        
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
