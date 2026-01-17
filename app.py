"""
Vaccination Data Dashboard - Production Server
===============================================
Entry point for cloud deployment (Render, Heroku, etc.)
"""

import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import os

# Get the directory where app.py is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLEANED_DIR = os.path.join(BASE_DIR, "cleaned_data")

def load_data():
    """Load data from CSV files."""
    data = {}
    csv_files = {
        'coverage': 'coverage_summary.csv',
        'cases': 'cases_summary.csv',
        'merged': 'merged_analytical_data.csv',
        'global': 'global_summary.csv'
    }
    
    # Try loading from powerbi_data first (smaller files), fallback to cleaned_data
    powerbi_dir = os.path.join(BASE_DIR, "powerbi_data")
    
    for name, file in csv_files.items():
        # Try powerbi_data folder first
        path = os.path.join(powerbi_dir, file)
        if os.path.exists(path):
            data[name] = pd.read_csv(path)
            print(f"Loaded {name}: {data[name].shape}")
        else:
            # Fallback to cleaned_data
            alt_path = os.path.join(CLEANED_DIR, file.replace('_summary', '_cleaned'))
            if os.path.exists(alt_path):
                data[name] = pd.read_csv(alt_path)
                print(f"Loaded {name}: {data[name].shape}")
    
    return data

# Load data
print("Loading data for production...")
DATA = load_data()

# Get filter options
if 'coverage' in DATA:
    YEARS = sorted(DATA['coverage']['year'].unique())
    COUNTRIES = sorted(DATA['coverage']['country_name'].dropna().unique()) if 'country_name' in DATA['coverage'].columns else []
else:
    YEARS = list(range(1980, 2024))
    COUNTRIES = []

# Initialize app
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.DARKLY],
    suppress_callback_exceptions=True,
    meta_tags=[{'name': 'viewport', 'content': 'width=device-width, initial-scale=1'}]
)

# For Gunicorn
server = app.server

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
            body { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); min-height: 100vh; }
            .card { background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 15px; }
            .kpi-card { text-align: center; padding: 20px; }
            .kpi-value { font-size: 2rem; font-weight: bold; color: #00d4ff; }
            .kpi-label { font-size: 0.85rem; color: #aaa; text-transform: uppercase; }
            .nav-tabs .nav-link.active { background: #00d4ff !important; color: #000 !important; }
            .nav-tabs .nav-link { color: #fff; }
            @media (max-width: 768px) { .kpi-value { font-size: 1.5rem; } }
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
            dbc.Col(html.Span("💉", style={"fontSize": "2rem"}), width="auto"),
            dbc.Col(dbc.NavbarBrand("Vaccination Data Dashboard", className="ms-2 fs-4 fw-bold")),
        ], align="center"),
    ], fluid=True),
    color="dark",
    dark=True,
    className="mb-3"
)

# KPI Cards
def create_kpi_cards():
    if not DATA:
        return html.Div("Loading data...")
    
    kpis = [
        {"label": "Countries", "value": DATA['coverage']['country_code'].nunique() if 'coverage' in DATA else "N/A"},
        {"label": "Years", "value": f"{min(YEARS)}-{max(YEARS)}" if YEARS else "N/A"},
        {"label": "Avg Coverage", "value": f"{DATA['coverage']['avg_coverage'].mean():.1f}%" if 'coverage' in DATA else "N/A"},
        {"label": "Total Cases", "value": f"{DATA['cases']['cases'].sum()/1e6:.1f}M" if 'cases' in DATA else "N/A"},
    ]
    
    cards = [dbc.Col(dbc.Card([
        html.Div(str(kpi['value']), className="kpi-value"),
        html.Div(kpi['label'], className="kpi-label")
    ], className="kpi-card card"), xs=6, md=3) for kpi in kpis]
    
    return dbc.Row(cards, className="mb-3 g-2")

# Filters
filters = dbc.Card([
    dbc.CardBody([
        dbc.Row([
            dbc.Col([
                html.Label("Year Range", className="fw-bold small"),
                dcc.RangeSlider(
                    id='year-slider',
                    min=min(YEARS) if YEARS else 1980,
                    max=max(YEARS) if YEARS else 2023,
                    value=[2000, max(YEARS) if YEARS else 2023],
                    marks={y: str(y) for y in range(min(YEARS) if YEARS else 1980, (max(YEARS) if YEARS else 2023)+1, 10)},
                    step=1
                )
            ], md=6),
            dbc.Col([
                html.Label("Country", className="fw-bold small"),
                dcc.Dropdown(
                    id='country-dropdown',
                    options=[{'label': c, 'value': c} for c in COUNTRIES[:50]],
                    multi=True,
                    placeholder="All countries...",
                    className="text-dark"
                )
            ], md=6),
        ])
    ])
], className="mb-3")

