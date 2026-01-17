"""
Power BI Data Export Script
============================
Exports cleaned vaccination data to Excel format optimized for Power BI.
Creates a multi-sheet Excel workbook ready for direct import into Power BI Desktop.
"""

import pandas as pd
import os
from datetime import datetime

# Configuration
CLEANED_DIR = r"d:\Vaccination Data Analysis and Visualization\cleaned_data"
POWERBI_DIR = r"d:\Vaccination Data Analysis and Visualization\powerbi_data"

if not os.path.exists(POWERBI_DIR):
    os.makedirs(POWERBI_DIR)

def create_powerbi_dataset():
    """Create optimized dataset for Power BI."""
    print("=" * 60)
    print("CREATING POWER BI OPTIMIZED DATASET")
    print("=" * 60)
    
    # Load datasets
    print("\nLoading cleaned data...")
    coverage = pd.read_csv(os.path.join(CLEANED_DIR, "coverage_cleaned.csv"))
    incidence = pd.read_csv(os.path.join(CLEANED_DIR, "incidence_cleaned.csv"))
    cases = pd.read_csv(os.path.join(CLEANED_DIR, "reported_cases_cleaned.csv"))
    merged = pd.read_csv(os.path.join(CLEANED_DIR, "merged_analytical_data.csv"))
    
    print(f"  Coverage: {coverage.shape}")
    print(f"  Incidence: {incidence.shape}")
    print(f"  Cases: {cases.shape}")
    print(f"  Merged: {merged.shape}")
    
    # Create summary tables for faster Power BI performance
    print("\nCreating summary tables...")
    
    # 1. Coverage Summary by Country-Year
    coverage_summary = coverage.groupby(['country_code', 'country_name', 'year']).agg({
        'coverage': 'mean',
        'target_number': 'sum',
        'doses': 'sum'
    }).reset_index()
    coverage_summary.columns = ['country_code', 'country_name', 'year', 'avg_coverage', 'total_target', 'total_doses']
    coverage_summary['coverage_rate'] = (coverage_summary['total_doses'] / coverage_summary['total_target'] * 100).clip(0, 100)
    print(f"  Coverage Summary: {coverage_summary.shape}")
    
    # 2. Coverage by Antigen
    antigen_summary = coverage.groupby(['antigen', 'year']).agg({
        'coverage': 'mean',
        'target_number': 'sum',
        'doses': 'sum'
    }).reset_index()
    antigen_summary.columns = ['antigen', 'year', 'avg_coverage', 'total_target', 'total_doses']
    print(f"  Antigen Summary: {antigen_summary.shape}")
    
    # 3. Disease Cases Summary
    cases_summary = cases.groupby(['country_code', 'country_name', 'year', 'disease']).agg({
        'cases': 'sum'
    }).reset_index()
    print(f"  Cases Summary: {cases_summary.shape}")
    
    # 4. Incidence Summary
    incidence_summary = incidence.groupby(['country_code', 'country_name', 'year', 'disease']).agg({
        'incidence_rate': 'mean'
    }).reset_index()
    print(f"  Incidence Summary: {incidence_summary.shape}")
    
    # 5. Global Yearly Summary
    global_summary = coverage.groupby('year').agg({
        'coverage': ['mean', 'median', 'std', 'min', 'max'],
        'target_number': 'sum',
        'doses': 'sum',
        'country_code': 'nunique'
    }).reset_index()
    global_summary.columns = ['year', 'avg_coverage', 'median_coverage', 'std_coverage', 
                               'min_coverage', 'max_coverage', 'total_target', 'total_doses', 'countries']
    print(f"  Global Summary: {global_summary.shape}")
    
    # 6. Dimension Tables
    dim_countries = coverage[['country_code', 'country_name']].drop_duplicates().sort_values('country_name')
    dim_antigens = coverage[['antigen']].drop_duplicates().sort_values('antigen')
    dim_antigens['antigen_id'] = range(1, len(dim_antigens) + 1)
    dim_diseases = cases[['disease']].drop_duplicates().sort_values('disease')
    dim_diseases['disease_id'] = range(1, len(dim_diseases) + 1)
    dim_years = pd.DataFrame({'year': sorted(coverage['year'].unique())})
    dim_years['decade'] = (dim_years['year'] // 10) * 10
    dim_years['year_label'] = dim_years['year'].astype(str)
    
    print(f"  Dim Countries: {dim_countries.shape}")
    print(f"  Dim Antigens: {dim_antigens.shape}")
    print(f"  Dim Diseases: {dim_diseases.shape}")
    print(f"  Dim Years: {dim_years.shape}")
    
    # Export to Excel
    print("\nExporting to Excel...")
    excel_path = os.path.join(POWERBI_DIR, "VaccinationData_PowerBI.xlsx")
    
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        # Main fact tables
        coverage_summary.to_excel(writer, sheet_name='Coverage', index=False)
        antigen_summary.to_excel(writer, sheet_name='Antigens', index=False)
        cases_summary.to_excel(writer, sheet_name='Cases', index=False)
        incidence_summary.to_excel(writer, sheet_name='Incidence', index=False)
        global_summary.to_excel(writer, sheet_name='GlobalSummary', index=False)
        merged.to_excel(writer, sheet_name='MergedAnalysis', index=False)
        
        # Dimension tables
        dim_countries.to_excel(writer, sheet_name='DimCountries', index=False)
        dim_antigens.to_excel(writer, sheet_name='DimAntigens', index=False)
        dim_diseases.to_excel(writer, sheet_name='DimDiseases', index=False)
        dim_years.to_excel(writer, sheet_name='DimYears', index=False)
    
    print(f"\nSaved: {excel_path}")
    
    # Also create individual CSVs for flexibility
    print("\nExporting individual CSVs...")
    coverage_summary.to_csv(os.path.join(POWERBI_DIR, "coverage_summary.csv"), index=False)
    antigen_summary.to_csv(os.path.join(POWERBI_DIR, "antigen_summary.csv"), index=False)
    cases_summary.to_csv(os.path.join(POWERBI_DIR, "cases_summary.csv"), index=False)
    global_summary.to_csv(os.path.join(POWERBI_DIR, "global_summary.csv"), index=False)
    dim_countries.to_csv(os.path.join(POWERBI_DIR, "dim_countries.csv"), index=False)
    dim_years.to_csv(os.path.join(POWERBI_DIR, "dim_years.csv"), index=False)
    
    print("\nAll files exported to:", POWERBI_DIR)
    return excel_path


def create_dax_measures():
    """Create DAX measures file for Power BI."""
    dax_measures = '''
// ============================================
// DAX MEASURES FOR VACCINATION DATA DASHBOARD
// ============================================
// Copy these measures into Power BI Desktop
// Go to Modeling > New Measure and paste each measure

// --- BASIC METRICS ---

// Average Coverage
Average Coverage = 
AVERAGE('Coverage'[avg_coverage])

// Total Doses Administered
Total Doses = 
SUM('Coverage'[total_doses])

// Total Target Population
Total Target = 
SUM('Coverage'[total_target])

// Coverage Rate (calculated)
Coverage Rate = 
DIVIDE([Total Doses], [Total Target], 0) * 100

// Total Disease Cases
Total Cases = 
SUM('Cases'[cases])

// --- COMPARATIVE METRICS ---

// Year-over-Year Coverage Change
YoY Coverage Change = 
VAR CurrentYearCoverage = [Average Coverage]
VAR PreviousYearCoverage = 
    CALCULATE(
        [Average Coverage],
        DATEADD('DimYears'[year], -1, YEAR)
    )
RETURN
    CurrentYearCoverage - PreviousYearCoverage

// Coverage vs 90% Target
Coverage Gap to 90% = 
90 - [Average Coverage]

// Countries Above 90% Coverage
Countries Above 90% = 
CALCULATE(
    DISTINCTCOUNT('Coverage'[country_code]),
    'Coverage'[avg_coverage] >= 90
)

// Countries Below 50% Coverage
Countries Below 50% = 
CALCULATE(
    DISTINCTCOUNT('Coverage'[country_code]),
    'Coverage'[avg_coverage] < 50
)

// --- RANKING METRICS ---

// Country Coverage Rank
Coverage Rank = 
RANKX(
    ALL('Coverage'[country_name]),
    [Average Coverage],
    ,
    DESC,
    DENSE
)

// Antigen Coverage Rank
Antigen Rank = 
RANKX(
    ALL('Antigens'[antigen]),
    [Average Coverage],
    ,
    DESC,
    DENSE
)

// --- TIME INTELLIGENCE ---

// Coverage This Decade
Coverage This Decade = 
CALCULATE(
    [Average Coverage],
    'DimYears'[decade] = MAX('DimYears'[decade])
)

// Coverage Last Decade
Coverage Last Decade = 
CALCULATE(
    [Average Coverage],
    'DimYears'[decade] = MAX('DimYears'[decade]) - 10
)

// Decade Improvement
Decade Improvement = 
[Coverage This Decade] - [Coverage Last Decade]

// --- CONDITIONAL FORMATTING ---

// Coverage Status
Coverage Status = 
SWITCH(
    TRUE(),
    [Average Coverage] >= 90, "Excellent",
    [Average Coverage] >= 70, "Good",
    [Average Coverage] >= 50, "Fair",
    "Needs Improvement"
)

// Coverage Color
Coverage Color = 
SWITCH(
    TRUE(),
    [Average Coverage] >= 90, "#2E7D32",  // Green
    [Average Coverage] >= 70, "#F9A825",  // Yellow
    [Average Coverage] >= 50, "#EF6C00",  // Orange
    "#C62828"  // Red
)

// --- DTP DROP-OFF ANALYSIS ---

// DTP1 Coverage
DTP1 Coverage = 
CALCULATE(
    AVERAGE('Coverage'[avg_coverage]),
    'Antigens'[antigen] = "DTPCV1"
)

// DTP3 Coverage
DTP3 Coverage = 
CALCULATE(
    AVERAGE('Coverage'[avg_coverage]),
    'Antigens'[antigen] = "DTPCV3"
)

// DTP Drop-off Rate
DTP Dropoff Rate = 
[DTP1 Coverage] - [DTP3 Coverage]

// --- DISEASE METRICS ---

// Average Incidence Rate
Avg Incidence Rate = 
AVERAGE('Incidence'[incidence_rate])

// Case Reduction %
Case Reduction % = 
VAR EarlyCases = 
    CALCULATE(SUM('Cases'[cases]), 'DimYears'[year] <= 2000)
VAR RecentCases = 
    CALCULATE(SUM('Cases'[cases]), 'DimYears'[year] >= 2015)
RETURN
    DIVIDE(EarlyCases - RecentCases, EarlyCases, 0) * 100
'''
    
    dax_path = os.path.join(POWERBI_DIR, "DAX_Measures.txt")
    with open(dax_path, 'w') as f:
        f.write(dax_measures)
    print(f"DAX Measures saved to: {dax_path}")
    return dax_path


def create_powerbi_instructions():
    """Create detailed Power BI setup instructions."""
    instructions = '''
================================================================================
              POWER BI DESKTOP - STEP BY STEP SETUP GUIDE
================================================================================

Follow these steps to create your Vaccination Data Dashboard in Power BI Desktop.

--------------------------------------------------------------------------------
STEP 1: OPEN POWER BI DESKTOP
--------------------------------------------------------------------------------
1. Launch Power BI Desktop on your computer
2. If prompted, sign in with your Microsoft account (optional)
3. Click "Get Data" on the Home ribbon

--------------------------------------------------------------------------------
STEP 2: IMPORT THE EXCEL FILE
--------------------------------------------------------------------------------
1. Click "Get Data" > "Excel workbook"
2. Navigate to: D:\\Vaccination Data Analysis and Visualization\\powerbi_data\\
3. Select: VaccinationData_PowerBI.xlsx
4. Click "Open"

5. In the Navigator window, check ALL these sheets:
   [x] Coverage
   [x] Antigens
   [x] Cases
   [x] Incidence
   [x] GlobalSummary
   [x] MergedAnalysis
   [x] DimCountries
   [x] DimAntigens
   [x] DimDiseases
   [x] DimYears

6. Click "Load" (or "Transform Data" to preview first)

--------------------------------------------------------------------------------
STEP 3: CREATE DATA MODEL RELATIONSHIPS
--------------------------------------------------------------------------------
1. Click the "Model" view icon on the left sidebar
2. Create these relationships by dragging fields:

   Coverage[country_code] -----> DimCountries[country_code]
   Coverage[year] -----> DimYears[year]
   Cases[country_code] -----> DimCountries[country_code]
   Cases[year] -----> DimYears[year]
   Incidence[country_code] -----> DimCountries[country_code]
   Incidence[year] -----> DimYears[year]
   Antigens[year] -----> DimYears[year]

--------------------------------------------------------------------------------
STEP 4: CREATE DAX MEASURES
--------------------------------------------------------------------------------
1. Click "Report" view on the left sidebar
2. Go to "Modeling" tab > "New Measure"
3. Open the file: DAX_Measures.txt in the powerbi_data folder
4. Copy and paste each measure one by one
5. Key measures to add first:
   - Average Coverage
   - Total Doses
   - Total Cases
   - Coverage Rate
   - YoY Coverage Change

--------------------------------------------------------------------------------
STEP 5: CREATE VISUALIZATIONS
--------------------------------------------------------------------------------

PAGE 1: EXECUTIVE DASHBOARD
---------------------------
Add these visuals:

1. CARDS (Top Row) - 5 cards showing KPIs:
   - Card 1: Countries (DISTINCTCOUNT of country_code)
   - Card 2: Antigens (DISTINCTCOUNT of antigen)
   - Card 3: Average Coverage (use measure)
   - Card 4: Total Doses (use measure)
   - Card 5: Total Cases (use measure)

2. LINE CHART (Coverage Trend):
   - X-axis: DimYears[year]
   - Y-axis: Average Coverage
   - Add trend line (Analytics pane)

3. BAR CHART (Top Vaccines):
   - Y-axis: DimAntigens[antigen]
   - X-axis: Average Coverage
   - Sort descending, show top 15

4. MAP (Geographic Coverage):
   - Location: DimCountries[country_name]
   - Color saturation: Average Coverage
   - Size: Total Doses

PAGE 2: COVERAGE ANALYSIS
-------------------------
1. MATRIX (Country x Year):
   - Rows: country_name
   - Columns: year
   - Values: avg_coverage
   - Apply conditional formatting (green high, red low)

2. FUNNEL (Coverage Status):
   - Category: Coverage Status measure
   - Values: Count of countries

3. SCATTER PLOT (Coverage vs Cases):
   - X-axis: Average Coverage
   - Y-axis: Total Cases
   - Legend: country_name

PAGE 3: DISEASE TRENDS
----------------------
1. AREA CHART (Cases Over Time):
   - X-axis: year
   - Y-axis: SUM(cases)
   - Legend: disease

2. TREEMAP (Disease Distribution):
   - Group: disease
   - Values: SUM(cases)

3. TABLE (Detailed View):
   - Columns: country_name, year, disease, cases, incidence_rate

--------------------------------------------------------------------------------
STEP 6: ADD SLICERS (FILTERS)
--------------------------------------------------------------------------------
Add these slicers to allow filtering:

1. YEAR SLICER:
   - Field: DimYears[year]
   - Style: Slider (range)

2. COUNTRY SLICER:
   - Field: DimCountries[country_name]
   - Style: Dropdown

3. ANTIGEN SLICER:
   - Field: DimAntigens[antigen]
   - Style: Dropdown

4. DISEASE SLICER:
   - Field: DimDiseases[disease]
   - Style: Dropdown

--------------------------------------------------------------------------------
STEP 7: FORMAT & THEME
--------------------------------------------------------------------------------
1. Go to View > Themes
2. Select a dark theme for modern look (optional)
3. Add a title text box: "Vaccination Data Analysis Dashboard"
4. Add company logo if needed
5. Ensure all charts have proper titles

--------------------------------------------------------------------------------
STEP 8: SAVE & PUBLISH
--------------------------------------------------------------------------------
1. File > Save As
2. Save as: VaccinationDashboard.pbix
3. Location: D:\\Vaccination Data Analysis and Visualization\\

To publish to Power BI Service:
1. Click "Publish" on Home ribbon
2. Select your workspace
3. Open in browser to share

================================================================================
                              TROUBLESHOOTING
================================================================================

Q: Data not loading?
A: Check that the Excel file exists in powerbi_data folder. Run export_powerbi.py

Q: Relationships not working?
A: Ensure country_code and year columns have matching data types

Q: Maps not showing?
A: Enable map visuals: File > Options > Security > Enable Map

Q: Measures showing errors?
A: Check that table names match exactly (case-sensitive)

================================================================================
'''
    
    instructions_path = os.path.join(POWERBI_DIR, "PowerBI_Setup_Instructions.txt")
    with open(instructions_path, 'w') as f:
        f.write(instructions)
    print(f"Instructions saved to: {instructions_path}")
    return instructions_path


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  POWER BI DATA EXPORT TOOL")
    print("=" * 60)
    
    excel_path = create_powerbi_dataset()
    dax_path = create_dax_measures()
    instructions_path = create_powerbi_instructions()
    
    print("\n" + "=" * 60)
    print("  EXPORT COMPLETE!")
    print("=" * 60)
    print(f"\nFiles created in: {POWERBI_DIR}")
    print("\nTo import into Power BI Desktop:")
    print("1. Open Power BI Desktop")
    print("2. Get Data > Excel")
    print(f"3. Select: {excel_path}")
    print("4. Follow instructions in: PowerBI_Setup_Instructions.txt")
    print("\n" + "=" * 60)
