import traceback

from src.extract_data import extract_weather_data
from src.transform_data import data_transformations
from src.load_data import load_weather_data
import os 
from dotenv import load_dotenv
from pathlib import Path
import logging

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)

env_path = Path(__file__).resolve().parent.parent / 'config' / '.env'
load_dotenv(env_path)

API_KEY = os.getenv('API_KEY')

url = f'https://api.openweathermap.org/data/2.5/weather?q=São Paulo,br&appid={API_KEY}'
table_name = 'sp_weather'

def pipeline():
    logging.info("Iniciando pipeline de ETL para dados meteorológicos")

    try:
    # Etapa de Extração
        logging.info("Iniciando etapa de extração")
        extract_weather_data(url)
        logging.info("Etapa de extração concluída com sucesso")

    # Etapa de Transformação
        logging.info("Iniciando etapa de transformação")
        df = data_transformations()
        logging.info("Etapa de transformação concluída com sucesso")
    # Etapa de Carga
        logging.info("Iniciando etapa de load")
        load_weather_data(table_name, df)
        logging.info("Etapa de load concluída com sucesso")


        
    except Exception as e:
            logging.error(f"Erro durante a execução do pipeline: {e}")
            
            traceback.print_exc()
          
pipeline()