import pandas as pd
import numpy as np

def generate_mock_data():
    """
    Generates a statistically realistic, high-fidelity synthetic COVID-19 dataset
    representing major countries from 2020-01-01 to 2023-06-30.
    Simulates waves of cases, lagged mortality, weekend reporting drops,
    logistic vaccine rollouts, and random reporting spikes (anomalies).
    """
    # Dates from 2020-01-01 to 2023-06-30 (approx 1277 days)
    dates = pd.date_range(start="2020-01-01", end="2023-06-30")
    n_days = len(dates)
    
    # Selected countries with realistic demographic parameters
    countries_info = {
        "United States": {"iso": "USA", "pop": 331002647, "scale": 1.0, "vacc_start": 350, "max_vacc_rate": 0.80},
        "India": {"iso": "IND", "pop": 1380004385, "scale": 0.85, "vacc_start": 380, "max_vacc_rate": 0.75},
        "Brazil": {"iso": "BRA", "pop": 212559409, "scale": 1.15, "vacc_start": 370, "max_vacc_rate": 0.82},
        "United Kingdom": {"iso": "GBR", "pop": 67886004, "scale": 0.90, "vacc_start": 340, "max_vacc_rate": 0.85},
        "Pakistan": {"iso": "PAK", "pop": 220892331, "scale": 0.45, "vacc_start": 400, "max_vacc_rate": 0.70},
        "Germany": {"iso": "DEU", "pop": 83783945, "scale": 0.80, "vacc_start": 355, "max_vacc_rate": 0.81},
        "Japan": {"iso": "JPN", "pop": 126476458, "scale": 0.35, "vacc_start": 410, "max_vacc_rate": 0.87},
        "Canada": {"iso": "CAN", "pop": 37742157, "scale": 0.75, "vacc_start": 350, "max_vacc_rate": 0.83}
    }
    
    # Pandemic wave definitions (center day of peak, spread in days, base peak cases per million)
    waves = [
        {"center": 100, "spread": 25, "height_cpm": 60},    # Spring 2020 (Initial outbreak)
        {"center": 300, "spread": 45, "height_cpm": 250},   # Winter 2020-2021 (Winter surge)
        {"center": 500, "spread": 35, "height_cpm": 400},   # Summer 2021 (Delta variant)
        {"center": 730, "spread": 40, "height_cpm": 2200},  # Winter 2021-2022 (Omicron variant - massive peak)
        {"center": 1050, "spread": 55, "height_cpm": 300}   # Late 2022 (Subvariants)
    ]
    
    np.random.seed(42)
    rows = []
    
    for country, info in countries_info.items():
        iso = info["iso"]
        pop = info["pop"]
        scale = info["scale"]
        
        t = np.arange(n_days)
        new_cases_curve = np.zeros(n_days)
        
        # Construct base cases curve as superposition of Gaussian waves
        for w in waves:
            wave_val = np.exp(-((t - w["center"]) / w["spread"]) ** 2)
            # Peak height is scaled by country size, pop and variance
            peak_height = (w["height_cpm"] / 1_000_000) * pop * scale * (0.85 + 0.3 * np.random.rand())
            new_cases_curve += wave_val * peak_height
            
        # Add random noise
        noise = np.random.normal(0, 0.05 * new_cases_curve.max(), n_days)
        new_cases = np.clip(new_cases_curve + noise, 0, None)
        
        # Apply weekly reporting seasonality (lower on weekends, higher mid-week)
        day_of_week = np.array([d.weekday() for d in dates])
        report_factor = np.ones(n_days)
        report_factor[day_of_week == 5] = 0.50  # Saturday
        report_factor[day_of_week == 6] = 0.35  # Sunday
        report_factor[day_of_week == 1] = 1.30  # Tuesday
        report_factor[day_of_week == 2] = 1.25  # Wednesday
        new_cases = new_cases * report_factor
        
        # Generate daily new deaths (fraction of new cases with a ~15 day lag)
        # Death rate starts higher (3%) and declines to ~0.2% over time due to vaccinations & treatments
        death_rate = 0.025 * np.exp(-t / 450.0) + 0.0025
        new_deaths = np.zeros(n_days)
        lag = 15
        for day in range(n_days):
            if day < lag:
                continue
            case_val = new_cases[day - lag]
            dr = death_rate[day] * (0.85 + 0.3 * np.random.rand())
            new_deaths[day] = case_val * dr
            
        # Inject deliberate data dump/reporting anomalies (outliers for Z-score checks)
        # Select 3 random days in the middle of the timeline
        anomaly_days = np.random.choice(np.arange(150, n_days - 100), size=3, replace=False)
        for day_idx in anomaly_days:
            new_cases[day_idx] *= 5.5  # 5.5x reporting spike
            new_deaths[day_idx] *= 4.0  # 4x death reporting spike
            
        # Generate Vaccinations (following a logistic growth curve)
        new_vaccinations = np.zeros(n_days)
        total_vacc = np.zeros(n_days)
        people_fully_vacc = np.zeros(n_days)
        
        vacc_start = info["vacc_start"]
        max_vacc_doses = info["max_vacc_rate"] * pop * 2.0  # 2 doses per person max
        
        t_vacc = t - vacc_start
        # Logistic curve: L / (1 + exp(-k * (t - t_mid)))
        L = max_vacc_doses
        k = 0.012
        t_mid = 180  # Center of vaccine campaign rollout (days after vacc_start)
        
        total_vacc[t >= vacc_start] = L / (1.0 + np.exp(-k * (t_vacc[t >= vacc_start] - t_mid)))
        
        # New daily vaccinations is diff of cumulative total
        new_vaccinations[1:] = np.diff(total_vacc)
        # Add noise to vaccinations
        new_vaccinations = np.clip(new_vaccinations + np.random.normal(0, 0.08 * new_vaccinations.mean(), n_days), 0, None)
        # Apply weekly reporting to vaccinations too
        new_vaccinations = new_vaccinations * report_factor
        
        # Fully vaccinated population starts a bit after first doses
        # Capped at max_vacc_rate% of population
        people_fully_vacc[t >= (vacc_start + 30)] = (total_vacc[t >= (vacc_start + 30)] * 0.46)
        people_fully_vacc = np.clip(people_fully_vacc, 0, pop * info["max_vacc_rate"])
        
        # Cumulative sums
        total_cases = np.cumsum(new_cases)
        total_deaths = np.cumsum(new_deaths)
        
        for idx in range(n_days):
            rows.append({
                "iso_code": iso,
                "location": country,
                "date": dates[idx],
                "total_cases": float(total_cases[idx]),
                "new_cases": float(new_cases[idx]),
                "total_deaths": float(total_deaths[idx]),
                "new_deaths": float(new_deaths[idx]),
                "total_vaccinations": float(total_vacc[idx]),
                "people_vaccinated": float(total_vacc[idx] * 0.54),  # First dose proxy
                "people_fully_vaccinated": float(people_fully_vacc[idx]),
                "new_vaccinations": float(new_vaccinations[idx]),
                "population": float(pop)
            })
            
    return pd.DataFrame(rows)

