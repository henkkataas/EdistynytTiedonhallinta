import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

# Avataan yhteys tietokantaan ja luodaan taulu, jos sitä ei vielä ole
def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "openaq_data")
    )

def save_locations(locations):
    conn = get_connection()
    cursor = conn.cursor()
    
    sql = """
    INSERT INTO locations (openaq_id, name, city, latitude, longitude)
    VALUES (%s, %s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE name=VALUES(name)
    """
    
    for loc in locations:
        # Haetaan koordinaatit, jos ne löytyy datasta
        coords = loc.get('coordinates', {})
        val = (
            loc['id'], 
            loc['name'], 
            "Helsinki", 
            coords.get('latitude'), 
            coords.get('longitude')
        )
        cursor.execute(sql, val)
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"Tallennettu {len(locations)} paikkaa tietokantaan.")