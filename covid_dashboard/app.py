import streamlit as st
import pandas as pd
import numpy as np
import datetime
import time

# Set wide layout and page icon
st.set_page_config(layout="wide", page_icon="🦠", page_title="COVID-19 Global Trends Analyzer")

# Import custom modules
from data_loader import load_data
import analytics
import visualizations

# Inject custom CSS for premium design
st.markdown("""
<style>
    /* Global Styles */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Space+Grotesk:wght@400;600;700&display=swap');
    
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Outfit', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    /* Main container padding adjustments */
    div.block-container {
        padding-top: 5rem !important;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-image: linear-gradient(180deg, #131722 0%, #0c0e14 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: #121620;
        padding: 6px;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        color: #A0AEC0;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.2s ease-in-out;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #FFFFFF;
        background-color: rgba(255, 255, 255, 0.03);
    }
    
    .stTabs [aria-selected="true"] {
        background-image: linear-gradient(90deg, #FF2A6D 0%, #9B00E8 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(255, 42, 109, 0.25);
    }
    
    /* Progress bar gradient */
    .stProgress > div > div > div > div {
        background-image: linear-gradient(90deg, #05D9E8 0%, #01F9C6 100%) !important;
    }
    
    /* Expanders styling */
    .streamlit-expanderHeader {
        background-color: #161a24 !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 8px !important;
        margin-bottom: 5px;
    }
    
    /* KPI Grid Custom CSS */
    .kpi-grid {
        display: flex;
        flex-direction: column;
        gap: 12px;
        margin-bottom: 25px;
        width: 100%;
    }
    
    .kpi-row {
        display: grid;
        grid-template-columns: minmax(130px, 1.2fr) repeat(4, 1fr);
        gap: 16px;
        align-items: center;
        background-color: #161a24;
        border: 1px solid rgba(255, 255, 255, 0.05);
        padding: 12px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
        transition: all 0.25s ease-in-out;
    }
    
    .kpi-row:hover {
        transform: translateY(-2px);
        border-color: #FF2A6D;
        box-shadow: 0 6px 20px rgba(255, 42, 109, 0.12);
    }
    
    .kpi-country-cell {
        font-size: 16px;
        font-weight: 700;
        color: #FFFFFF;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        min-width: 130px;
    }
    
    .kpi-metric-card {
        display: flex;
        flex-direction: column;
    }
    
    .kpi-metric-label {
        font-size: 11px;
        color: #718096;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 3px;
        white-space: nowrap;
    }
    
    .kpi-metric-value {
        font-size: 18px;
        font-weight: 700;
        color: #FFFFFF;
        white-space: nowrap;
    }
    
    /* Header branding title */
    header[data-testid="stHeader"]::before {
        content: "🦠 COVID-19 Global Trends Analyzer";
        position: absolute;
        left: 2rem;
        top: 50%;
        transform: translateY(-50%);
        color: #FF2A6D;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 20px;
        letter-spacing: -0.5px;
    }
</style>
""", unsafe_allow_html=True)

# Caching function for loading data
@st.cache_data(show_spinner=False)
def get_cached_data():
    return load_data()

# 1. Loading data with spinner on initial load
with st.spinner("🦠 Loading data from Our World in Data..."):
    df, countries_list = get_cached_data()

# 2. Sidebar Controls
st.sidebar.markdown("<h2 style='text-align: center; color: #FF2A6D; font-size: 22px;'>🦠 COVID-19 Global Trends Analyzer</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='text-align: center; color: #888;'>Interactive Analytics & Modeling Dashboard</p>", unsafe_allow_html=True)
st.sidebar.markdown("---")

# Select Countries
default_selection = ["United States", "India", "Brazil", "United Kingdom", "Pakistan"]
default_selection = [c for c in default_selection if c in countries_list]
selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=countries_list,
    default=default_selection
)

# Date range selector
min_date = df['date'].min().date()
max_date = df['date'].max().date()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Check and parse date range input
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

start_ts = pd.to_datetime(start_date)
end_ts = pd.to_datetime(end_date)

