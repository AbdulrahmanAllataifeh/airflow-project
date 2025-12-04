import requests
import json
import os
from dotenv import load_dotenv

def fetch_and_save_coords():
    load_dotenv()
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise ValueError("OPENWEATHER_API_KEY environment variable not set")

    cities = ["Dubai", "Abu Dhabi"]
    coords = {}

    for city in cities:
        # http://api.openweathermap.org/geo/1.0/direct?q={city name},{state code},{country code}&limit={limit}&appid={API key}
        url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={api_key}"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            
            if data:
                coords[city] = {
                    "lat": data[0]['lat'],
                    "lon": data[0]['lon']
                }
                print(f"Fetched coordinates for {city}: {coords[city]}")
            else:
                print(f"Warning: No coordinates found for {city}")
                
        except requests.exceptions.RequestException as e:
            print(f"Error fetching coordinates for {city}: {e}")

    # Save to JSON file in the same directory as this script
    output_path = os.path.join(os.path.dirname(__file__), 'city_coordinates.json')
    
    with open(output_path, 'w') as f:
        json.dump(coords, f, indent=4)
    
    print(f"Coordinates saved to {output_path}")

if __name__ == "__main__":
    fetch_and_save_coords()
