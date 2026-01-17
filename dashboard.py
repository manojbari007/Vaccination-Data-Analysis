"""
Vaccination Data Interactive Dashboard
=======================================
Interactive web dashboard using Plotly Dash for exploring vaccination data.
This provides a Power BI-like experience in the browser.
"""

import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import sqlite3
import os

# Configuration
DB_PATH = r"d:\Vaccination Data Analysis and Visualization\database\vaccination.db"
CLEANED_DIR = r"d:\Vaccination Data Analysis and Visualization\cleaned_data"

# Load data
def load_data():
    """Load data from database or CSV files."""
    data = {}
    
    # Try loading from CSV (faster for large datasets)
    csv_files = {
        'coverage': 'coverage_cleaned.csv',
        'incidence': 'incidence_cleaned.csv',
        'cases': 'reported_cases_cleaned.csv',
        'merged': 'merged_analytical_data.csv'
    }
    
    for name, file in csv_files.items():
        path = os.path.join(CLEANED_DIR, file)
        if os.path.exists(path):
            data[name] = pd.read_csv(path)
            print(f"Loaded {name}: {data[name].shape}")
    
    return data

# Load data globally
print("Loading data...")
DATA = load_data()

# Get unique values for filters
YEARS = sorted(DATA['coverage']['year'].unique()) if 'coverage' in DATA else []
COUNTRIES = sorted(DATA['coverage']['country_name'].dropna().unique()) if 'coverage' in DATA else []
ANTIGENS = sorted(DATA['coverage']['antigen'].dropna().unique()) if 'coverage' in DATA else []
DISEASES = sorted(DATA['cases']['disease'].dropna().unique()) if 'cases' in DATA else []

# Initialize the app with Bootstrap theme
app = dash.Dash(
    __name__, 
    external_stylesheets=[dbc.themes.DARKLY],
    suppress_callback_exceptions=True
)

app.title = "Vaccination Data Dashboard"

# Custom CSS
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); }
            .card { background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 15px; }
            .kpi-card { text-align: center; padding: 20px; }
            .kpi-value { font-size: 2.5rem; font-weight: bold; color: #00d4ff; }
            .kpi-label { font-size: 0.9rem; color: #aaa; text-transform: uppercase; }
            .nav-tabs .nav-link.active { background: #00d4ff !important; color: #000 !important; }
            .nav-tabs .nav-link { color: #fff; }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Header
header = dbc.Navbar(
    dbc.Container([
        dbc.Row([
            dbc.Col(html.Img(src="https://img.icons8.com/fluency/48/syringe.png", height="40px"), width="auto"),
            dbc.Col(dbc.NavbarBrand("Vaccination Data Analysis Dashboard", className="ms-2 fs-3 fw-bold")),
        ], align="center"),
    ], fluid=True),
    color="dark",
    dark=True,
    className="mb-4"
)

# KPI Cards
def create_kpi_cards():
    if 'coverage' not in DATA:
        return html.Div("No data")
    
    df = DATA['coverage']
    recent = df[df['year'] >= 2018]
    
    kpis = [
        {"label": "Countries Tracked", "value": f"{df['country_code'].nunique():,}"},
        {"label": "Antigens Covered", "value": f"{df['antigen'].nunique()}"},
        {"label": "Years of Data", "value": f"{df['year'].min()} - {df['year'].max()}"},
        {"label": "Avg Coverage (2018+)", "value": f"{recent['coverage'].mean():.1f}%"},
    ]
    
    if 'cases' in DATA:
        total_cases = DATA['cases']['cases'].sum()
        kpis.append({"label": "Total Cases Reported", "value": f"{total_cases/1e6:.1f}M"})
    
    cards = []
    for kpi in kpis:
        cards.append(
            dbc.Col(
                dbc.Card([
                    html.Div(kpi['value'], className="kpi-value"),
                    html.Div(kpi['label'], className="kpi-label")
                ], className="kpi-card card"),
                md=2
            )
        )
    
    return dbc.Row(cards, className="mb-4 g-3")

# Filters
filters = dbc.Card([
    dbc.CardBody([
        dbc.Row([
            dbc.Col([
                html.Label("Year Range", className="fw-bold"),
                dcc.RangeSlider(
                    id='year-slider',
                    min=min(YEARS) if YEARS else 1980,
                    max=max(YEARS) if YEARS else 2023,
                    value=[2010, max(YEARS) if YEARS else 2023],
                    marks={y: str(y) for y in range(min(YEARS) if YEARS else 1980, (max(YEARS) if YEARS else 2023)+1, 10)},
                    step=1
                )
            ], md=4),
            dbc.Col([
                html.Label("Countries", className="fw-bold"),
                dcc.Dropdown(
                    id='country-dropdown',
                    options=[{'label': c, 'value': c} for c in COUNTRIES[:100]],
                    multi=True,
                    placeholder="Select countries...",
                    className="text-dark"
                )
            ], md=4),
            dbc.Col([
                html.Label("Antigens", className="fw-bold"),
                dcc.Dropdown(
                    id='antigen-dropdown',
                    options=[{'label': a, 'value': a} for a in ANTIGENS],
                    multi=True,
                    placeholder="Select antigens...",
                    className="text-dark"
                )
            ], md=4),
        ])
    ])
], className="mb-4")

# Tab content
tab_overview = dbc.Container([
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Global Coverage Trend"),
                dbc.CardBody(dcc.Graph(id='coverage-trend'))
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Coverage by Vaccine"),
                dbc.CardBody(dcc.Graph(id='vaccine-coverage'))
            ])
        ], md=6),
    ], className="mb-4"),
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Top/Bottom Countries by Coverage"),
                dbc.CardBody(dcc.Graph(id='country-ranking'))
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Coverage Distribution"),
                dbc.CardBody(dcc.Graph(id='coverage-distribution'))
            ])
        ], md=6),
    ]),
], fluid=True)

