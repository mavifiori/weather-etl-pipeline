from datetime import datetime, timedelta
from airflow.decorators import dag, task
from pathlib import Path
from dotenv import load_dotenv
import os
import sys

sys.path.insert(0, '/opt/airflow/src')
sys.path.insert(0, '/opt/airflow')

from config.cities import BRAZILIAN_CAPITALS
from src.extract_data import extract_weather_data
from src.transform_data import transform_weather_data
from src.load_data import load_weather_data

env_path = Path(__file__).resolve().parent.parent / 'config' / '.env'
load_dotenv(env_path)
API_KEY = os.getenv('API_KEY')


@dag(
    dag_id='br_capitals_weather',
    default_args={
        'owner': 'airflow',
        'depends_on_past': False,
        'retries': 2,
        'retry_delay': timedelta(minutes=5),
    },
    description='Pipeline ETL horario para dados meteorologicos das 27 capitais brasileiras',
    schedule='@hourly',
    start_date=datetime(2026, 5, 7),
    catchup=False,
    tags=['weather', 'ETL', 'brasil', 'capitais'],
)
def br_capitals_weather_pipeline():

    @task
    def extract(city: dict) -> dict:
        execution_date = datetime.now().strftime('%Y-%m-%d/%H')
        return extract_weather_data(city, API_KEY, execution_date)

    @task
    def transform(task_info: dict) -> dict:
        execution_date = datetime.now().strftime('%Y-%m-%d/%H')
        return transform_weather_data(task_info, execution_date)

    @task
    def load(task_info: dict):
        load_weather_data(task_info, table_name='br_capitals_weather')

    extract_results = extract.expand(city=BRAZILIAN_CAPITALS)
    transform_results = transform.expand(task_info=extract_results)
    load.expand(task_info=transform_results)


br_capitals_weather_pipeline()