# Charts
charts_row1 = dbc.Row([
    dbc.Col(dbc.Card([
        dbc.CardHeader("📈 Coverage Trend"),
        dbc.CardBody(dcc.Graph(id='coverage-trend', config={'displayModeBar': False}))
    ]), md=6),
    dbc.Col(dbc.Card([
        dbc.CardHeader("💉 Top Vaccines"),
        dbc.CardBody(dcc.Graph(id='vaccine-chart', config={'displayModeBar': False}))
    ]), md=6),
], className="mb-3")

charts_row2 = dbc.Row([
    dbc.Col(dbc.Card([
        dbc.CardHeader("🦠 Disease Cases"),
        dbc.CardBody(dcc.Graph(id='disease-trend', config={'displayModeBar': False}))
    ]), md=6),
    dbc.Col(dbc.Card([
        dbc.CardHeader("🌍 Country Ranking"),
        dbc.CardBody(dcc.Graph(id='country-chart', config={'displayModeBar': False}))
    ]), md=6),
])

# Footer
footer = html.Footer([
    html.Hr(style={"borderColor": "rgba(255,255,255,0.1)"}),
    html.P("Vaccination Data Analysis Dashboard | Data: 1980-2023 | 245 Countries", 
           className="text-center text-muted small")
], className="mt-4")

# Layout
app.layout = dbc.Container([
    header,
    create_kpi_cards(),
    filters,
    charts_row1,
    charts_row2,
    footer
], fluid=True)

# Callbacks
@app.callback(
    Output('coverage-trend', 'figure'),
    [Input('year-slider', 'value'), Input('country-dropdown', 'value')]
)
def update_coverage(years, countries):
    if 'coverage' not in DATA:
        return go.Figure()
    
    df = DATA['coverage'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    if countries:
        df = df[df['country_name'].isin(countries)]
    
    yearly = df.groupby('year')['avg_coverage'].mean().reset_index()
    
    fig = px.area(yearly, x='year', y='avg_coverage', template='plotly_dark')
    fig.update_traces(line_color='#00d4ff', fillcolor='rgba(0,212,255,0.2)')
    fig.update_layout(margin=dict(l=20, r=20, t=20, b=20), yaxis_title='Coverage %', xaxis_title='')
    return fig

@app.callback(
    Output('vaccine-chart', 'figure'),
    [Input('year-slider', 'value')]
)
def update_vaccines(years):
    if 'coverage' not in DATA:
        return go.Figure()
    
    df = DATA['coverage'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    # Group by antigen if available
    if 'antigen' in df.columns:
        vax = df.groupby('antigen')['avg_coverage'].mean().nlargest(10).reset_index()
        fig = px.bar(vax, x='avg_coverage', y='antigen', orientation='h', template='plotly_dark', color='avg_coverage', color_continuous_scale='Viridis')
    else:
        # Use country as fallback
        vax = df.groupby('country_name')['avg_coverage'].mean().nlargest(10).reset_index()
        fig = px.bar(vax, x='avg_coverage', y='country_name', orientation='h', template='plotly_dark')
    
    fig.update_layout(margin=dict(l=20, r=20, t=20, b=20), yaxis={'categoryorder': 'total ascending'}, showlegend=False, coloraxis_showscale=False)
    return fig

@app.callback(
    Output('disease-trend', 'figure'),
    [Input('year-slider', 'value')]
)
def update_disease(years):
    if 'cases' not in DATA:
        return go.Figure()
    
    df = DATA['cases'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    yearly = df.groupby('year')['cases'].sum().reset_index()
    
    fig = px.area(yearly, x='year', y='cases', template='plotly_dark')
    fig.update_traces(line_color='#ff6b6b', fillcolor='rgba(255,107,107,0.2)')
    fig.update_layout(margin=dict(l=20, r=20, t=20, b=20), yaxis_title='Cases', xaxis_title='')
    return fig

@app.callback(
    Output('country-chart', 'figure'),
    [Input('year-slider', 'value')]
)
def update_countries(years):
    if 'coverage' not in DATA:
        return go.Figure()
    
    df = DATA['coverage'].copy()
    df = df[(df['year'] >= years[0]) & (df['year'] <= years[1])]
    
    country_avg = df.groupby('country_name')['avg_coverage'].mean().nlargest(10).reset_index()
    
    fig = px.bar(country_avg, x='avg_coverage', y='country_name', orientation='h', template='plotly_dark', color='avg_coverage', color_continuous_scale='Greens')
    fig.update_layout(margin=dict(l=20, r=20, t=20, b=20), yaxis={'categoryorder': 'total ascending'}, showlegend=False, coloraxis_showscale=False)
    return fig

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8050))
    app.run(host='0.0.0.0', port=port, debug=False)