tab_diseases = dbc.Container([
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Disease Cases Over Time"),
                dbc.CardBody(dcc.Graph(id='disease-trend'))
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Top Diseases by Cases"),
                dbc.CardBody(dcc.Graph(id='disease-ranking'))
            ])
        ], md=6),
    ], className="mb-4"),
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Coverage vs Incidence Correlation"),
                dbc.CardBody(dcc.Graph(id='correlation-plot'))
            ])
        ], md=12),
    ]),
], fluid=True)

tab_comparison = dbc.Container([
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("DTP Drop-off Analysis (DTP1 vs DTP3)"),
                dbc.CardBody(dcc.Graph(id='dropoff-analysis'))
            ])
        ], md=6),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Coverage by Decade"),
                dbc.CardBody(dcc.Graph(id='decade-coverage'))
            ])
        ], md=6),
    ]),
], fluid=True)

# Layout
app.layout = dbc.Container([
    header,
    create_kpi_cards(),
    filters,
    dbc.Tabs([
        dbc.Tab(tab_overview, label="Overview", tab_id="overview"),
        dbc.Tab(tab_diseases, label="Disease Analysis", tab_id="diseases"),
        dbc.Tab(tab_comparison, label="Comparison", tab_id="comparison"),
    ], id="tabs", active_tab="overview"),
], fluid=True)

