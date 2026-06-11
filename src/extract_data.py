import requests
import logging
from src.storage import upload_raw_json

logger = logging.getLogger(__name__)


def slugify(text: str) -> str:
    import unicodedata
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    return text.lower().replace(" ", "-")


def extract_weather_data(city: dict, api_key: str, execution_date: str) -> dict:
    """
    Extrai dados de uma cidade via OpenWeatherMap e salva o JSON bruto no MinIO (bronze).

    Args:
        city: dict com keys 'city' (nome) e 'query' (string para a API)
        api_key: chave da OpenWeatherMap API
        execution_date: string no formato YYYY-MM-DD/HH para compor o path no MinIO

    Returns:
        dict com city_slug e raw_key (path no MinIO)
    """
    query = city["query"]
    url = f"https://api.openweathermap.org/data/2.5/weather?q={query}&appid={api_key}"

    logger.info(f"Extraindo dados para: {city['city']}")
    response = requests.get(url, timeout=10)

    if response.status_code != 200:
        raise ValueError(f"Erro na API para '{city['city']}': HTTP {response.status_code} — {response.text}")

    data = response.json()
    city_slug = slugify(city["city"])
    raw_key = upload_raw_json(data, city_slug, execution_date)

    logger.info(f"Extração concluída: {city['city']} → bronze/{raw_key}")
    return {"city_slug": city_slug, "raw_key": raw_key}
