"""
COMP 4433 Project 2 - Miguel Yepez Limon
Player Performance Dashboard Interactive Exploration (2023-24 statistics)
"""
import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# ============================================
# DATA LOADING AND PREPROCESSING
# ============================================

def load_and_preprocess_data():
    """Load NBA data and create derived metrics"""
    df = pd.read_csv('data/NBA.csv')
    
    # Clean data 
    critical_cols = ['Player', 'PTS', 'AST', 'TRB', 'STL', 'BLK', 'FG%', '3P%', 'FT%']
    existing_cols = [c for c in critical_cols if c in df.columns]
    df = df.dropna(subset=existing_cols)
    
    # Handle duplicate players
    if 'G' in df.columns:
        df = df.sort_values('G', ascending=False).drop_duplicates(subset=['Player'], keep='first')
    else:
        df = df.drop_duplicates(subset=['Player'], keep='first')
    
    # Create performance metrics
    df['Offensive_Score'] = (
        df['PTS'] * 0.35 +
        df['AST'] * 0.25 +
        df['FG%'] * 100 * 0.15 +
        df['3P%'] * 100 * 0.15 +
        df['FT%'] * 100 * 0.10
    )
    
    # Defensive Score
    if 'TOV' in df.columns:
        df['Defensive_Score'] = (
            df['TRB'] * 0.40 +
            df['STL'] * 10 * 0.30 +
            df['BLK'] * 10 * 0.30 -
            df['TOV'] * 0.10
        )
    else:
        df['Defensive_Score'] = (
            df['TRB'] * 0.50 +
            df['STL'] * 10 * 0.25 +
            df['BLK'] * 10 * 0.25
        )
    
    # Efficiency Score
    df['Efficiency'] = (df['PTS'] + df['AST'] + df['TRB'] + df['STL'] + df['BLK']) / 10
    
    # Create position categories based on stats
    def categorize_position(row):
        if row['AST'] > 5 and row['TRB'] < 6:
            return 'Guard'
        elif row['TRB'] > 7 and row['AST'] < 4:
            return 'Big'
        else:
            return 'Wing'
    
    df['Position_Group'] = df.apply(categorize_position, axis=1)
    
    return df

# Load data
print("Loading NBA data...")
df = load_and_preprocess_data()
print(f"Loaded {len(df)} players")

# Get player list for dropdown
player_options = [{'label': p, 'value': p} for p in sorted(df['Player'].unique())]

# Statistical categories for scatter plots
stat_categories = {
    'PTS': 'Points Per Game',
    'AST': 'Assists Per Game',
    'TRB': 'Rebounds Per Game',
    'STL': 'Steals Per Game',
    'BLK': 'Blocks Per Game',
    'FG%': 'Field Goal %',
    '3P%': 'Three-Point %',
    'FT%': 'Free Throw %',
    'Offensive_Score': 'Offensive Score',
    'Defensive_Score': 'Defensive Score',
    'Efficiency': 'Efficiency Score'
}

COLORS = {
    'primary': '#B5EAD7',      
    'secondary': '#FFB7B2',    
    'accent': '#C7CEEA',       
    'background': '#FFF9F9',   
    'card_bg': '#FFFFFF',      
    'text_dark': '#4A4A6A',    
    'text_light': '#8B8BAE',   
    'guard': '#FFB7B2',        
    'wing': '#B5EAD7',         
    'big': '#C7CEEA',          
    'selected': '#FF8FAB',     
    'points': '#FFB7B2',       
    'assists': '#B5EAD7',      
    'rebounds': '#C7CEEA'      
}

# ============================================
# DASH APP INITIALIZATION
# ============================================

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.FLATLY],  
    title='COMP4433: Project 2'
)
server = app.server

