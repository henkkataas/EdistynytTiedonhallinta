import requests
import pandas as pd
import io
from database import get_connection
from datetime import date, timedelta

# Haetaan dataa OpenAQ:n S3-arkistosta ja tallennetaan se MySQL-tietokantaan.
def get_or_create_city(cursor, city_name):
    """Varmistaa että kaupunki löytyy ja palauttaa sen sisäisen ID:n."""
    cursor.execute("INSERT IGNORE INTO cities (city_name) VALUES (%s)", (city_name,))
    cursor.execute("SELECT id FROM cities WHERE city_name = %s", (city_name,))
    return cursor.fetchone()[0]

# Varmistaa että paikka löytyy, päivittää koordinaatit ja palauttaa sisäisen ID:n.
def get_or_create_location(cursor, openaq_id, location_name, city_id, lat, lon):
    sql = """
        INSERT INTO locations (openaq_id, name, city_id, latitude, longitude)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
            id=LAST_INSERT_ID(id), 
            latitude=VALUES(latitude), 
            longitude=VALUES(longitude),
            name=VALUES(name),
            city_id=VALUES(city_id) -- LISÄÄ TÄMÄ RIVI!
    """
    cursor.execute(sql, (openaq_id, location_name, city_id, lat, lon))
    
    internal_id = cursor.lastrowid
    if internal_id == 0: # Jos paikka oli jo olemassa, haetaan sen ID
        cursor.execute("SELECT id FROM locations WHERE openaq_id = %s", (openaq_id,))
        internal_id = cursor.fetchone()[0]
    return internal_id

def fetch_and_save_s3_data(openaq_id, start_date, end_date, location_name, city_name, lat, lon):
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Varmistetaan kaupunki ja paikka tietokannassa
        city_id = get_or_create_city(cursor, city_name)
        internal_loc_id = get_or_create_location(cursor, openaq_id, location_name, city_id, lat, lon)
        conn.commit()

        # Datan haku S3-arkistosta päivä kerrallaan
        current_date = start_date
        while current_date <= end_date:
            date_str = current_date.strftime("%Y%m%d")
            year = current_date.year
            month = current_date.month
            
            url = f"https://openaq-data-archive.s3.amazonaws.com/records/csv.gz/locationid={openaq_id}/year={year}/month={month:02d}/location-{openaq_id}-{date_str}.csv.gz"
            
            print(f"Haetaan: {date_str} ({location_name})...")
            response = requests.get(url)
            
            if response.status_code == 200:
                df = pd.read_csv(io.BytesIO(response.content), compression='gzip')
                df['datetime'] = pd.to_datetime(df['datetime']).dt.strftime('%Y-%m-%d %H:%M:%S')
                
                # 3. MASSATALLENNUS (Performance)
                sql = "INSERT IGNORE INTO measurements (location_id, parameter, value, unit, timestamp) VALUES (%s, %s, %s, %s, %s)"
                
                measurements_to_save = [
                    (internal_loc_id, row['parameter'], row['value'], row['units'], row['datetime'])
                    for _, row in df.iterrows()
                ]
                
                cursor.executemany(sql, measurements_to_save)
                conn.commit()
                print(f"Päivä {date_str}: {len(measurements_to_save)} riviä tallennettu.")
            else:
                print(f"Päivää {date_str} ei löytynyt (Status {response.status_code})")
            
            current_date += timedelta(days=1)

    except Exception as e:
        print(f"Virhe prosessissa: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    # Helsinki Mäkelänkatu
    fetch_and_save_s3_data(9287, date(2024, 1, 1), date(2024, 1, 31), 
                           "Helsinki Mäkelänkatu", "Helsinki", 60.196, 24.952)
    
    # Oulu Keskusta
    fetch_and_save_s3_data(4644, date(2024, 1, 1), date(2024, 1, 31), 
                           "Oulu Keskusta", "Oulu", 65.012, 25.471)