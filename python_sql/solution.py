import sqlite3
import pandas as pd
import numpy as np
import os

# 1. Setup Database and Schema
def setup_database(db_name):
    # Remove existing DB to ensure a clean slate for the assignment
    if os.path.exists(db_name):
        os.remove(db_name)
        
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # We use PRAGMA foreign_keys = OFF during loading to handle 'dirty' Data Expo data
    cursor.executescript('''
        PRAGMA foreign_keys = OFF;

        CREATE TABLE airports (
            iata TEXT PRIMARY KEY,
            airport TEXT, city TEXT, state TEXT, country TEXT, lat REAL, long REAL
        );

        CREATE TABLE carriers (
            Code TEXT PRIMARY KEY, Description TEXT
        );

        CREATE TABLE planes (
            tailnum TEXT PRIMARY KEY, type TEXT, manufacturer TEXT, issue_date TEXT, 
            model TEXT, status TEXT, aircraft_type TEXT, engine_type TEXT, year INTEGER
        );

        CREATE TABLE ontime (
            Year INTEGER, Month INTEGER, DayofMonth INTEGER, DayOfWeek INTEGER,
            DepTime INTEGER, CRSDepTime INTEGER, ArrTime INTEGER, CRSArrTime INTEGER,
            UniqueCarrier TEXT, FlightNum INTEGER, TailNum TEXT,
            ActualElapsedTime INTEGER, CRSElapsedTime INTEGER, AirTime INTEGER,
            ArrDelay INTEGER, DepDelay INTEGER, Origin TEXT, Dest TEXT,
            Distance INTEGER, TaxiIn INTEGER, TaxiOut INTEGER,
            Cancelled INTEGER, CancellationCode TEXT, Diverted INTEGER,
            CarrierDelay INTEGER, WeatherDelay INTEGER, NASDelay INTEGER,
            SecurityDelay INTEGER, LateAircraftDelay INTEGER
        );
    ''')
    conn.commit()
    return conn

# 2. Load and Clean Data
def load_data(conn):
    # Path assuming CSVs are in the parent directory as per your terminal 'ls'
    path_prefix = "../" 
    
    # Lookup tables
    lookups = {
        'airports': 'airports.csv',
        'carriers': 'carriers.csv',
        'planes': 'plane-data.csv'
    }
    
    for table, file in lookups.items():
        print(f"Loading {table}...")
        df = pd.read_csv(path_prefix + file, encoding='latin1')
        # Clean IDs for Primary Key integrity
        id_col = 'iata' if table == 'airports' else ('Code' if table == 'carriers' else 'tailnum')
        df = df.dropna(subset=[id_col]).drop_duplicates(subset=[id_col])
        df.to_sql(table, conn, if_exists='append', index=False)

    # Flight data 2000-2005
    for year in range(2000, 2006):
        print(f"Processing year {year}...")
        for chunk in pd.read_csv(f"{path_prefix}{year}.csv", chunksize=500000, low_memory=False, encoding='latin1'):
            chunk = chunk.replace('NA', np.nan)
            chunk.to_sql('ontime', conn, if_exists='append', index=False)

# 3. Execute Queries and Save to CSV (Point Scoring Section)
def run_assignment_queries(conn):
    queries = {
        # Q1: Plane model with lowest avg departure delay (> 0)
        "q1_lowest_delay": '''
            SELECT model, AVG(DepDelay) AS avg_delay
            FROM ontime JOIN planes ON ontime.TailNum = planes.tailnum
            WHERE DepDelay > 0 GROUP BY model ORDER BY avg_delay ASC LIMIT 1;
        ''',
        # Q2: City with highest number of inbound flights (not cancelled)
        "q2_highest_inbound": '''
            SELECT city, COUNT(*) AS total_inbound
            FROM ontime JOIN airports ON ontime.Dest = airports.iata
            WHERE Cancelled = 0 GROUP BY city ORDER BY total_inbound DESC LIMIT 1;
        ''',
        # Q3: Carrier with highest number of cancelled flights
        "q3_most_cancelled": '''
            SELECT Description, COUNT(*) AS total_cancelled
            FROM ontime JOIN carriers ON ontime.UniqueCarrier = carriers.Code
            WHERE Cancelled = 1 GROUP BY Description ORDER BY total_cancelled DESC LIMIT 1;
        ''',
        # Q4: (Simplified) Carrier with highest ratio of cancelled flights
        "q4_highest_ratio": '''
            SELECT Description, CAST(SUM(Cancelled) AS FLOAT) / COUNT(*) AS ratio
            FROM ontime JOIN carriers ON ontime.UniqueCarrier = carriers.Code
            GROUP BY Description ORDER BY ratio DESC LIMIT 1;
        '''
    }

    for name, sql in queries.items():
        print(f"Saving query result: {name}.csv")
        df = pd.read_sql(sql, conn)
        df.to_csv(f"{name}.csv", index=False)

# --- Main Execution ---
db_file = 'airline2.db'
connection = setup_database(db_file)
load_data(connection)
run_assignment_queries(connection)
connection.close()
print("\nAssignment Requirements Met: Database created and Query CSVs saved.")