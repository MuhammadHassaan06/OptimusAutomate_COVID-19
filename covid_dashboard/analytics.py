import pandas as pd
import numpy as np
from scipy.signal import find_peaks
from scipy.stats import linregress

def detect_peaks(df, metric, rolling_window=7):
    """
    Detects wave peaks in the rolling average series of a metric for each country.
    
    Parameters:
        df (pd.DataFrame): The preprocessed COVID-19 dataset.
        metric (str): The column name of the metric to analyze.
        rolling_window (int): The window size for the rolling average.
        
    Returns:
        pd.DataFrame: A DataFrame containing detected peaks with columns:
                      'location', 'date', 'peak_value', 'wave_number'.
    """
    peak_records = []
    
    for country, group in df.groupby('location'):
        group = group.sort_values('date').reset_index(drop=True)
        # Calculate the rolling average series
        series = group[metric].rolling(window=rolling_window, min_periods=1).mean()
        
        max_val = series.max()
        if pd.isna(max_val) or max_val <= 0:
            continue
            
        # Prominence auto-scaled to 10% of maximum value
        prominence = 0.1 * max_val
        
        # Scipy find_peaks requires a 1D array; fill remaining NaNs with 0
        peaks, _ = find_peaks(series.fillna(0), prominence=prominence, distance=30)
        
        for wave_num, idx in enumerate(peaks, 1):
            peak_records.append({
                'location': country,
                'date': group.loc[idx, 'date'],
                'peak_value': float(series.iloc[idx]),  # Use the smoothed rolling avg peak value
                'wave_number': wave_num
            })
            
    if peak_records:
        return pd.DataFrame(peak_records)
    else:
        return pd.DataFrame(columns=['location', 'date', 'peak_value', 'wave_number'])

def detect_anomalies(df, metric):
    """
    Identifies reporting errors or data dumps by calculating Z-scores for 
    each country's daily metric series and flagging points where |z-score| > 3.
    
    Parameters:
        df (pd.DataFrame): The preprocessed COVID-19 dataset.
        metric (str): The column name of the metric to analyze.
        
    Returns:
        pd.DataFrame: A DataFrame containing anomalies with columns:
                      'location', 'date', 'value', 'z_score', 'anomaly_type'.
    """
    anomaly_records = []
    
    for country, group in df.groupby('location'):
        group = group.sort_values('date').reset_index(drop=True)
        series = group[metric]
        
        mean = series.mean()
        std = series.std()
        
        if pd.isna(std) or std == 0:
            continue
            
        z_scores = (series - mean) / std
        
        # Flag points where |z_score| > 3
        anomalies_idx = np.where(np.abs(z_scores) > 3)[0]
        
        for idx in anomalies_idx:
            val = float(series.iloc[idx])
            z = float(z_scores.iloc[idx])
            anomaly_type = "Spike" if z > 0 else "Drop"
            
            anomaly_records.append({
                'location': country,
                'date': group.loc[idx, 'date'],
                'value': val,
                'z_score': round(z, 2),
                'anomaly_type': anomaly_type
            })
            
    if anomaly_records:
        return pd.DataFrame(anomaly_records)
    else:
        return pd.DataFrame(columns=['location', 'date', 'value', 'z_score', 'anomaly_type'])

def classify_trends(df, metric, selected_countries):
    """
    Classifies the 30-day trend of the selected metric for each country as
    'Rising' if daily growth rate > 5%, 'Falling' if < -5%, and 'Stable' otherwise.
    Uses linear regression on log-transformed values.
    
    Parameters:
        df (pd.DataFrame): The preprocessed COVID-19 dataset.
        metric (str): The column name of the metric to analyze.
        selected_countries (list): List of country names to classify.
        
    Returns:
        dict: A dictionary mapping country names to trend strings ('Rising', 'Falling', 'Stable').
    """
    trend_results = {}
    
    for country in selected_countries:
        country_df = df[df['location'] == country].sort_values('date')
        
        if len(country_df) < 30:
            trend_results[country] = "Stable (Insufficient data)"
            continue
            
        # Extract the last 30 days
        last_30 = country_df.tail(30).reset_index(drop=True)
        y = last_30[metric].values
        
        # Log-transform values (log1p to handle zeros gracefully)
        y_log = np.log1p(y)
        x = np.arange(len(y_log))
        
        # If all log values are equal, slope is 0
        if np.all(y_log == y_log[0]):
            trend_results[country] = "Stable"
            continue
            
        slope, intercept, r_value, p_value, std_err = linregress(x, y_log)
        
        # In log-linear regression, daily growth rate is exp(slope) - 1
        daily_growth_pct = np.expm1(slope) * 100
        
        if daily_growth_pct > 5.0:
            trend_results[country] = "Rising"
        elif daily_growth_pct < -5.0:
            trend_results[country] = "Falling"
        else:
            trend_results[country] = "Stable"
            
    return trend_results