app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            /* Fix dropdown text visibility */
            .Select-control {
                background-color: #FFFFFF !important;
                border: 2px solid #FFB7B2 !important;
                border-radius: 10px !important;
            }
            .Select-value-label {
                color: #4A4A6A !important;
                font-weight: 500 !important;
            }
            .Select-placeholder {
                color: #8B8BAE !important;
            }
            .Select-menu-outer {
                background-color: #FFFFFF !important;
                border: 1px solid #FFB7B2 !important;
                border-radius: 10px !important;
            }
            .VirtualizedSelectOption {
                color: #4A4A6A !important;
                background-color: #FFFFFF !important;
            }
            .VirtualizedSelectOption:hover {
                background-color: #FFB7B2 !important;
                color: #4A4A6A !important;
            }
            .VirtualizedSelectFocusedOption {
                background-color: #B5EAD7 !important;
                color: #4A4A6A !important;
            }
            .Select-arrow {
                border-color: #FFB7B2 transparent transparent !important;
            }
            .is-open .Select-arrow {
                border-color: transparent transparent #FFB7B2 !important;
            }
            /* Radio items styling */
            .radio-item {
                display: inline-block;
                margin-right: 20px;
                padding: 8px 15px;
                background-color: #FFFFFF;
                border-radius: 20px;
                border: 1px solid #FFB7B2;
            }
            .radio-item input {
                margin-right: 5px;
            }
            /* Slider styling */
            .rc-slider-track {
                background-color: #FFB7B2 !important;
            }
            .rc-slider-handle {
                border-color: #FFB7B2 !important;
                background-color: #FFB7B2 !important;
            }
            .rc-slider-dot-active {
                border-color: #FFB7B2 !important;
            }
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
# ============================================
# APP LAYOUT
# ============================================

