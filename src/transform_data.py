import pandas as pd
import logging
import tempfile
from src.storage import download_raw_json, upload_parquet
from src.models import validate_weather_row

logger = logging.getLogger(__name__)

COLUMNS_TO_DROP = ["weather_icon", "sys.type"]

COLUMNS_TO_RENAME = {
    "dt":               "datetime",
    "timezone":         "timezone",
    "name":             "city_name",
    "cod":              "code",
    "coord.lon":        "longitude",
    "coord.lat":        "latitude",
    "main.temp":        "temperature",
    "main.feels_like":  "feels_like",
    "main.temp_min":    "temp_min",
    "main.temp_max":    "temp_max",
    "main.pressure":    "pressure",
    "main.humidity":    "humidity",
    "main.sea_level":   "sea_level",
    "main.grnd_level":  "ground_level",
    "wind.speed":       "wind_speed",
    "wind.deg":         "wind_deg",
    "wind.gust":        "wind_gust",
    "clouds.all":       "clouds",
    "sys.id":           "sys_id",
    "sys.country":      "country",
    "sys.sunrise":      "sunrise",
    "sys.sunset":       "sunset",
}

DATETIME_COLUMNS = ["datetime", "sunrise", "sunset"]


def _normalize_weather_column(df: pd.DataFrame) -> pd.DataFrame:
    weather_df = pd.json_normalize(df["weather"].apply(lambda x: x[0]))
    weather_df = weather_df.rename(columns={
        "id":          "weather_id",
        "main":        "weather_main",
        "description": "weather_description",
        "icon":        "weather_icon",
    })
    return pd.concat([df.drop(columns=["weather"]), weather_df], axis=1)


def _drop_columns(df: pd.DataFrame) -> pd.DataFrame:
    existing = [c for c in COLUMNS_TO_DROP if c in df.columns]
    return df.drop(columns=existing)


def _rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=COLUMNS_TO_RENAME)


def _normalize_datetime(df: pd.DataFrame) -> pd.DataFrame:
    for col in DATETIME_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], unit="s", utc=True).dt.tz_convert("America/Sao_Paulo")
    return df


def _validate_with_pydantic(df: pd.DataFrame) -> pd.DataFrame:
    """Valida cada linha com o modelo Pydantic WeatherData. Lança erro se inválida."""
    valid_rows = []
    for _, row in df.iterrows():
        validated = validate_weather_row(row.to_dict())
        valid_rows.append(validated.model_dump())
    return pd.DataFrame(valid_rows)


def transform_weather_data(task_info: dict, execution_date: str) -> dict:
    """
    Lê JSON bruto do MinIO (bronze), transforma, valida e salva Parquet no MinIO (silver).

    Args:
        task_info: dict retornado pelo extract {'city_slug': ..., 'raw_key': ...}
        execution_date: string usada para compor path no silver

    Returns:
        dict com city_slug e parquet_key (path no MinIO silver)
    """
    city_slug = task_info["city_slug"]
    raw_key   = task_info["raw_key"]

    logger.info(f"Transformando dados: {city_slug}")

    raw_data = download_raw_json(raw_key)

    df = pd.json_normalize(raw_data)
    df = _normalize_weather_column(df)
    df = _drop_columns(df)
    df = _rename_columns(df)
    df = _normalize_datetime(df)

    logger.info(f"Validando com Pydantic: {city_slug}")
    df = _validate_with_pydantic(df)

    with tempfile.NamedTemporaryFile(suffix=".parquet", delete=False) as tmp:
        df.to_parquet(tmp.name, index=False)
        parquet_key = upload_parquet(tmp.name, city_slug, execution_date)

    logger.info(f"Transformação concluída: {city_slug} → silver/{parquet_key}")
    return {"city_slug": city_slug, "parquet_key": parquet_key}
