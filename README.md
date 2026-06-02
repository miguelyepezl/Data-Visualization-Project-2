# NBA Player Performance Dashboard

## COMP 4433 Project 2 - Interactive Data Visualization

### Overview

This interactive Dash application provides comprehensive analysis of NBA player statistics for the 2023-24 season. Users can explore player performance through multiple interactive visualizations, compare players, and identify top performers across various statistical categories.

### Features

- **Interactive Player Selection**: Select up to 5 players for direct comparison
- **Dynamic Scatter Plots**: Explore relationships between any two statistical categories
- **Position Filtering**: Filter players by style (Guards, Wings, Bigs)
- **Customizable Display**: Adjust the number of top players shown
- **Player Comparison Charts**: Side-by-side bar charts for selected players
- **Top Performers Analysis**: See leaders in points, assists, and rebounds
- **Summary Statistics**: Real-time averages for filtered datasets

### Interactive Components (Dash Core Components)

1. **Dropdown (dcc.Dropdown)** - Player selection with multi-select capability
2. **Radio Items (dcc.RadioItems)** - Position type filter
3. **Slider (dcc.Slider)** - Control number of top players displayed
4. **Dropdown (dcc.Dropdown)** - X-axis statistic selector
5. **Dropdown (dcc.Dropdown)** - Y-axis statistic selector

### Plot Types (Plotly)

1. **Scatter Plot** - Relationship between two statistics with player highlighting
2. **Bar Chart** - Player comparison and top performers visualization
3. **Horizontal Bar Chart** - Top 10 players by category

### Installation

1. Clone the repository:
```bash
git clone https://github.com/miguelyepezl/Data-Visualization-Project-2.git 
cd nba-dashboard
pip install -r requirements.txt
python app.py