app.layout = dbc.Container([
    # Header Section
    html.Div([
        html.H1("COMP4433: Project 2", 
                className="text-center mb-2",
                style={'color': COLORS['text_dark'], 'font-weight': 'bold', 'font-size': '2.5rem'}),
        html.P("Interactive Exploration of NBA 2023-24 player statistics",
               className="text-center mb-4",
               style={'color': COLORS['text_light'], 'font-size': '1.1rem'}),
    ], style={'background': f'linear-gradient(135deg, {COLORS["primary"]} 0%, {COLORS["secondary"]} 100%)', 
              'padding': '2rem', 'borderRadius': '20px', 'marginBottom': '2rem'}),
    
    # Instructions
    html.Div([
        html.H5("How to Use This Dashboard", className="mb-2", 
                style={'color': COLORS['text_dark'], 'font-weight': 'bold'}),
        html.P([
            html.Strong("1. Player Selector", style={'color': COLORS['text_dark']}), 
            " - Choose up to 5 players to compare their stats.",
            html.Br(),
            html.Strong("2. Stat Selectors", style={'color': COLORS['text_dark']}), 
            " - Choose X and Y axes for the scatter plot.",
            html.Br(),
            html.Strong("3. Category Filter", style={'color': COLORS['text_dark']}), 
            " - Filter players by position type.",
            html.Br(),
            html.Strong("4. Top N Players", style={'color': COLORS['text_dark']}), 
            " - Adjust to see more/fewer top performers."
        ], style={'color': COLORS['text_light'], 'margin-bottom': '0'}),
    ], style={'backgroundColor': COLORS['card_bg'], 'borderLeft': f'4px solid {COLORS["secondary"]}', 
              'padding': '1rem', 'marginBottom': '1.5rem', 'borderRadius': '12px', 
              'boxShadow': '0 2px 4px rgba(0,0,0,0.05)'}),
    
    # Row 1: Controls
    dbc.Row([
        # Column 1: Player Selection (Dropdown)
        dbc.Col([
            html.Label("Select Players to Compare (max 5):", 
                      style={'font-weight': 'bold', 'margin-bottom': '0.5rem', 'color': COLORS['text_dark']}),
            dcc.Dropdown(
                id='player-dropdown',
                options=player_options,
                multi=True,
                placeholder="Search and select players...",
                style={'borderRadius': '10px'}
            ),
            html.Small("Select up to 5 players to compare their stats", 
                      style={'color': COLORS['text_dark'], 'display': 'block', 'margin-top': '0.3rem'})
        ], width=6),
        
        # Column 2: Position Filter (Radio Items)
        dbc.Col([
            html.Label("Filter by Position Type:", 
                      style={'font-weight': 'bold', 'margin-bottom': '0.5rem', 'color': COLORS['text_dark']}),
            dcc.RadioItems(
                id='position-filter',
                options=[
                    {'label': ' All Players', 'value': 'All'},
                    {'label': ' Guards', 'value': 'Guard'},
                    {'label': ' Wings', 'value': 'Wing'},
                    {'label': ' Bigs', 'value': 'Big'}
                ],
                value='All',
                inline=True,
                style={'color': COLORS['text_dark']}
            )
        ], width=6),
    ], className="mb-4"),
    
    # Row 2: Stat Selectors
    dbc.Row([
        dbc.Col([
            html.Label("X-Axis Statistic:", 
                      style={'font-weight': 'bold', 'margin-bottom': '0.5rem', 'color': COLORS['text_dark']}),
            dcc.Dropdown(
                id='x-axis-selector',
                options=[{'label': v, 'value': k} for k, v in stat_categories.items()],
                value='PTS',
                clearable=False,
                style={'borderRadius': '10px'}
            )
        ], width=5),
        
        dbc.Col([
            html.Label("Y-Axis Statistic:", 
                      style={'font-weight': 'bold', 'margin-bottom': '0.5rem', 'color': COLORS['text_dark']}),
            dcc.Dropdown(
                id='y-axis-selector',
                options=[{'label': v, 'value': k} for k, v in stat_categories.items()],
                value='AST',
                clearable=False,
                style={'borderRadius': '10px'}
            )
        ], width=5),
        
        dbc.Col([
            html.Label("Top N Players:", 
                      style={'font-weight': 'bold', 'margin-bottom': '0.5rem', 'color': COLORS['text_dark']}),
            dcc.Slider(
                id='top-n-slider',
                min=5,
                max=50,
                step=5,
                value=20,
                marks={i: str(i) for i in range(5, 51, 5)},
                tooltip={"placement": "bottom", "always_visible": True}
            )
        ], width=2),
    ], className="mb-4"),
    
    # Row 3: Main Scatter Plot
    dbc.Row([
        dbc.Col([
            html.Div([
                dcc.Graph(id='scatter-plot', config={'displayModeBar': True})
            ], style={'backgroundColor': COLORS['card_bg'], 'borderRadius': '15px', 
                      'padding': '1rem', 'boxShadow': '0 4px 6px rgba(0,0,0,0.05)'})
        ], width=12)
    ], className="mb-4"),
    
    # Row 4: Player Comparison Bar Chart
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H4("Player Performance Comparison", 
                       className="text-center mb-3",
                       style={'color': COLORS['text_dark'], 'font-weight': 'bold'}),
                dcc.Graph(id='comparison-bar-chart')
            ], style={'backgroundColor': COLORS['card_bg'], 'borderRadius': '15px', 
                      'padding': '1rem', 'boxShadow': '0 4px 6px rgba(0,0,0,0.05)'})
        ], width=12)
    ], className="mb-4"),
    
    # Row 5: Top Performers
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H4("Top Performers by Category", 
                       className="text-center mb-3",
                       style={'color': COLORS['text_dark'], 'font-weight': 'bold'}),
                dcc.Graph(id='top-performers-chart')
            ], style={'backgroundColor': COLORS['card_bg'], 'borderRadius': '15px', 
                      'padding': '1rem', 'boxShadow': '0 4px 6px rgba(0,0,0,0.05)'})
        ], width=12)
    ], className="mb-4"),
    
    # Footer
    html.Hr(style={'backgroundColor': COLORS['primary'], 'height': '2px'}),
    html.Footer([
        html.P("University of Denver | Miguel Yepez Limon",
               className="text-center",
               style={'color': COLORS['text_light'], 'font-size': '0.8rem'}),
        html.P("Data Source: Basketball-Reference.com | NBA 2023-24 Season",
               className="text-center",
               style={'color': COLORS['text_light'], 'font-size': '0.8rem'}),
        html.P("COMP 4433 Data Visualization | Project 2",
               className="text-center",
               style={'color': COLORS['text_light'], 'font-size': '0.8rem'})
    ])
], fluid=True, style={'backgroundColor': COLORS['background'], 'minHeight': '100vh', 'padding': '2rem'})


