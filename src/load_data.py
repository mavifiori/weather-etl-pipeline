import pandas as pd
import os
import logging
import tempfile
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from pathlib import Path
from dotenv import load_dotenv
from src.storage import download_parquet

logger = logging.getLogger(__name__)

env_path = Path(__file__).parent.parent / "config" / ".env"
load_dotenv(env_path)

user     = os.getenv("DB_USER")
password = os.getenv("password")
database = os.getenv("database")
host     = os.getenv("DB_HOST", "postgres")


def get_engine():
    return create_engine(f"postgresql+psycopg2://{user}:{quote_plus(password)}@{host}:5432/{database}")


def load_weather_data(task_info: dict, table_name: str = "br_capitals_weather"):
    city_slug   = task_info["city_slug"]
    parquet_key = task_info["parquet_key"]

    logger.info(f"Carregando dados: {city_slug} -> {table_name}")

    with tempfile.NamedTemporaryFile(suffix=".parquet", delete=False) as tmp:
        download_parquet(parquet_key, tmp.name)
        df = pd.read_parquet(tmp.name)

    engine = get_engine()
    df.to_sql(name=table_name, con=engine, if_exists="append", index=False)

    logger.info(f"Load concluido: {city_slug} -- {len(df)} linha(s) inserida(s) em '{table_name}'")
