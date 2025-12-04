import requests
import os
import json
from dotenv import load_dotenv

def extract_weather_data(logical_date):
    """
    logical_date comes in as a timestamp string (e.g. '20230101T120000') from Airflow
    """
    # Check if coordinates file exists, if not fetch it
    coords_file = os.path.join(os.path.dirname(__file__), 'city_coordinates.json')
    if not os.path.exists(coords_file):
        print("Coordinates file not found, fetching data...")
        # Import here to avoid circular dependency or unnecessary imports if file exists
        # Assuming fetch_geodata is in the same package/directory
        try:
            from include.fetch_geodata import fetch_and_save_coords
        except ImportError:
            # Fallback for when running as a script from root
            from fetch_geodata import fetch_and_save_coords
            
        fetch_and_save_coords()

    # Retrieve API key AFTER potential fetch (which might load env vars)
    load_dotenv()
    api_key = os.getenv("OPENWEATHER_API_KEY")

    # Load coordinates from JSON file
    with open(coords_file, 'r') as f:
        city_coords = json.load(f)

    languages = ["en"]
    weather_data = []

    for city, coords in city_coords.items():
        lat = coords['lat']
        lon = coords['lon']
        
        # Current Weather API for each language
        # https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API key}&lang={lang}
        for lang in languages:
            try:
                weather_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&lang={lang}&units=metric"
                
                weather_response = requests.get(weather_url)
                weather_response.raise_for_status()
                data = weather_response.json()
                
                # Append to our list
                weather_data.append(data)
            except requests.exceptions.RequestException as e:
                print(f"Error fetching weather data for {city} ({lang}): {e}")
                continue

    # Save aggregated data to file
    # logical_date is used for the filename to ensure uniqueness per run
    if os.name == 'nt':
        base_dir = os.getcwd()
        file_path = os.path.join(base_dir, 'data', 'raw', f'weather_{logical_date}.json')
    else:
        file_path = f"/opt/airflow/data/raw/weather_{logical_date}.json"
    
    # Ensure the directory exists
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(weather_data, f, ensure_ascii=False, indent=4)