# Metric Selector
metric_map = {
    "Daily New Cases": "new_cases",
    "Total Cases": "total_cases",
    "Daily New Deaths": "new_deaths",
    "Total Deaths": "total_deaths",
    "Daily Vaccinations": "new_vaccinations",
    "Total Vaccinations": "total_vaccinations",
    "Cases per Million": "cases_per_million",
    "Deaths per Million": "deaths_per_million",
    "Vaccination Rate (%)": "vaccination_rate"
}
metric_choice = st.sidebar.selectbox("Metric Selector", options=list(metric_map.keys()), index=0)
metric_column = metric_map[metric_choice]

# Toggles
show_rolling = st.sidebar.toggle("Show 7-Day Rolling Average", value=True)
show_peaks = st.sidebar.toggle("Highlight Peaks & Anomalies", value=True)

# Rolling window slider
rolling_window = st.sidebar.select_slider(
    "Rolling Window",
    options=[3, 7, 14, 30],
    value=7
)

# Filter Master DataFrame
filtered_df = df[
    (df['location'].isin(selected_countries)) &
    (df['date'] >= start_ts) &
    (df['date'] <= end_ts)
]

# Ensure countries are selected
if not selected_countries:
    st.warning("⚠️ Please select at least one country from the sidebar to visualize trends.")
    st.stop()

# Toast notifications on filter change
curr_dates = (start_date, end_date)
if 'prev_countries' not in st.session_state:
    st.session_state.prev_countries = selected_countries
    st.session_state.prev_metric = metric_choice
    st.session_state.prev_dates = curr_dates
else:
    if (st.session_state.prev_countries != selected_countries or 
        st.session_state.prev_metric != metric_choice or 
        st.session_state.prev_dates != curr_dates):
        st.session_state.prev_countries = selected_countries
        st.session_state.prev_metric = metric_choice
        st.session_state.prev_dates = curr_dates
        st.toast(f"Filters updated: {metric_choice} for {len(selected_countries)} countries.", icon="✅")

# 3. Running computations with progress bar
# Progress simulation for computing analytics (looks highly premium)
progress_placeholder = st.empty()
with progress_placeholder.container():
    progress_text = "Running anomaly detection and modeling..."
    my_bar = st.progress(0, text=progress_text)
    # Perform calculations in background while updating progress
    # Filter dataset for analysis (we do this globally so it's ready for all tabs)
    all_peaks_df = analytics.detect_peaks(df, metric_column, rolling_window)
    my_bar.progress(35, text="Detecting waves and peaks...")
    
    all_anomalies_df = analytics.detect_anomalies(df, metric_column)
    my_bar.progress(70, text="Flagging Z-score outliers...")
    
    current_trends = analytics.classify_trends(df, metric_column, selected_countries)
    my_bar.progress(100, text="Trend classification completed.")
    time.sleep(0.3)

progress_placeholder.empty()

# Filter analytics for selected date range and countries
peaks_filtered = all_peaks_df[
    (all_peaks_df['location'].isin(selected_countries)) &
    (all_peaks_df['date'] >= start_ts) &
    (all_peaks_df['date'] <= end_ts)
] if not all_peaks_df.empty else pd.DataFrame(columns=['location', 'date', 'peak_value', 'wave_number'])

anomalies_filtered = all_anomalies_df[
    (all_anomalies_df['location'].isin(selected_countries)) &
    (all_anomalies_df['date'] >= start_ts) &
    (all_anomalies_df['date'] <= end_ts)
] if not all_anomalies_df.empty else pd.DataFrame(columns=['location', 'date', 'value', 'z_score', 'anomaly_type'])