# ============================================
# CALLBACKS FOR INTERACTIVITY
# ============================================

@app.callback(
    [Output('scatter-plot', 'figure'),
     Output('comparison-bar-chart', 'figure'),
     Output('top-performers-chart', 'figure')],
    [Input('player-dropdown', 'value'),
     Input('x-axis-selector', 'value'),
     Input('y-axis-selector', 'value'),
     Input('position-filter', 'value'),
     Input('top-n-slider', 'value')]
)
def update_all_visualizations(selected_players, x_axis, y_axis, position_filter, top_n):
    
    # Filter data by position
    if position_filter == 'All':
        plot_df = df.copy()
    else:
        plot_df = df[df['Position_Group'] == position_filter].copy()
    
    if len(plot_df) == 0:
        empty_fig = go.Figure()
        empty_fig.update_layout(
            title="No data available for this filter",
            plot_bgcolor='white',
            paper_bgcolor='white'
        )
        return empty_fig, empty_fig, empty_fig
    
    # Get top N players for the scatter plot
    if x_axis in plot_df.columns and y_axis in plot_df.columns:
        plot_df['Combined'] = plot_df[x_axis] + plot_df[y_axis]
        top_players = plot_df.nlargest(min(top_n, len(plot_df)), 'Combined')
    else:
        top_players = plot_df.head(min(top_n, len(plot_df)))
    
    scatter_fig = go.Figure()
    
    if x_axis in plot_df.columns and y_axis in plot_df.columns:
        scatter_fig.add_trace(go.Scatter(
            x=plot_df[x_axis],
            y=plot_df[y_axis],
            mode='markers',
            marker=dict(size=8, color='#E8E8EE', opacity=0.6),
            name='All Players',
            hoverinfo='none'
        ))
        
        position_colors = {'Guard': COLORS['guard'], 'Wing': COLORS['wing'], 'Big': COLORS['big']}
        scatter_fig.add_trace(go.Scatter(
            x=top_players[x_axis],
            y=top_players[y_axis],
            mode='markers+text',
            marker=dict(
                size=15,
                color=[position_colors.get(p, COLORS['accent']) for p in top_players['Position_Group']],
                line=dict(width=2, color='white')
            ),
            text=top_players['Player'],
            textposition='top center',
            textfont=dict(size=10, color=COLORS['text_dark']),
            name=f'Top {top_n} Players',
            hovertemplate=(
                "<b>%{text}</b><br>" +
                f"{stat_categories.get(x_axis, x_axis)}: %{{x:.1f}}<br>" +
                f"{stat_categories.get(y_axis, y_axis)}: %{{y:.1f}}<br>" +
                "<extra></extra>"
            )
        ))
        
        if selected_players:
            selected_df = plot_df[plot_df['Player'].isin(selected_players)]
            if len(selected_df) > 0:
                scatter_fig.add_trace(go.Scatter(
                    x=selected_df[x_axis],
                    y=selected_df[y_axis],
                    mode='markers+text',
                    marker=dict(size=22, color=COLORS['selected'], symbol='star', 
                                line=dict(width=2, color='white')),
                    text=selected_df['Player'],
                    textposition='top center',
                    textfont=dict(size=11, color=COLORS['selected']),
                    name='Selected Players',
                    hovertemplate="<b>%{text}</b><br>"
                ))
    
    scatter_fig.update_layout(
        title=dict(
            text=f"Player Performance: {stat_categories.get(x_axis, x_axis)} vs {stat_categories.get(y_axis, y_axis)}",
            font=dict(size=16, color=COLORS['text_dark']),
            x=0.5
        ),
        xaxis=dict(title=stat_categories.get(x_axis, x_axis), gridcolor='#F0F0F5', color=COLORS['text_dark']),
        yaxis=dict(title=stat_categories.get(y_axis, y_axis), gridcolor='#F0F0F5', color=COLORS['text_dark']),
        plot_bgcolor='white',
        paper_bgcolor='white',
        hovermode='closest',
        legend=dict(font=dict(color=COLORS['text_dark'])),
        margin=dict(l=60, r=60, t=80, b=60)
    )
    
    # ========================================
    # BAR CHART 
    # ========================================
    if selected_players:
        compare_df = df[df['Player'].isin(selected_players)].copy()
        if len(compare_df) > 0:
            compare_df_melted = compare_df.melt(
                id_vars=['Player'],
                value_vars=['PTS', 'AST', 'TRB', 'STL', 'BLK'],
                var_name='Statistic',
                value_name='Value'
            )
            
            stat_labels = {'PTS': 'Points', 'AST': 'Assists', 'TRB': 'Rebounds', 'STL': 'Steals', 'BLK': 'Blocks'}
            compare_df_melted['Statistic'] = compare_df_melted['Statistic'].map(stat_labels)
            
            bar_fig = px.bar(
                compare_df_melted,
                x='Player',
                y='Value',
                color='Statistic',
                barmode='group',
                title="Selected Players: Statistical Comparison",
                color_discrete_sequence=[COLORS['points'], COLORS['assists'], COLORS['rebounds'], COLORS['secondary'], COLORS['primary']]
            )
        else:
            bar_fig = go.Figure()
            bar_fig.update_layout(title="No players selected")
    else:
        top10 = df.nlargest(min(10, len(df)), 'Efficiency')
        top10_melted = top10.melt(
            id_vars=['Player'],
            value_vars=['PTS', 'AST', 'TRB'],
            var_name='Statistic',
            value_name='Value'
        )
        stat_labels = {'PTS': 'Points', 'AST': 'Assists', 'TRB': 'Rebounds'}
        top10_melted['Statistic'] = top10_melted['Statistic'].map(stat_labels)
        
        bar_fig = px.bar(
            top10_melted,
            x='Player',
            y='Value',
            color='Statistic',
            barmode='group',
            title="Top 10 Players by Efficiency",
            color_discrete_sequence=[COLORS['points'], COLORS['assists'], COLORS['rebounds']]
        )
    
    bar_fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        title_font=dict(color=COLORS['text_dark']),
        xaxis=dict(title='Player', tickangle=45, color=COLORS['text_dark']),
        yaxis=dict(title='Value', color=COLORS['text_dark']),
        legend=dict(font=dict(color=COLORS['text_dark'])),
        margin=dict(l=60, r=60, t=80, b=100)
    )
    
    # ========================================
    # TOP PERFORMERS HORIZONTAL BAR CHART 
    # ========================================
    top_scorers = df.nlargest(10, 'PTS')[['Player', 'PTS']]
    top_scorers['Category'] = 'Points'
    top_scorers = top_scorers.rename(columns={'PTS': 'Value'})
    
    top_assists = df.nlargest(10, 'AST')[['Player', 'AST']]
    top_assists['Category'] = 'Assists'
    top_assists = top_assists.rename(columns={'AST': 'Value'})
    
    top_rebounds = df.nlargest(10, 'TRB')[['Player', 'TRB']]
    top_rebounds['Category'] = 'Rebounds'
    top_rebounds = top_rebounds.rename(columns={'TRB': 'Value'})
    
    top_performers = pd.concat([top_scorers, top_assists, top_rebounds])
    
    top_fig = px.bar(
        top_performers,
        x='Value',
        y='Player',
        color='Category',
        orientation='h',
        title="Top 10 Players by Category",
        color_discrete_sequence=[COLORS['points'], COLORS['assists'], COLORS['rebounds']]
    )
    top_fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        title_font=dict(color=COLORS['text_dark']),
        xaxis=dict(title='Value', color=COLORS['text_dark']),
        yaxis=dict(title='Player', color=COLORS['text_dark']),
        legend=dict(font=dict(color=COLORS['text_dark'])),
        margin=dict(l=60, r=60, t=80, b=60),
        height=500
    )
    
    return scatter_fig, bar_fig, top_fig


# ============================================
# RUN THE APP
# ============================================

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=8050)