# Callbacks
@app.callback(
    Output('coverage-trend', 'figure'),
    [Input('year-slider', 'value'), Input('country-dropdown', 'value'), Input('antigen-dropdown', 'value')]
)
def update_coverage_trend(years, countries, antigens):
    df = DATA['coverage'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    if countries:
        df = df[df['country_name'].isin(countries)]
    if antigens:
        df = df[df['antigen'].isin(antigens)]
    
    yearly = df.groupby('year')['coverage'].mean().reset_index()
    
    fig = px.line(yearly, x='year', y='coverage', 
                  title='Average Vaccination Coverage Over Time',
                  template='plotly_dark')
    fig.update_traces(line=dict(width=3, color='#00d4ff'), fill='tozeroy', fillcolor='rgba(0,212,255,0.2)')
    fig.update_layout(yaxis_title='Coverage (%)', xaxis_title='Year')
    return fig

@app.callback(
    Output('vaccine-coverage', 'figure'),
    [Input('year-slider', 'value')]
)
def update_vaccine_coverage(years):
    df = DATA['coverage'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    vaccine_avg = df.groupby('antigen')['coverage'].mean().nlargest(15).reset_index()
    
    fig = px.bar(vaccine_avg, x='coverage', y='antigen', orientation='h',
                 title='Top 15 Vaccines by Average Coverage',
                 template='plotly_dark', color='coverage',
                 color_continuous_scale='Viridis')
    fig.update_layout(yaxis={'categoryorder': 'total ascending'}, xaxis_title='Coverage (%)')
    return fig

@app.callback(
    Output('country-ranking', 'figure'),
    [Input('year-slider', 'value')]
)
def update_country_ranking(years):
    df = DATA['coverage'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    country_avg = df.groupby('country_name')['coverage'].mean().sort_values()
    
    bottom = country_avg.head(10).reset_index()
    top = country_avg.tail(10).reset_index()
    
    fig = make_subplots(rows=1, cols=2, subplot_titles=['Lowest Coverage', 'Highest Coverage'])
    fig.add_trace(go.Bar(x=bottom['coverage'], y=bottom['country_name'], orientation='h', 
                         marker_color='#ff6b6b', name='Lowest'), row=1, col=1)
    fig.add_trace(go.Bar(x=top['coverage'], y=top['country_name'], orientation='h',
                         marker_color='#51cf66', name='Highest'), row=1, col=2)
    fig.update_layout(template='plotly_dark', showlegend=False)
    return fig

@app.callback(
    Output('coverage-distribution', 'figure'),
    [Input('year-slider', 'value')]
)
def update_distribution(years):
    df = DATA['coverage'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    fig = px.histogram(df, x='coverage', nbins=50, 
                       title='Coverage Distribution',
                       template='plotly_dark', color_discrete_sequence=['#00d4ff'])
    fig.update_layout(xaxis_title='Coverage (%)', yaxis_title='Frequency')
    return fig

@app.callback(
    Output('disease-trend', 'figure'),
    [Input('year-slider', 'value')]
)
def update_disease_trend(years):
    if 'cases' not in DATA:
        return go.Figure()
    
    df = DATA['cases'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    yearly = df.groupby('year')['cases'].sum().reset_index()
    
    fig = px.area(yearly, x='year', y='cases',
                  title='Total Disease Cases Over Time',
                  template='plotly_dark', color_discrete_sequence=['#ff6b6b'])
    fig.update_layout(yaxis_title='Cases', xaxis_title='Year')
    return fig

@app.callback(
    Output('disease-ranking', 'figure'),
    [Input('year-slider', 'value')]
)
def update_disease_ranking(years):
    if 'cases' not in DATA:
        return go.Figure()
    
    df = DATA['cases'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    disease_total = df.groupby('disease')['cases'].sum().nlargest(10).reset_index()
    
    fig = px.bar(disease_total, x='cases', y='disease', orientation='h',
                 title='Top 10 Diseases by Total Cases',
                 template='plotly_dark', color='cases',
                 color_continuous_scale='Reds')
    fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    return fig

@app.callback(
    Output('correlation-plot', 'figure'),
    [Input('year-slider', 'value')]
)
def update_correlation(years):
    if 'merged' not in DATA:
        return go.Figure()
    
    df = DATA['merged'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    fig = px.scatter(df.sample(min(1000, len(df))), 
                     x='avg_coverage', y='total_cases',
                     color='year', size='total_doses',
                     title='Coverage vs Disease Cases',
                     template='plotly_dark', hover_data=['country_name'])
    fig.update_layout(xaxis_title='Average Coverage (%)', yaxis_title='Total Cases')
    return fig

@app.callback(
    Output('dropoff-analysis', 'figure'),
    [Input('year-slider', 'value')]
)
def update_dropoff(years):
    df = DATA['coverage'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    dtp1 = df[df['antigen'] == 'DTPCV1'].groupby('year')['coverage'].mean()
    dtp3 = df[df['antigen'] == 'DTPCV3'].groupby('year')['coverage'].mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=dtp1.index, y=dtp1.values, name='DTP1', line=dict(color='#00d4ff', width=3)))
    fig.add_trace(go.Scatter(x=dtp3.index, y=dtp3.values, name='DTP3', line=dict(color='#ff6b6b', width=3)))
    fig.add_trace(go.Scatter(x=dtp1.index, y=dtp1.values, fill='tonexty', 
                             fillcolor='rgba(100,100,100,0.3)', line=dict(width=0), showlegend=False))
    fig.update_layout(template='plotly_dark', title='DTP Drop-off Rate (DTP1 vs DTP3)',
                      yaxis_title='Coverage (%)', xaxis_title='Year')
    return fig

@app.callback(
    Output('decade-coverage', 'figure'),
    [Input('year-slider', 'value')]
)
def update_decade(years):
    df = DATA['coverage'].copy()
    df['decade'] = (df['year'] // 10) * 10
    
    decade_avg = df.groupby('decade')['coverage'].mean().reset_index()
    
    fig = px.bar(decade_avg, x='decade', y='coverage',
                 title='Average Coverage by Decade',
                 template='plotly_dark', color='coverage',
                 color_continuous_scale='Viridis')
    fig.update_layout(xaxis_title='Decade', yaxis_title='Coverage (%)')
    return fig

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  VACCINATION DATA DASHBOARD")
    print("="*60)
    print("\n  Starting server...")
    print("  Open http://127.0.0.1:8050 in your browser")
    print("\n  Press Ctrl+C to stop the server")
    print("="*60 + "\n")
    app.run(debug=False, port=8050)