# 4. Top KPI Row (above tabs)
st.write("### 📈 Latest Country KPIs")
kpi_html = '<div class="kpi-grid">'
for idx, country in enumerate(selected_countries):
    country_latest = df[df['location'] == country].sort_values('date')
    if country_latest.empty:
        continue
    latest_row = country_latest.iloc[-1]
    
    # Max of new_cases (Peak daily cases)
    peak_cases = country_latest['new_cases'].max()
    
    kpi_html += '<div class="kpi-row">'
    kpi_html += f'<div class="kpi-country-cell">📍 {country}</div>'
    kpi_html += f'<div class="kpi-metric-card"><div class="kpi-metric-label">Total Cases</div><div class="kpi-metric-value">{latest_row["total_cases"]:,.0f}</div></div>'
    kpi_html += f'<div class="kpi-metric-card"><div class="kpi-metric-label">Total Deaths</div><div class="kpi-metric-value">{latest_row["total_deaths"]:,.0f}</div></div>'
    kpi_html += f'<div class="kpi-metric-card"><div class="kpi-metric-label">Vaccination Rate</div><div class="kpi-metric-value">{latest_row["vaccination_rate"]:.2f}%</div></div>'
    kpi_html += f'<div class="kpi-metric-card"><div class="kpi-metric-label">Peak Daily Cases</div><div class="kpi-metric-value">{peak_cases:,.0f}</div></div>'
    kpi_html += '</div>'
kpi_html += '</div>'
st.markdown(kpi_html, unsafe_allow_html=True)

st.markdown("<hr style='margin: 15px 0; border: 0; border-top: 1px solid rgba(255,255,255,0.08);' />", unsafe_allow_html=True)

# 5. Main Area Tab Layout
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Time-Series Comparison", 
    "🌍 Animated World Map", 
    "📊 Country Deep Dive", 
    "🔍 Peak & Anomaly Report", 
    "📋 Data Table + Export"
])

# --- TAB 1: Time-Series Comparison ---
with tab1:
    fig_time_series = visualizations.plot_time_series(
        df=df,
        metric=metric_column,
        metric_name=metric_choice,
        countries=selected_countries,
        show_rolling=show_rolling,
        rolling_window=rolling_window,
        show_peaks=show_peaks,
        peak_df=peaks_filtered
    )
    st.plotly_chart(fig_time_series, width="stretch")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Extra: Comparison bar chart of top 10 countries
    fig_bar = visualizations.plot_comparison_bar(
        df=df,
        metric=metric_column,
        metric_name=metric_choice,
        selected_date=end_date
    )
    if fig_bar is not None:
        st.plotly_chart(fig_bar, width="stretch")
        
    with st.expander("📖 About these charts: Time-Series & Bar Comparison"):
        st.markdown(f"""
        **What the visualizations show:**
        * **Time-Series Chart:** Shows how **{metric_choice}** changed over time for the selected countries. Solid lines represent raw or rolling data, and dashed lines represent the {rolling_window}-day rolling averages to smooth out weekly reporting errors.
        * **Horizontal Bar Chart:** Compares the top 10 countries worldwide on {metric_choice} as of the end date ({end_date.strftime('%Y-%m-%d')}).

        **How to interpret peaks/anomalies:**
        * **Red Stars (Peaks):** Indicate the culmination dates of infection/death/vaccination waves. These represent local maximum values computed using the peak detection engine.
        * **Rolling Average:** Filters out noise. Many countries report lower counts during weekends, resulting in saw-tooth patterns. The rolling average provides a clean trend curve.

        **Key insights discovered from the data:**
        By comparing different countries, we can track the waves of variants (like Delta and Omicron). For example, waves often hit Europe first, followed by South Asia and South America. The vaccination rate shows which countries developed early immunity barriers.
        """)

# --- TAB 2: Animated World Map ---
with tab2:
    fig_map = visualizations.plot_animated_map(
        df=df,
        metric=metric_column,
        metric_name=metric_choice
    )
    st.plotly_chart(fig_map, width="stretch")
    
    with st.expander("📖 About this chart: Animated World Map"):
        st.markdown(f"""
        **What the visualization shows:**
        This is an animated, month-by-month world choropleth map. It illustrates the global progression of **{metric_choice}** from the start of 2020 through the latest available month in the dataset.

        **How to interpret the visualization:**
        * Click the **Play** button below the map to trigger a timeline animation showing how the pandemic spread across the globe.
        * Adjust the slider manually to examine specific monthly snapshots.
        * **Color Scale:** The color gradient shifts from light to dark to represent intensity. A **Red** scale represents infection and death numbers, while a **Blue** scale represents vaccination metrics.

        **Key insights discovered from the data:**
        The animation illustrates how COVID-19 spread from localized hotspots in early 2020 to a global phenomenon by mid-2020. It also shows the stark vaccination roll-out speed discrepancies between high-income regions (transitioning to dark blue in early 2021) and low-income regions (which lagged by several quarters).
        """)

