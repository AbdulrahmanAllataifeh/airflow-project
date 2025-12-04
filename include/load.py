import pandas as pd
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

def load_data(logical_date):
    load_dotenv()
    user = os.getenv("DWH_POSTGRES_USER")
    password = os.getenv("DWH_POSTGRES_PASSWORD")
    host = os.getenv("DWH_POSTGRES_HOST")
    port = os.getenv("DWH_POSTGRES_PORT")
    db = os.getenv("DWH_POSTGRES_DB")

    # 1. Connection String with SSL Requirement
    # Supabase requires SSL. 
    url = f"postgresql://{user}:{password}@{host}:{port}/{db}"
    
    # We pass connect_args to enforce SSL
    engine = create_engine(url, connect_args={'sslmode':'require'})

    # 2. Read Local Data
    # Handle paths for both local Windows execution and Airflow Linux container
    if os.name == 'nt':
        base_dir = os.getcwd()
        csv_path = os.path.join(base_dir, 'data', 'processed', f'weather_{logical_date}.csv')
    else:
        csv_path = f"/opt/airflow/data/processed/weather_{logical_date}.csv"
    
    # Check if file exists to avoid crashing
    if not os.path.exists(csv_path):
        print(f"No data found for {logical_date} at {csv_path}")
        return

    df = pd.read_csv(csv_path)

    # 3. IDEMPOTENCY (Delete before Write)
    with engine.begin() as conn:
        # Use logical_date to delete existing records for this run
        delete_query = text(f"DELETE FROM weather_data WHERE logical_date = '{logical_date}'")
        conn.execute(delete_query)
        # conn.commit() is not needed with engine.begin()

    # 4. Load to Supabase
    # method='multi' speeds up inserts for cloud DBs by sending multiple rows in one packet
    # chunksize prevents packet size errors
    df.to_sql(
        'weather_data', 
        engine, 
        if_exists='append', 
        index=False, 
        method='multi', 
        chunksize=1000 
    )
    
    print(f"Successfully loaded {len(df)} rows to Supabase.")