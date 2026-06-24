import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from plotly.subplots import make_subplots

def get_color_palette():
    """
    Returns a list of curated, vibrant neon hex colors suitable for a premium dark mode dashboard.
    """
    return [
        '#FF2A6D',  # Vibrant Pink/Neon Red
        '#05D9E8',  # Neon Cyan
        '#01F9C6',  # Bright Mint/Teal
        '#F5A623',  # Honey/Warm Orange
        '#D53F8C',  # Magenta/Purple-Pink
        '#38B2AC',  # Soft Teal
        '#E53E3E',  # Red
        '#4299E1',  # Bright Blue
        '#48BB78'   # Vibrant Green
    ]

def plot_time_series(df, metric, metric_name, countries, show_rolling=True, rolling_window=7, show_peaks=True, peak_df=None):
    """
    Creates a multi-country time-series line plot with optional rolling average overlay and peak indicators.
    
    Parameters:
        df (pd.DataFrame): COVID-19 dataset.
        metric (str): Column name of the metric to plot.
        metric_name (str): Label of the metric.
        countries (list): List of country names to display.
        show_rolling (bool): Whether to overlay rolling averages.
        rolling_window (int): The window size for rolling averages.
        show_peaks (bool): Whether to plot peak indicator markers.
        peak_df (pd.DataFrame): DataFrame containing detected peaks.
    """
    fig = go.Figure()
    colors = get_color_palette()
    
    for i, country in enumerate(countries):
        country_df = df[df['location'] == country].sort_values('date')
        if country_df.empty:
            continue
            
        color = colors[i % len(colors)]
        dates = country_df['date']
        raw_values = country_df[metric]
        
        # Calculate rolling average
        rolling_values = raw_values.rolling(window=rolling_window, min_periods=1).mean()
        
        if show_rolling:
            # Add thin, low-opacity line for raw daily fluctuations
            fig.add_trace(go.Scatter(
                x=dates,
                y=raw_values,
                mode='lines',
                name=f"{country} (Raw)",
                line=dict(color=color, width=1.0),
                opacity=0.35,
                showlegend=False,
                hovertemplate=f"<b>{country} (Raw)</b><br>Date: %{{x}}<br>Value: %{{y:,.2f}}<extra></extra>"
            ))
            # Add thicker, dashed line for rolling averages
            fig.add_trace(go.Scatter(
                x=dates,
                y=rolling_values,
                mode='lines',
                name=f"{country} ({rolling_window}d Avg)",
                line=dict(color=color, width=2.5, dash='dash'),
                hovertemplate=f"<b>{country} ({rolling_window}d Avg)</b><br>Date: %{{x}}<br>Value: %{{y:,.2f}}<extra></extra>"
            ))
        else:
            # Just add raw daily series as solid line
            fig.add_trace(go.Scatter(
                x=dates,
                y=raw_values,
                mode='lines',
                name=country,
                line=dict(color=color, width=2.0),
                hovertemplate=f"<b>{country}</b><br>Date: %{{x}}<br>Value: %{{y:,.2f}}<extra></extra>"
            ))
            
        # Add peak markers if enabled
        if show_peaks and peak_df is not None and not peak_df.empty:
            country_peaks = peak_df[peak_df['location'] == country]
            if not country_peaks.empty:
                fig.add_trace(go.Scatter(
                    x=country_peaks['date'],
                    y=country_peaks['peak_value'],
                    mode='markers',
                    name=f"{country} Peaks",
                    marker=dict(
                        symbol='star',
                        size=12,
                        color='#FF3E3E',
                        line=dict(color='#FFFFFF', width=1.5)
                    ),
                    hovertemplate="<b>%{x}</b><br>Peak: %{y:,.2f}<br>Wave Number: %{text}<extra></extra>",
                    text=country_peaks['wave_number'],
                    showlegend=False
                ))
                
    fig.update_layout(
        template="plotly_dark",
        title=dict(
            text=f"{metric_name} Trends Over Time",
            font=dict(size=18, family="Inter")
        ),
        xaxis=dict(
            title="Date",
            showgrid=True,
            gridcolor="rgba(255,255,255,0.08)",
            rangeselector=dict(
                buttons=list([
                    dict(count=1, label="1M", step="month", stepmode="backward"),
                    dict(count=3, label="3M", step="month", stepmode="backward"),
                    dict(count=6, label="6M", step="month", stepmode="backward"),
                    dict(count=1, label="1Y", step="year", stepmode="backward"),
                    dict(step="all", label="All")
                ]),
                x=1.0,
                y=1.12,
                xanchor="right",
                yanchor="bottom",
                bgcolor="rgba(30, 30, 30, 0.8)",
                activecolor="rgba(100, 100, 255, 0.4)",
                font=dict(color="#FFFFFF", size=11)
            ),
            rangeslider=dict(visible=True)
        ),
        yaxis=dict(
            title=metric_name,
            showgrid=True,
            gridcolor="rgba(255,255,255,0.08)"
        ),
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=80, b=80),
        transition=dict(
            duration=500,
            easing="cubic-in-out"
        ),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.35,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)"
        )
    )
    return fig

