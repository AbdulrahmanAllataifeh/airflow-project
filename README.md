# Weather ETL Pipeline with Airflow and Supabase

A robust ETL pipeline orchestrated with Apache Airflow to fetch, transform, and load weather data into a Supabase PostgreSQL database. This project demonstrates a scalable architecture for handling real-time weather data from OpenWeatherMap.

This project implements an ETL (Extract, Transform, Load) pipeline using Apache Airflow to fetch weather data for Dubai and Abu Dhabi, transform it, and load it into a Supabase (PostgreSQL) database.

## System Architecture

![System Architecture](system_architecture.png)

The pipeline consists of the following steps:
1.  **Extract**: Fetches current weather data from OpenWeatherMap API for Dubai and Abu Dhabi. It uses cached coordinates to minimize API calls.
2.  **Transform**: Flattens the JSON response, extracts relevant features (temperature, humidity, etc.), and prepares the data for loading.
3.  **Load**: Loads the transformed data into a Supabase PostgreSQL database, ensuring idempotency to prevent duplicates.

## Prerequisites

-   [Docker](https://www.docker.com/get-started) installed and running.
-   [OpenWeatherMap API Key](https://openweathermap.org/api).
-   [Supabase Project](https://supabase.com/) with a PostgreSQL database.

## Setup Instructions

### 1. Clone the Repository
Clone this repository to your local machine.

### 2. Environment Configuration
Create a `.env` file in the root directory based on `.env.example`. Fill in the required variables:

```bash
# Airflow Core
AIRFLOW_UID=50000

# OpenWeatherMap
OPENWEATHER_API_KEY=your_openweather_api_key

# Supabase / PostgreSQL
DWH_POSTGRES_USER=postgres
DWH_POSTGRES_PASSWORD=your_db_password
DWH_POSTGRES_HOST=db.your-project.supabase.co
DWH_POSTGRES_PORT=5432
DWH_POSTGRES_DB=postgres
```

### 3. Database Setup
Run the SQL command in `supabase_schema.sql` in your Supabase SQL Editor to create the `weather_data` table.

### 4. Build and Run with Docker
Start the Airflow services using Docker Compose:

```bash
docker-compose up -d --build
```

This command will:
-   Build the custom Airflow image with dependencies from `requirements.txt`.
-   Start the Airflow Webserver, Scheduler, Postgres (metadata DB), and other services.

### 5. Access Airflow UI
Once the services are running, access the Airflow UI at:
[http://localhost:8080](http://localhost:8080)

-   **Username**: `airflow`
-   **Password**: `airflow`

### 6. Trigger the DAG
1.  In the Airflow UI, find the `weather_etl` DAG.
2.  Toggle the switch to **Unpause** the DAG.
3.  It is scheduled to run `@hourly`. You can also manually trigger it by clicking the **Play** button.

## Project Structure

-   `dags/`: Contains the DAG definition (`weather_etl_dag.py`).
-   `include/`: Contains the ETL scripts (`extract.py`, `transform.py`, `load.py`, `fetch_geodata.py`).
-   `data/`: Directory for storing raw JSON and processed CSV files (mapped to `/opt/airflow/data` in Docker).
-   `requirements.txt`: Python dependencies.
-   `docker-compose.yaml`: Docker services configuration.
