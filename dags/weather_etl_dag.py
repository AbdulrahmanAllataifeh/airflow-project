from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
from include.extract import extract_weather_data
from include.transform import transform_weather_data
from include.load import load_data

with DAG(
    dag_id='weather_etl',
    start_date=datetime(2023, 1, 1),
    schedule_interval='@hourly',
    catchup=False  # Changed to False as we are fetching current data, catchup doesn't make sense for "current" weather
) as dag:

    # We pass '{{ ts_nodash }}' (e.g., '20230101T000000') to the function for unique filenames
    extract_task = PythonOperator(
        task_id='extract',
        python_callable=extract_weather_data,
        op_kwargs={'logical_date': '{{ ts_nodash }}'} 
    )

    transform_task = PythonOperator(
        task_id='transform',
        python_callable=transform_weather_data,
        op_kwargs={'logical_date': '{{ ts_nodash }}'}
    )

    load_task = PythonOperator(
        task_id='load',
        python_callable=load_data,
        op_kwargs={'logical_date': '{{ ts_nodash }}'}
    )

    extract_task >> transform_task >> load_task