def plot_animated_map(df, metric, metric_name):
    """
    Creates an animated choropleth world map displaying monthly snapshots of the selected metric.
    
    Parameters:
        df (pd.DataFrame): COVID-19 dataset.
        metric (str): Column name of the metric to plot.
        metric_name (str): Label of the metric.
    """
    df_map = df.copy()
    
    # Resample data by month for smooth animation and high performance
    df_map['Month'] = df_map['date'].dt.strftime('%Y-%m')
    
    # Aggregation mapping: cumulative metrics take the 'last' entry, daily metrics take 'mean'
    agg_dict = {}
    for col in ['total_cases', 'total_deaths', 'total_vaccinations', 
                'people_vaccinated', 'people_fully_vaccinated', 
                'cases_per_million', 'deaths_per_million', 'vaccination_rate']:
        if col in df_map.columns:
            agg_dict[col] = 'last'
    for col in ['new_cases', 'new_deaths', 'new_vaccinations']:
        if col in df_map.columns:
            agg_dict[col] = 'mean'
            
    df_map = df_map.groupby(['iso_code', 'location', 'Month']).agg(agg_dict).reset_index()
    df_map = df_map.sort_values('Month')
    
    # Dynamic color scale based on metric category
    if 'vaccin' in metric.lower():
        colorscale = 'Blues'
    elif 'death' in metric.lower():
        colorscale = 'Oranges'
    else:
        colorscale = 'Reds'
        
    fig = px.choropleth(
        df_map,
        locations="iso_code",
        color=metric,
        hover_name="location",
        animation_frame="Month",
        color_continuous_scale=colorscale,
        labels={metric: metric_name}
    )
    
    fig.update_layout(
        template="plotly_dark",
        title=dict(
            text=f"Global Spread of {metric_name} (Monthly Snapshots)",
            font=dict(size=18, family="Inter")
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_colorbar=dict(
            title=dict(text=metric_name, font=dict(size=11)),
            thickness=15,
            len=0.7,
            yanchor="middle",
            y=0.5
        ),
        geo=dict(
            showframe=False,
            showcoastlines=True,
            coastlinecolor="rgba(255,255,255,0.2)",
            projection_type="natural earth",
            bgcolor="rgba(0,0,0,0)",
            lakecolor="rgba(0,0,0,0)",
            landcolor="#1F1F1F",
            showcountries=True,
            countrycolor="rgba(255,255,255,0.08)"
        ),
        margin=dict(l=0, r=0, t=50, b=0)
    )
    
    # Polish animation play speed
    if hasattr(fig, 'layout') and hasattr(fig.layout, 'updatemenus') and len(fig.layout.updatemenus) > 0:
        fig.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 500
        fig.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = 250
        
    return fig

def plot_country_deep_dive(country_df, country_name, peak_df=None):
    """
    Generates a 4-panel subplot detailing a country's pandemic trends:
    Panel 1: Daily New Cases + 7d rolling average
    Panel 2: Daily New Deaths + 7d rolling average
    Panel 3: Daily New Vaccinations
    Panel 4: Vaccination Rate % over time
    Additionally, wave intervals between detected peaks are shaded.
    """
    country_df = country_df.sort_values('date').reset_index(drop=True)
    dates = country_df['date']
    
    # Subplots setup (2x2 grid)
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Daily New Cases & 7d Avg", 
            "Daily New Deaths & 7d Avg", 
            "Daily New Vaccinations", 
            "Vaccination Rate (%)"
        ),
        vertical_spacing=0.15,
        horizontal_spacing=0.1
    )
    
    # --- Row 1, Col 1: New Cases ---
    fig.add_trace(
        go.Bar(
            x=dates,
            y=country_df['new_cases'],
            name="Daily New Cases",
            marker_color="rgba(255, 42, 109, 0.35)",
            showlegend=False,
            hovertemplate="<b>Daily New Cases</b><br>Date: %{x}<br>Cases: %{y:,.0f}<extra></extra>"
        ),
        row=1, col=1
    )
    rolling_cases = country_df['new_cases'].rolling(window=7, min_periods=1).mean()
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=rolling_cases,
            name="7d Avg",
            line=dict(color="#FF2A6D", width=2.2),
            showlegend=False,
            hovertemplate="<b>7d Avg Cases</b><br>Date: %{x}<br>Cases: %{y:,.1f}<extra></extra>"
        ),
        row=1, col=1
    )
    
    # --- Row 1, Col 2: New Deaths ---
    fig.add_trace(
        go.Bar(
            x=dates,
            y=country_df['new_deaths'],
            name="Daily New Deaths",
            marker_color="rgba(245, 166, 35, 0.35)",
            showlegend=False,
            hovertemplate="<b>Daily New Deaths</b><br>Date: %{x}<br>Deaths: %{y:,.0f}<extra></extra>"
        ),
        row=1, col=2
    )
    rolling_deaths = country_df['new_deaths'].rolling(window=7, min_periods=1).mean()
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=rolling_deaths,
            name="7d Avg",
            line=dict(color="#F5A623", width=2.2),
            showlegend=False,
            hovertemplate="<b>7d Avg Deaths</b><br>Date: %{x}<br>Deaths: %{y:,.1f}<extra></extra>"
        ),
        row=1, col=2
    )
    
    # --- Row 2, Col 1: Daily New Vaccinations ---
    fig.add_trace(
        go.Bar(
            x=dates,
            y=country_df['new_vaccinations'],
            name="Daily Vaccinations",
            marker_color="rgba(5, 217, 232, 0.4)",
            showlegend=False,
            hovertemplate="<b>Daily Vaccinations</b><br>Date: %{x}<br>Doses: %{y:,.0f}<extra></extra>"
        ),
        row=2, col=1
    )
    
    # --- Row 2, Col 2: Vaccination Rate (%) ---
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=country_df['vaccination_rate'],
            name="Vaccination Rate",
            line=dict(color="#01F9C6", width=2.5),
            showlegend=False,
            hovertemplate="<b>Vaccination Rate</b><br>Date: %{x}<br>Rate: %{y:.2f}%<extra></extra>"
        ),
        row=2, col=2
    )
    
    # --- Wave Shading (between detected peak dates for Cases) ---
    if peak_df is not None and not peak_df.empty:
        country_peaks = peak_df[peak_df['location'] == country_name].sort_values('date')
        peak_dates = country_peaks['date'].tolist()
        
        # Shade intervals between consecutive peaks
        for i in range(len(peak_dates) - 1):
            fillcolor = "rgba(255, 42, 109, 0.06)" if i % 2 == 0 else "rgba(5, 217, 232, 0.04)"
            
            for row in [1, 2]:
                for col in [1, 2]:
                    fig.add_vrect(
                        x0=peak_dates[i],
                        x1=peak_dates[i+1],
                        fillcolor=fillcolor,
                        layer="below",
                        line_width=0,
                        row=row, col=col
                    )
                    
    fig.update_layout(
        template="plotly_dark",
        title=dict(
            text=f"Country Analysis Dashboard: {country_name}",
            font=dict(size=18, family="Inter")
        ),
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=80, b=20),
        height=650
    )
    
    fig.update_xaxes(showgrid=True, gridcolor="rgba(255,255,255,0.06)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(255,255,255,0.06)")
    
    return fig

