import pandas as pd
import requests
import pyodbc
from datetime import datetime, timedelta, timezone

# Extract earthquake data from USGS API
url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson"
response = requests.get(url)
response.raise_for_status()
data = response.json()

records = []
th_timezone = timezone(timedelta(hours=7))  # Thailand timezone (UTC+7)

# Transform
for feature in data['features']:
    properties = feature['properties']
    geometry = feature['geometry']['coordinates']  # longitude, latitude, depth
    timezone = datetime.fromtimestamp(properties['time'] / 1000, tz=th_timezone)
    place_raw = properties['place']
    region = place_raw.split(',')[-1].strip() if ',' in place_raw else 'Unknown'

    #Richter scale
    magnitude = properties['mag']
    if magnitude is None:
        severity = 'Unknown'
    elif magnitude < 3.0:
        severity = 'Micro'
    elif magnitude < 4.0:
        severity = 'Minor'
    elif magnitude < 5.0:
        severity = 'Light'
    elif magnitude < 6.0:
        severity = 'Moderate'
    elif magnitude < 7.0:
        severity = 'Strong'
    elif magnitude < 8.0:
        severity = 'Major'
    else:
        severity = 'Great'

    records.append({
        'id': feature['id'],
        'event_date': timezone.strftime('%Y-%m-%d'),
        'event_time': timezone.strftime('%H:%M:%S'),
        'region': region,
        'place': place_raw,
        'latitude': round(float(geometry[1]), 4),
        'longitude': round(float(geometry[0]), 4),
        'depth': round(float(geometry[2]), 1) if geometry[2] is not None else None,
        'magnitude': round(float(magnitude), 1) if magnitude is not None else None,
        'severity': severity
    })

df = pd.DataFrame(records)
df = df.dropna(subset=['magnitude'])  # Drop rows with magnitude is Null
#print(df[['id', 'date', 'time', 'region', 'place', 'latitude', 'longitude', 'depth', 'magnitude', 'severity']].head(10))
conn_str = (
    "Driver={SQL Server};"
    r"Server=localhost\SQLEXPRESS;"
    "Database=earthquakeDB;"
    "Trusted_Connection=yes;"
)
try:
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()

    for _, row in df.iterrows():
        cursor.execute("DELETE FROM global_earthquakes WHERE id = ?", row['id'])  # Delete existing records to prevent duplicates data
        cursor.execute("""
            INSERT INTO global_earthquakes (id, event_date, event_time, region, place, latitude, longitude, depth, magnitude, severity)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, row['id'], row['event_date'], row['event_time'], row['region'], row['place'], row['latitude'], row['longitude'], row['depth'], row['magnitude'], row['severity'])
    conn.commit()
    print("Data inserted successfully.")

except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals():
        conn.close()