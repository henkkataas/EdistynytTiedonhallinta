import requests
from urllib.parse import quote
import os
from dotenv import load_dotenv

load_dotenv()


API_KEY = os.getenv("OPENAQ_API_KEY")

def get_bbox(city="Helsinki"):
    """hakee kaupungin rajat OpenStreetMapista."""
    osm_url = f"https://nominatim.openstreetmap.org/search?q={quote(city)}&format=json"
    headers = {'User-Agent': 'OpenAQ_Student_Project'}
    
    response = requests.get(osm_url, headers=headers)
    data = response.json()
    
    if not data:
        print(f"Kaupunkia {city} ei löytynyt.")
        return None
    
    # OSM bbox: [min_lat, max_lat, min_lon, max_lon]
    osm_bbox = data[0]['boundingbox']
    min_lat, max_lat, min_lon, max_lon = osm_bbox
    
    # OpenAQ bbox: "min_lon,min_lat,max_lon,max_lat"
    return f"{min_lon},{min_lat},{max_lon},{max_lat}"

def get_locations_in_bbox(bbox):
    """Hakee OpenAQ mittauspisteet annetun bboxin sisältä."""
    url = f"https://api.openaq.org/v3/locations?bbox={bbox}&limit=100"
    headers = {'X-API-Key': API_KEY}
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        return response.json()['results']
    else:
        print(f"Virhe OpenAQ-haussa: {response.status_code}")
        return []

if __name__ == "__main__":
    # Testataan koodia
    helsinki_bbox = get_bbox("Helsinki")
    if helsinki_bbox:
        print(f"Helsinki BBox: {helsinki_bbox}")
        locations = get_locations_in_bbox(helsinki_bbox)
        
        print(f"Löytyi {len(locations)} mittauspistettä:")
        for loc in locations:
            # Tulostetaan ID ja nimi, jotta tiedetöön mitä hakea S3:sta
            print(f"ID: {loc['id']} | Nimi: {loc['name']}")