def plot_comparison_bar(df, metric, metric_name, selected_date):
    """
    Creates a horizontal bar chart of the top 10 countries by the selected metric
    on a given end date. Uses a continuous gradient color scale.
    """
    df_date = df[df['date'] == pd.to_datetime(selected_date)]
    
    # If no data exists on the exact date, use the closest date before/on that date
    if df_date.empty:
        earlier_dates = df[df['date'] <= pd.to_datetime(selected_date)]
        if not earlier_dates.empty:
            closest_date = earlier_dates['date'].max()
            df_date = df[df['date'] == closest_date]
            
    if df_date.empty:
        return None
        
    top_10 = df_date.nlargest(10, metric).sort_values(by=metric, ascending=True)
    
    if 'vaccin' in metric.lower():
        colorscale = px.colors.sequential.Blues
    elif 'death' in metric.lower():
        colorscale = px.colors.sequential.Oranges
    else:
        colorscale = px.colors.sequential.Reds
        
    actual_date_str = df_date['date'].dt.strftime('%Y-%m-%d').iloc[0]
    
    fig = px.bar(
        top_10,
        x=metric,
        y="location",
        orientation="h",
        color=metric,
        color_continuous_scale=colorscale,
        text=metric,
        labels={metric: metric_name, "location": "Country"},
        title=f"Top 10 Countries by {metric_name} (As of {actual_date_str})"
    )
    
    fig.update_traces(
        texttemplate='%{text:,.0f}' if top_10[metric].max() > 100 else '%{text:,.2f}%',
        textposition='outside',
        cliponaxis=False
    )
    
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(255,255,255,0.08)",
            title=metric_name
        ),
        yaxis=dict(title=""),
        coloraxis_showscale=False,
        margin=dict(l=20, r=50, t=50, b=20),
        height=400,
        transition=dict(
            duration=500,
            easing="cubic-in-out"
        )
    )
    
    return fig
