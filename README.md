# Vaccination Data Analysis and Visualization

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Dash](https://img.shields.io/badge/Dash-Plotly-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 Live Dashboard

**[▶️ Click here to view the Live Dashboard](https://vaccination-dashboard.onrender.com)**

_(Note: First load may take 30-60 seconds as the server wakes up)_

---

## 📊 Project Overview

A comprehensive data analysis and visualization project exploring global vaccination coverage trends, disease patterns, and vaccine effectiveness across 245 countries from 1980-2023.

### Key Insights

- 📈 Global coverage improved from **61% (1990)** to **73% (2020)**
- 💉 DTP drop-off rate reduced from **~15%** to **~5%**
- 📉 Disease cases reduced by **50-60%** since 2005
- 🌍 **292.8 million** total cases tracked across **69 antigens**

---

## 🖥️ Dashboard Features

| Feature                 | Description                                        |
| ----------------------- | -------------------------------------------------- |
| **KPI Cards**           | Countries, Antigens, Coverage %, Total Cases       |
| **Interactive Filters** | Year range, Country, Antigen selection             |
| **Coverage Analysis**   | Global trends, vaccine comparison, geographic view |
| **Disease Analysis**    | Case trends, disease rankings, correlations        |
| **Comparison Tools**    | DTP drop-off, decade analysis                      |

---

## 📁 Project Structure

```
Vaccination Data Analysis and Visualization/
├── dashboard.py              # Interactive Plotly Dash dashboard
├── app.py                    # Production server entry point
├── requirements.txt          # Python dependencies
├── Procfile                  # Deployment configuration
├── scripts/
│   ├── data_cleaning.py      # Data cleaning pipeline
│   ├── eda_analysis.py       # Exploratory data analysis
│   ├── setup_database.py     # SQLite database setup
│   └── export_powerbi.py     # Power BI data export
├── cleaned_data/             # Processed CSV files
├── eda_outputs/              # Generated visualizations
├── powerbi_data/             # Power BI ready files
└── database/                 # SQLite database
```

---

## 🚀 Quick Start

### Run Locally

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/Vaccination-Data-Analysis.git
cd Vaccination-Data-Analysis

# Install dependencies
pip install -r requirements.txt

# Run data cleaning (first time only)
python scripts/data_cleaning.py

# Launch dashboard
python dashboard.py
```

Then open **http://127.0.0.1:8050** in your browser.

---

## 📦 Installation

### Prerequisites

- Python 3.8+
- pip package manager

### Dependencies

```
pandas>=1.5.0
numpy>=1.21.0
plotly>=5.15.0
dash>=2.11.0
dash-bootstrap-components>=1.4.0
openpyxl>=3.0.0
scipy>=1.9.0
matplotlib>=3.5.0
seaborn>=0.12.0
gunicorn>=21.0.0
```

---

## 📊 Data Sources

The project uses WHO vaccination data covering:

- **Coverage Data**: Vaccination coverage by country, year, and antigen
- **Incidence Data**: Disease incidence rates
- **Reported Cases**: Disease case counts
- **Vaccine Introduction**: Vaccine rollout dates
- **Vaccine Schedule**: Immunization schedules

---

## 🔧 Data Pipeline

1. **Data Cleaning** (`data_cleaning.py`)
   - Missing value imputation using group medians
   - Outlier detection and capping
   - Data validation and standardization

2. **EDA Analysis** (`eda_analysis.py`)
   - Statistical summaries
   - Distribution analysis
   - Time series trends
   - Correlation analysis
   - Geographic patterns

3. **Dashboard** (`dashboard.py`)
   - Interactive Plotly visualizations
   - Real-time filtering
   - Multiple analysis tabs

---

## 📈 Key Visualizations

### Generated Charts (in `eda_outputs/`)

- `distribution_analysis.png` - Coverage distribution
- `time_series_analysis.png` - Temporal trends
- `correlation_analysis.png` - Variable relationships
- `geographical_analysis.png` - Regional patterns
- `disease_analysis.png` - Disease patterns
- `vaccine_effectiveness.png` - Vaccine effectiveness

---

## 🔗 Power BI Integration

For Power BI users:

1. Import `powerbi_data/VaccinationData_PowerBI.xlsx`
2. Use DAX measures from `powerbi_data/DAX_Measures.txt`
3. Follow `POWER_BI_INTEGRATION_GUIDE.md`

---

## 📝 License

This project is licensed under the MIT License.

---

## 👤 Author

Created as a data analysis portfolio project demonstrating:

- Data cleaning and preprocessing
- Exploratory data analysis
- Interactive dashboard development
- Cloud deployment

---

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

---

## 📧 Contact

For questions or feedback, please open an issue on GitHub.