# --- TAB 3: Country Deep Dive ---
with tab3:
    deep_dive_country = st.selectbox(
        "Select Country to Deep Dive",
        options=selected_countries
    )
    
    if deep_dive_country:
        country_df = df[df['location'] == deep_dive_country]
        fig_deep = visualizations.plot_country_deep_dive(
            country_df=country_df,
            country_name=deep_dive_country,
            peak_df=all_peaks_df  # Pass the unfiltered peaks so it uses all peaks for this country
        )
        st.plotly_chart(fig_deep, width="stretch")
        
    with st.expander("📖 About this chart: Country Deep Dive Subplots"):
        st.markdown(f"""
        **What the visualization shows:**
        This dashboard presents a 4-panel breakdown for **{deep_dive_country}**:
        1. **Daily New Cases** (bar) and **7-day average** (solid curve)
        2. **Daily New Deaths** (bar) and **7-day average** (solid curve)
        3. **Daily New Vaccinations** (bar)
        4. **Vaccination Rate (%)** (line) over the course of the pandemic.

        **How to interpret wave shading:**
        * The **vertical shaded rectangular blocks** represent wave intervals defined between detected peaks of cases. This highlights the alternating periods of wave onset, climax, and retreat.

        **Key insights discovered from the data:**
        You can analyze the direct correlation between infection surges and subsequent mortalities. Note the 14-21 day lag between case peaks and death peaks. Over time, as the vaccination rate curve (bottom right panel) trends upward, you will notice that subsequent case waves result in significantly smaller death surges, illustrating the protection vaccines provided against severe outcomes.
        """)

# --- TAB 4: Peak & Anomaly Report ---
with tab4:
    st.markdown("### 🔬 Analytical Report")
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("#### 📈 Trend Classifications (Last 30 Days)")
        st.markdown("Classified using log-linear regression on the daily series.")
        
        # Display trend classification badges
        for country, trend in current_trends.items():
            if trend == "Rising":
                badge_html = f"<span style='background-color: rgba(229, 62, 62, 0.2); color: #E53E3E; border: 1px solid #E53E3E; padding: 4px 10px; border-radius: 20px; font-weight: bold; font-size: 14px; margin-right: 10px;'>📈 {trend}</span>"
            elif trend == "Falling":
                badge_html = f"<span style='background-color: rgba(72, 186, 120, 0.2); color: #48BB78; border: 1px solid #48BB78; padding: 4px 10px; border-radius: 20px; font-weight: bold; font-size: 14px; margin-right: 10px;'>📉 {trend}</span>"
            else:
                badge_html = f"<span style='background-color: rgba(160, 174, 192, 0.2); color: #A0AEC0; border: 1px solid #A0AEC0; padding: 4px 10px; border-radius: 20px; font-weight: bold; font-size: 14px; margin-right: 10px;'>➡️ {trend}</span>"
            
            st.markdown(f"<div style='margin-bottom: 12px;'><strong>{country}:</strong> &nbsp;&nbsp; {badge_html}</div>", unsafe_allow_html=True)
            
    with col_right:
        st.markdown("#### 💡 Statistics Summary")
        st.write("Overview of peak waves and anomalies flagged within selected parameters:")
        total_peaks_count = len(peaks_filtered)
        total_anomalies_count = len(anomalies_filtered)
        st.write(f"* **Total Wave Peaks Detected:** {total_peaks_count}")
        st.write(f"* **Total Anomalies Flagged:** {total_anomalies_count}")
        
    st.markdown("---")
    
    st.markdown("#### 🗻 Detected Wave Peaks")
    if not peaks_filtered.empty:
        # Display peaks
        peaks_disp = peaks_filtered.copy()
        peaks_disp['date'] = peaks_disp['date'].dt.strftime('%Y-%m-%d')
        peaks_disp.columns = ['Country', 'Date', 'Peak Value (7d Avg)', 'Wave Number']
        st.dataframe(peaks_disp, width="stretch")
    else:
        st.info("No wave peaks detected for selected parameters.")
        
    st.markdown("#### 🚨 Anomaly & Outlier Log")
    if not anomalies_filtered.empty:
        anomalies_disp = anomalies_filtered.copy()
        anomalies_disp['date'] = anomalies_disp['date'].dt.strftime('%Y-%m-%d')
        anomalies_disp.columns = ['Country', 'Date', 'Daily Value', 'Z-Score', 'Anomaly Type']
        
        # Color-coded style for Z-Score using background gradient or styling
        styled_anomalies = anomalies_disp.style.background_gradient(
            subset=['Z-Score'], 
            cmap='coolwarm',
            vmin=-5,
            vmax=5
        ).format({'Daily Value': '{:,.2f}', 'Z-Score': '{:+.2f}'})
        
        st.dataframe(styled_anomalies, width="stretch")
    else:
        st.info("No anomalies detected. All points lie within standard deviation bounds (|Z| <= 3).")
        
    with st.expander("📖 About this report: Peak & Anomaly Analysis"):
        st.markdown(f"""
        **What this report shows:**
        This analytical engine parses the daily numbers of the selected countries to uncover epidemiological and statistical anomalies:
        * **Trend Classifications:** Fits a log-linear regression model onto the last 30 days of data. A growth rate above +5%/day is classified as **Rising**, below -5%/day is **Falling**, otherwise it's **Stable**.
        * **Detected Wave Peaks:** Scipy peak detection finds local maximums along the rolling average curve. The distance parameter prevents duplicates within 30 days.
        * **Outlier Log:** Computes a Z-score (standardized deviation from the mean). Values where $|Z| > 3$ represent reporting anomalies.

        **How to interpret reporting anomalies:**
        * **Spikes (Positive Z-scores):** Typically represent data backlog releases, where multiple days or weeks of unreported metrics were suddenly dumped on a single day.
        * **Drops (Negative Z-scores):** Typically represent technical glitches, holidays, or skipped reporting days.
        """)

