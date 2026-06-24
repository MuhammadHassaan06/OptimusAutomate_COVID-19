# 🦠 COVID-19 Global Trends Analyzer

An interactive, animated, and highly polished dashboard application designed for tracking, analyzing, and modeling global COVID-19 transmission, mortality, and vaccination trends. Built using **Streamlit**, **Plotly**, and **Scipy**, this application serves as a comprehensive portfolio-ready showcase of advanced data analytics and modern UI/UX design.

---

## 🎯 Project Goal

The primary goal of this project is to build an interactive data visualization platform that empowers users to explore regional pandemic trajectories, detect peak pandemic waves, isolate reporting anomalies using Z-scores, and classify 30-day epidemiological growth trends using log-linear regression models.

---

## 📦 Tech Stack

- **Streamlit**: Web application framework and interactive GUI.
- **Plotly Express & Graph Objects**: Fully interactive, hardware-accelerated animated charts and maps.
- **Pandas & NumPy**: High-performance data wrangling, cleansing, and mathematical computations.
- **SciPy**: Wave peak detection (`scipy.signal.find_peaks`) and trend modeling (`scipy.stats.linregress`).
- **CSS3 Styling**: Custom inline CSS injection for dark-mode aesthetic customizations, sidebar gradients, and interactive hover feedback.

---

## 🔧 Module & File Structure

```
covid_dashboard/
├── app.py               # Main Streamlit dashboard application & GUI layout
├── data_loader.py       # Data fetching, caching, cleaning & derived column computations
├── analytics.py         # SciPy-driven Peak Detection, Anomaly Detection & Trend Classification
├── visualizations.py    # Plotly time-series lines, animated maps, country deep dives & bar charts
├── requirements.txt     # Python package dependency definitions
└── README.md            # Project overview and setup documentation
```

---

## ⚙️ How to Run Locally

Follow these instructions to run the application on your local machine:

### 1. Prerequisite
Ensure you have Python 3.9+ (or newer) installed on your system.

### 2. Navigate to Project Folder
Navigate to the directory containing the project:
```bash
cd covid_dashboard
```

### 3. Install Dependencies
Install all required libraries using the package installer:
```bash
pip install -r requirements.txt
```

### 4. Start the Application
Run the Streamlit server:
```bash
streamlit run app.py
```
This will start a local server and automatically launch the dashboard in your default browser (usually at `http://localhost:8501`).

---

## 📸 Dashboard Preview & Features

### 📈 1. Time-Series Comparison
Interactive comparison of multiple countries across 9 core metrics (cases, deaths, vaccinations, per-million metrics, rates). Supports dual-curve overlays (7-day rolling averages) and highlights mathematical peak dates with markers.

### 🌍 2. Animated World Map
A dynamic monthly snapshot choropleth map showing the global spread of COVID-19 and the corresponding rollout of vaccines. It includes play/pause control triggers and slider timeline drag support.

### 📊 3. Country Deep Dive
A comprehensive 4-panel subplot breakdown analyzing case, mortality, and vaccination interactions for a selected country. Wave periods between successive peaks are automatically shaded for clear timeline analysis.

### 🔍 4. Peak & Anomaly Report
An audit log listing all detected wave peaks, current 30-day trend classifications (Rising/Stable/Falling), and a statistical Z-Score log highlighting reporting dumps and database anomalies ($|Z| > 3$).

### 📋 5. Data Table & Export
Full filtered database viewing with column-sorting and one-click exports (download filtered datasets as `.csv` and export active interactive Plotly charts as offline `.html` web pages).

---

## 🗄️ Dataset Credits

The data utilized in this project is sourced directly from **Our World in Data (OWID)**.
- **Direct CSV URL**: `https://covid.ourworldindata.org/data/owid-covid-data.csv`
- **Data Attributes**: Real-time daily reports of confirmed COVID-19 cases, deaths, hospitalizations, testing rates, and country-level vaccination campaigns.
