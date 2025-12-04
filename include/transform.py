import json
import pandas as pd
import os
from datetime import datetime

def transform_weather_data(logical_date):
    """
    Reads raw JSON data, flattens it, and saves as CSV.
    
    Args:
        logical_date (str): The Airflow execution date (YYYY-MM-DD) or timestamp
    """
    print(f"--- Starting Transform for date: {logical_date} ---")

    # 1. Define Paths
    # We use absolute paths because Airflow runs from /opt/airflow
    # Adjusting path to work with local testing if needed, but keeping /opt/airflow convention for production
    # If running locally, we might need to handle the path differently or rely on the user running from project root
    
    # Check if we are running in a local environment (Windows) or Airflow (Linux container)
    if os.name == 'nt':
        base_dir = os.getcwd()
        input_path = os.path.join(base_dir, 'data', 'raw', f'weather_{logical_date}.json')
        output_path = os.path.join(base_dir, 'data', 'processed', f'weather_{logical_date}.csv')
    else:
        input_path = f"/opt/airflow/data/raw/weather_{logical_date}.json"
        output_path = f"/opt/airflow/data/processed/weather_{logical_date}.csv"

    # 2. Check if source file exists
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Raw data not found at {input_path}. Did the Extract task fail?")

    # 3. Read the JSON file
    with open(input_path, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)

    # 4. Extract and Flatten Data
    weather_data_list = []
    
    # The new extract logic returns a list of weather objects
    if isinstance(raw_data, list):
        data_to_process = raw_data
    else:
        data_to_process = [raw_data]

    for entry in data_to_process:
        # Extract features
        # city: name
        # lat: coord.lat
        # lon: coord.lon
        # country: sys.country
        # timestamp: dt
        # temp: main.temp (Celsius)
        # humidity: main.humidity
        # pressure: main.pressure
        # weather_main: weather[0].main
        # weather_description: weather[0].description
        # sunrise: sys.sunrise
        # sunset: sys.sunset
        
        coord = entry.get('coord', {})
        main = entry.get('main', {})
        sys = entry.get('sys', {})
        weather_list = entry.get('weather', [{}])
        weather = weather_list[0] if weather_list else {}
        
        row = {
            'logical_date': logical_date,
            'city': entry.get('name'),
            'lat': coord.get('lat'),
            'lon': coord.get('lon'),
            'country': sys.get('country'),
            'timestamp': entry.get('dt'),
            'temp': main.get('temp'), # Already in Celsius
            'humidity': main.get('humidity'),
            'pressure': main.get('pressure'),
            'weather_main': weather.get('main'),
            'weather_description': weather.get('description'),
            'sunrise': sys.get('sunrise'),
            'sunset': sys.get('sunset')
        }
        weather_data_list.append(row)

    # 5. Create DataFrame
    df = pd.DataFrame(weather_data_list)

    # 6. Data Cleaning
    
    # A. Handle Empty Data
    if df.empty:
        print("Warning: Dataframe is empty. Creating empty CSV.")
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        return

    # B. Drop duplicates if any exists
    df.drop_duplicates(inplace=True)

    # 7. Save to CSV
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    df.to_csv(output_path, index=False)
    
    print(f"--- Transform Success! Saved {len(df)} rows to {output_path} ---")