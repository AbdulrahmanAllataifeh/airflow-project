-- Create table for weather data
CREATE TABLE IF NOT EXISTS weather_data (
    logical_date TEXT NOT NULL,
    city TEXT,
    lat FLOAT,
    lon FLOAT,
    country TEXT,
    timestamp BIGINT,
    temp FLOAT,
    humidity INT,
    pressure INT,
    weather_main TEXT,
    weather_description TEXT,
    sunrise BIGINT,
    sunset BIGINT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create index on logical_date for faster deletes/idempotency checks
CREATE INDEX IF NOT EXISTS idx_weather_data_logical_date ON weather_data(logical_date);
