"""
Enhanced Exploratory Data Analysis for Vaccination Data
========================================================
Comprehensive EDA with statistical analysis, visualizations, and insights.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
import os
from scipy import stats
import warnings
import sys
warnings.filterwarnings('ignore')

# Fix encoding for Windows console
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Configuration
DB_PATH = r"d:\Vaccination Data Analysis and Visualization\database\vaccination.db"
CLEANED_DIR = r"d:\Vaccination Data Analysis and Visualization\cleaned_data"
OUTPUT_DIR = r"d:\Vaccination Data Analysis and Visualization\eda_outputs"

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")

def load_data():
    """Load all cleaned datasets."""
    data = {}
    files = {
        'coverage': 'coverage_cleaned.csv',
        'incidence': 'incidence_cleaned.csv',
        'cases': 'reported_cases_cleaned.csv',
        'vaccine_intro': 'vaccine_introduction_cleaned.csv',
        'schedule': 'vaccine_schedule_cleaned.csv'
    }
    for name, file in files.items():
        path = os.path.join(CLEANED_DIR, file)
        if os.path.exists(path):
            data[name] = pd.read_csv(path)
            print(f"[OK] Loaded {name}: {data[name].shape}")
    
    # Try merged dataset
    merged_path = os.path.join(CLEANED_DIR, "merged_analytical_data.csv")
    if os.path.exists(merged_path):
        data['merged'] = pd.read_csv(merged_path)
        print(f"✅ Loaded merged: {data['merged'].shape}")
    
    return data


# ============== STATISTICAL SUMMARIES ==============

def statistical_summary(data):
    """Generate comprehensive statistical summaries."""
    print("\n" + "=" * 60)
    print("📊 STATISTICAL SUMMARIES")
    print("=" * 60)
    
    summaries = []
    
    if 'coverage' in data:
        df = data['coverage']
        print("\n🔹 COVERAGE DATA STATISTICS:")
        print(f"  Years Covered: {df['year'].min()} - {df['year'].max()}")
        print(f"  Countries: {df['country_code'].nunique()}")
        print(f"  Antigens: {df['antigen'].nunique()}")
        if 'coverage' in df.columns:
            print(f"  Coverage - Mean: {df['coverage'].mean():.2f}%, Median: {df['coverage'].median():.2f}%")
            print(f"  Coverage - Std: {df['coverage'].std():.2f}%, Range: {df['coverage'].min():.2f} - {df['coverage'].max():.2f}")
    
    if 'incidence' in data:
        df = data['incidence']
        print("\n🔹 INCIDENCE DATA STATISTICS:")
        print(f"  Diseases Tracked: {df['disease'].nunique()}")
        if 'incidence_rate' in df.columns:
            print(f"  Incidence Rate - Mean: {df['incidence_rate'].mean():.4f}")
            print(f"  Incidence Rate - Median: {df['incidence_rate'].median():.4f}")
    
    if 'cases' in data:
        df = data['cases']
        print("\n🔹 REPORTED CASES STATISTICS:")
        print(f"  Total Cases Reported: {df['cases'].sum():,.0f}")
        print(f"  Cases per Record - Mean: {df['cases'].mean():.2f}")


# ============== DISTRIBUTION ANALYSIS ==============

def distribution_analysis(data):
    """Analyze and visualize distributions."""
    print("\n" + "=" * 60)
    print("📈 DISTRIBUTION ANALYSIS")
    print("=" * 60)
    
    if 'coverage' in data:
        df = data['coverage']
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Coverage distribution
        if 'coverage' in df.columns:
            sns.histplot(df['coverage'].dropna(), kde=True, ax=axes[0, 0], color='steelblue')
            axes[0, 0].set_title('Coverage Distribution', fontsize=12, fontweight='bold')
            axes[0, 0].set_xlabel('Coverage (%)')
            
            # Box plot by year groups
            df['year_group'] = pd.cut(df['year'], bins=[1980, 1990, 2000, 2010, 2020, 2025],
                                       labels=['1980s', '1990s', '2000s', '2010s', '2020s'])
            df_sample = df.dropna(subset=['year_group', 'coverage']).sample(min(10000, len(df)))
            sns.boxplot(x='year_group', y='coverage', data=df_sample, ax=axes[0, 1], palette='Blues')
            axes[0, 1].set_title('Coverage by Decade', fontsize=12, fontweight='bold')
        
        # Top antigens
        if 'antigen' in df.columns:
            top_antigens = df['antigen'].value_counts().head(10)
            top_antigens.plot(kind='barh', ax=axes[1, 0], color='teal')
            axes[1, 0].set_title('Top 10 Antigens by Records', fontsize=12, fontweight='bold')
            axes[1, 0].invert_yaxis()
        
        # Year distribution
        df['year'].value_counts().sort_index().plot(ax=axes[1, 1], color='coral', linewidth=2)
        axes[1, 1].set_title('Records per Year', fontsize=12, fontweight='bold')
        axes[1, 1].fill_between(df['year'].value_counts().sort_index().index, 
                                 df['year'].value_counts().sort_index().values, alpha=0.3, color='coral')
        
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'distribution_analysis.png'), dpi=150)
        plt.close()
        print("✅ Saved distribution_analysis.png")


# ============== TIME SERIES ANALYSIS ==============

def time_series_analysis(data):
    """Analyze trends over time."""
    print("\n" + "=" * 60)
    print("📅 TIME SERIES ANALYSIS")
    print("=" * 60)
    
    if 'coverage' in data:
        df = data['coverage']
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Global coverage trend
        yearly_avg = df.groupby('year')['coverage'].mean()
        axes[0, 0].plot(yearly_avg.index, yearly_avg.values, 'b-o', linewidth=2, markersize=4)
        axes[0, 0].fill_between(yearly_avg.index, yearly_avg.values, alpha=0.3)
        axes[0, 0].set_title('Global Average Vaccination Coverage Over Time', fontsize=12, fontweight='bold')
        axes[0, 0].set_xlabel('Year')
        axes[0, 0].set_ylabel('Coverage (%)')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Coverage by major antigens
        major_antigens = ['DTPCV3', 'MCV1', 'POL3', 'BCG', 'HEPB3']
        antigen_trends = df[df['antigen'].isin(major_antigens)].groupby(['year', 'antigen'])['coverage'].mean().unstack()
        if not antigen_trends.empty:
            antigen_trends.plot(ax=axes[0, 1], linewidth=2, marker='o', markersize=3)
            axes[0, 1].set_title('Coverage Trends by Major Vaccines', fontsize=12, fontweight='bold')
            axes[0, 1].legend(title='Antigen', bbox_to_anchor=(1.02, 1), loc='upper left')
        
        # Year-over-year change
        yoy_change = yearly_avg.pct_change() * 100
        colors = ['green' if x > 0 else 'red' for x in yoy_change.values]
        axes[1, 0].bar(yoy_change.index, yoy_change.values, color=colors, alpha=0.7)
        axes[1, 0].axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        axes[1, 0].set_title('Year-over-Year Coverage Change (%)', fontsize=12, fontweight='bold')
        axes[1, 0].set_xlabel('Year')
        axes[1, 0].set_ylabel('Change (%)')
        
        # Coverage quartiles over time
        quartiles = df.groupby('year')['coverage'].quantile([0.25, 0.5, 0.75]).unstack()
        if not quartiles.empty:
            axes[1, 1].fill_between(quartiles.index, quartiles[0.25], quartiles[0.75], alpha=0.3, label='IQR')
            axes[1, 1].plot(quartiles.index, quartiles[0.5], 'b-', linewidth=2, label='Median')
            axes[1, 1].set_title('Coverage Distribution Over Time (Quartiles)', fontsize=12, fontweight='bold')
            axes[1, 1].legend()
        
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'time_series_analysis.png'), dpi=150)
        plt.close()
        print("✅ Saved time_series_analysis.png")


# ============== CORRELATION ANALYSIS ==============

def correlation_analysis(data):
    """Analyze correlations between variables."""
    print("\n" + "=" * 60)
    print("🔗 CORRELATION ANALYSIS")
    print("=" * 60)
    
    if 'merged' in data:
        df = data['merged']
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(numeric_cols) > 2:
            corr_matrix = df[numeric_cols].corr()
            
            fig, axes = plt.subplots(1, 2, figsize=(16, 6))
            
            # Heatmap
            sns.heatmap(corr_matrix, annot=True, cmap='RdBu_r', center=0, 
                       fmt='.2f', ax=axes[0], square=True)
            axes[0].set_title('Correlation Heatmap', fontsize=12, fontweight='bold')
            
            # Coverage vs Incidence scatter
            if 'avg_coverage' in df.columns and 'avg_incidence_rate' in df.columns:
                sample = df.dropna(subset=['avg_coverage', 'avg_incidence_rate']).sample(min(5000, len(df)))
                axes[1].scatter(sample['avg_coverage'], sample['avg_incidence_rate'], alpha=0.3, c='steelblue')
                axes[1].set_xlabel('Average Coverage (%)')
                axes[1].set_ylabel('Incidence Rate')
                axes[1].set_title('Coverage vs Incidence Rate', fontsize=12, fontweight='bold')
                
                # Add trend line
                z = np.polyfit(sample['avg_coverage'].dropna(), sample['avg_incidence_rate'].dropna(), 1)
                p = np.poly1d(z)
                x_line = np.linspace(sample['avg_coverage'].min(), sample['avg_coverage'].max(), 100)
                axes[1].plot(x_line, p(x_line), 'r--', linewidth=2, label='Trend')
                axes[1].legend()
            
            plt.tight_layout()
            plt.savefig(os.path.join(OUTPUT_DIR, 'correlation_analysis.png'), dpi=150)
            plt.close()
            print("✅ Saved correlation_analysis.png")


# ============== GEOGRAPHICAL ANALYSIS ==============

def geographical_analysis(data):
    """Analyze geographic patterns."""
    print("\n" + "=" * 60)
    print("🌍 GEOGRAPHICAL ANALYSIS")
    print("=" * 60)
    
    if 'coverage' in data:
        df = data['coverage']
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Top/Bottom countries by coverage
        recent = df[df['year'] >= 2015]
        country_avg = recent.groupby('country_name')['coverage'].mean().sort_values()
        
        # Bottom 15 countries
        bottom_15 = country_avg.head(15)
        bottom_15.plot(kind='barh', ax=axes[0, 0], color='salmon')
        axes[0, 0].set_title('Lowest Coverage Countries (2015+)', fontsize=12, fontweight='bold')
        axes[0, 0].set_xlabel('Coverage (%)')
        
        # Top 15 countries
        top_15 = country_avg.tail(15)
        top_15.plot(kind='barh', ax=axes[0, 1], color='seagreen')
        axes[0, 1].set_title('Highest Coverage Countries (2015+)', fontsize=12, fontweight='bold')
        axes[0, 1].set_xlabel('Coverage (%)')
        
        # Coverage distribution by region type
        if 'region_type' in df.columns:
            df.boxplot(column='coverage', by='region_type', ax=axes[1, 0])
            axes[1, 0].set_title('Coverage by Region Type', fontsize=12, fontweight='bold')
            plt.suptitle('')
        
        # Number of countries achieving 90%+ coverage
        threshold_df = recent.groupby('year').apply(
            lambda x: (x.groupby('country_code')['coverage'].mean() >= 90).sum()
        )
        threshold_df.plot(kind='bar', ax=axes[1, 1], color='purple', alpha=0.7)
        axes[1, 1].set_title('Countries with 90%+ Coverage by Year', fontsize=12, fontweight='bold')
        axes[1, 1].set_xlabel('Year')
        axes[1, 1].set_ylabel('Number of Countries')
        
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'geographical_analysis.png'), dpi=150)
        plt.close()
        print("✅ Saved geographical_analysis.png")


# ============== DISEASE ANALYSIS ==============

def disease_analysis(data):
    """Analyze disease patterns."""
    print("\n" + "=" * 60)
    print("🦠 DISEASE ANALYSIS")
    print("=" * 60)
    
    if 'cases' in data:
        df = data['cases']
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Total cases by disease
        disease_total = df.groupby('disease')['cases'].sum().sort_values(ascending=False).head(10)
        disease_total.plot(kind='barh', ax=axes[0, 0], color='indianred')
        axes[0, 0].set_title('Top 10 Diseases by Total Cases', fontsize=12, fontweight='bold')
        axes[0, 0].invert_yaxis()
        
        # Cases trend for major diseases
        top_diseases = disease_total.head(5).index.tolist()
        disease_trends = df[df['disease'].isin(top_diseases)].groupby(['year', 'disease'])['cases'].sum().unstack()
        if not disease_trends.empty:
            disease_trends.plot(ax=axes[0, 1], linewidth=2)
            axes[0, 1].set_title('Case Trends for Top 5 Diseases', fontsize=12, fontweight='bold')
            axes[0, 1].legend(bbox_to_anchor=(1.02, 1), loc='upper left')
        
        # Year-over-year total cases
        yearly_cases = df.groupby('year')['cases'].sum()
        axes[1, 0].fill_between(yearly_cases.index, yearly_cases.values, alpha=0.5, color='coral')
        axes[1, 0].plot(yearly_cases.index, yearly_cases.values, 'r-', linewidth=2)
        axes[1, 0].set_title('Total Reported Cases Over Time', fontsize=12, fontweight='bold')
        axes[1, 0].set_xlabel('Year')
        axes[1, 0].set_ylabel('Cases')
        
        # Countries with most cases
        country_cases = df.groupby('country_name')['cases'].sum().sort_values(ascending=False).head(10)
        country_cases.plot(kind='barh', ax=axes[1, 1], color='teal')
        axes[1, 1].invert_yaxis()
        axes[1, 1].set_title('Top 10 Countries by Total Cases', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'disease_analysis.png'), dpi=150)
        plt.close()
        print("✅ Saved disease_analysis.png")


# ============== VACCINE EFFECTIVENESS ANALYSIS ==============

def vaccine_effectiveness(data):
    """Analyze vaccine effectiveness indicators."""
    print("\n" + "=" * 60)
    print("💉 VACCINE EFFECTIVENESS ANALYSIS")
    print("=" * 60)
    
    if 'coverage' in data:
        df = data['coverage']
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # DTP drop-off analysis
        dtp1 = df[df['antigen'] == 'DTPCV1'].groupby('year')['coverage'].mean()
        dtp3 = df[df['antigen'] == 'DTPCV3'].groupby('year')['coverage'].mean()
        
        common_years = dtp1.index.intersection(dtp3.index)
        if len(common_years) > 0:
            axes[0, 0].plot(common_years, dtp1[common_years], 'b-o', label='DTP1', linewidth=2)
            axes[0, 0].plot(common_years, dtp3[common_years], 'r-s', label='DTP3', linewidth=2)
            axes[0, 0].fill_between(common_years, dtp1[common_years], dtp3[common_years], 
                                    alpha=0.3, color='gray', label='Drop-off')
            axes[0, 0].set_title('DTP Vaccination Drop-off Rate', fontsize=12, fontweight='bold')
            axes[0, 0].legend()
            axes[0, 0].set_ylabel('Coverage (%)')
        
        # Coverage improvement over decades
        df['decade'] = (df['year'] // 10) * 10
        decade_avg = df.groupby('decade')['coverage'].mean()
        colors = plt.cm.viridis(np.linspace(0, 1, len(decade_avg)))
        axes[0, 1].bar(decade_avg.index.astype(str), decade_avg.values, color=colors)
        axes[0, 1].set_title('Average Coverage by Decade', fontsize=12, fontweight='bold')
        axes[0, 1].set_ylabel('Coverage (%)')
        
        # Antigen coverage comparison (recent years)
        recent = df[df['year'] >= 2018]
        antigen_avg = recent.groupby('antigen')['coverage'].mean().sort_values(ascending=False).head(15)
        antigen_avg.plot(kind='barh', ax=axes[1, 0], color='steelblue')
        axes[1, 0].invert_yaxis()
        axes[1, 0].set_title('Top 15 Antigens by Coverage (2018+)', fontsize=12, fontweight='bold')
        
        # Coverage distribution violin plot
        sample = df[df['year'] >= 2010].sample(min(50000, len(df)))
        sample['year_str'] = sample['year'].astype(str)
        years_to_plot = sorted(sample['year_str'].unique())[-8:]  # Last 8 years
        sample_plot = sample[sample['year_str'].isin(years_to_plot)]
        sns.violinplot(x='year_str', y='coverage', data=sample_plot, ax=axes[1, 1], palette='muted')
        axes[1, 1].set_title('Coverage Distribution (Recent Years)', fontsize=12, fontweight='bold')
        axes[1, 1].set_xlabel('Year')
        
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, 'vaccine_effectiveness.png'), dpi=150)
        plt.close()
        print("✅ Saved vaccine_effectiveness.png")


# ============== GENERATE INSIGHTS REPORT ==============

def generate_insights(data):
    """Generate key insights from the analysis."""
    print("\n" + "=" * 60)
    print("💡 KEY INSIGHTS")
    print("=" * 60)
    
    insights = []
    
    if 'coverage' in data:
        df = data['coverage']
        
        # Insight 1: Overall trend
        early = df[df['year'] <= 2000]['coverage'].mean()
        recent = df[df['year'] >= 2015]['coverage'].mean()
        change = recent - early
        insights.append(f"📈 Global coverage improved by {change:.1f}% from pre-2000 ({early:.1f}%) to post-2015 ({recent:.1f}%)")
        
        # Insight 2: Countries needing attention
        low_coverage = df[df['year'] >= 2018].groupby('country_name')['coverage'].mean()
        struggling = low_coverage[low_coverage < 50].index.tolist()[:5]
        if struggling:
            insights.append(f"⚠️ Countries with <50% coverage: {', '.join(struggling)}")
        
        # Insight 3: Best performing antigens
        best_antigens = df[df['year'] >= 2018].groupby('antigen')['coverage'].mean().nlargest(3)
        insights.append(f"🏆 Top vaccines by coverage: {', '.join(best_antigens.index.tolist())}")
    
    if 'cases' in data:
        df = data['cases']
        
        # Insight 4: Disease trends
        early_cases = df[df['year'] <= 2005]['cases'].sum()
        recent_cases = df[df['year'] >= 2015]['cases'].sum()
        if early_cases > 0:
            reduction = ((early_cases - recent_cases) / early_cases) * 100
            insights.append(f"📉 Disease cases reduced by {reduction:.1f}% comparing pre-2005 to post-2015")
    
    for i, insight in enumerate(insights, 1):
        print(f"{i}. {insight}")
    
    # Save insights
    with open(os.path.join(OUTPUT_DIR, 'insights.txt'), 'w') as f:
        f.write("VACCINATION DATA ANALYSIS - KEY INSIGHTS\n")
        f.write("=" * 50 + "\n\n")
        for insight in insights:
            f.write(insight + "\n")
    print("\n✅ Saved insights.txt")


def main():
    """Main function to run complete EDA."""
    print("\n" + "╔" + "═" * 58 + "╗")
    print("║" + " " * 8 + "VACCINATION DATA - EXPLORATORY ANALYSIS" + " " * 11 + "║")
    print("╚" + "═" * 58 + "╝")
    
    # Load data
    data = load_data()
    
    if not data:
        print("❌ No data found. Run data_cleaning.py first.")
        return
    
    # Run all analyses
    statistical_summary(data)
    distribution_analysis(data)
    time_series_analysis(data)
    correlation_analysis(data)
    geographical_analysis(data)
    disease_analysis(data)
    vaccine_effectiveness(data)
    generate_insights(data)
    
    print("\n" + "╔" + "═" * 58 + "╗")
    print("║" + " " * 18 + "EDA COMPLETE!" + " " * 27 + "║")
    print("╚" + "═" * 58 + "╝")
    print(f"\n📁 All outputs saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
