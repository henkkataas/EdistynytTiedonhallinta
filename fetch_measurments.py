import requests
import pandas as pd
import io
from database import get_connection
from datetime import date, timedelta

def fetch_and_save_s3_data(location_id, start_date, end_date):
    conn = get_connection()
    cursor = conn.cursor()
    
    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.strftime("%Y%m%d")
        year = current_date.year
        month = current_date.month
        
        # OpenAQ S3 URL-rakenne
        url = f"https://openaq-data-archive.s3.amazonaws.com/records/csv.gz/locationid={location_id}/year={year}/month={month:02d}/location-{location_id}-{date_str}.csv.gz"
        
        print(f"Haetaan: {date_str}...")
        response = requests.get(url)
        
        if response.status_code == 200:
            df = pd.read_csv(io.BytesIO(response.content), compression='gzip')
            df['datetime'] = pd.to_datetime(df['datetime']).dt.strftime('%Y-%m-%d %H:%M:%S')
            
            for _, row in df.iterrows():
                # SQL-lause mittaustietojen tallentamiseen
                sql = """
                INSERT IGNORE INTO measurements (location_id, parameter, value, unit, timestamp)
                VALUES (%s, %s, %s, %s, %s)
                """
                
                cursor.execute(sql, (
                    row['location_id'], # CSV:n location_id
                    row['parameter'],   # CSV:n parameter
                    row['value'],       # CSV:n value
                    row['units'],       # CSV:n units (tämä korjattiin!)
                    row['datetime']     # CSV:n datetime
                ))
            
            conn.commit()
            print(f"Päivä {date_str} tallennettu onnistuneesti tietokantaan.")
        else:
            print(f"Päivää {date_str} ei löytynyt (Status {response.status_code})")
        
        current_date += timedelta(days=1)
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    # Haetaan tammikuu 2024 Mäkelänkadulle (ID 9287)
    fetch_and_save_s3_data(9287, date(2024, 1, 1), date(2024, 1, 31))