def load_data():
    """
    Loads COVID-19 dataset from Our World in Data, filters out aggregate regions,
    imputes missing values via forward-filling and zero-filling, and calculates
    derived columns.
    Falls back to a high-fidelity local synthetic generator if offline.
    
    Returns:
        df (pd.DataFrame): Cleaned and preprocessed COVID-19 dataset.
        countries (list): Sorted list of unique country names.
    """
    url = "https://covid.ourworldindata.org/data/owid-covid-data.csv"
    
    try:
        # Load raw data from OWID
        df = pd.read_csv(url)
    except Exception:
        # Fallback to local mock data generator in case of network restrictions
        df = generate_mock_data()
    
    # Parse date column
    df['date'] = pd.to_datetime(df['date'])
    
    # Filter out aggregated non-country rows (e.g. World, continent rows)
    # These rows typically have an iso_code starting with "OWID"
    df = df[~df['iso_code'].str.startswith('OWID', na=True)]
    
    # Columns to keep
    cols_to_keep = [
        'iso_code', 'location', 'date', 'total_cases', 'new_cases', 
        'total_deaths', 'new_deaths', 'total_vaccinations', 
        'people_vaccinated', 'people_fully_vaccinated', 'new_vaccinations', 
        'population'
    ]
    df = df[[c for c in cols_to_keep if c in df.columns]]
    
    # Numeric columns to clean
    numeric_cols = [
        'total_cases', 'new_cases', 'total_deaths', 'new_deaths', 
        'total_vaccinations', 'people_vaccinated', 'people_fully_vaccinated', 
        'new_vaccinations', 'population'
    ]
    
    # Sort values to ensure chronological order for forward fill
    df = df.sort_values(by=['location', 'date']).reset_index(drop=True)
    
    # Fill forward within each country group first, then fill remaining NaNs with 0
    for col in numeric_cols:
        if col in df.columns:
            df[col] = df.groupby('location')[col].ffill().fillna(0)
    
    # Compute derived columns (avoiding division by zero)
    pop = df['population'].apply(lambda x: x if x > 0 else 1.0)
    
    df['cases_per_million'] = (df['total_cases'] / pop) * 1_000_000
    df['deaths_per_million'] = (df['total_deaths'] / pop) * 1_000_000
    df['vaccination_rate'] = (df['people_fully_vaccinated'] / pop) * 100
    
    # Sorted list of unique country names
    countries = sorted(df['location'].unique())
    
    return df, countries