# --- TAB 5: Data Table + Export ---
with tab5:
    st.markdown("### 📋 Filtered Data & Export Center")
    
    # Summary stats per country
    st.markdown("#### 📊 Metric Summary Statistics")
    if not filtered_df.empty:
        summary_stats = filtered_df.groupby('location')[metric_column].agg(['mean', 'max', 'std', 'count']).reset_index()
        summary_stats.columns = ['Country', 'Mean', 'Max Value', 'Standard Deviation', 'Data Points Count']
        st.dataframe(summary_stats.style.format({
            'Mean': '{:,.2f}', 
            'Max Value': '{:,.2f}', 
            'Standard Deviation': '{:,.2f}',
            'Data Points Count': '{:,.0f}'
        }), width="stretch")
    
    st.markdown("#### 🔍 Filtered Raw Data Records")
    # Show filtered dataframe
    raw_display_df = filtered_df.copy()
    raw_display_df['date'] = raw_display_df['date'].dt.strftime('%Y-%m-%d')
    st.dataframe(raw_display_df, width="stretch")
    
    # Export options
    st.markdown("#### 📥 Export Files")
    col_csv, col_html = st.columns(2)
    
    with col_csv:
        # Convert df to CSV
        csv_data = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Tabular Data as CSV",
            data=csv_data,
            file_name=f"covid_data_{metric_column}.csv",
            mime="text/csv"
        )
        
    with col_html:
        # Export time series chart as HTML
        chart_html = fig_time_series.to_html(include_plotlyjs='cdn')
        st.download_button(
            label="📥 Export Time-Series Chart as HTML",
            data=chart_html,
            file_name=f"covid_trends_{metric_column}.html",
            mime="text/html"
        )
        
    with st.expander("📖 About this data table"):
        st.markdown("""
        **What this section shows:**
        This panel is designed for auditing and data delivery.
        * **Summary Table:** Shows standard descriptive statistics for the selected metric for each country.
        * **Filtered Raw Records:** A complete tabular listing of all data rows within the chosen date range and country list.
        * **Exports:** Download clean `.csv` tables for spreadsheets (Excel/Google Sheets) or export the Plotly graph as an offline interactive `.html` document.
        """)
