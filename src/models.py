from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


class WeatherData(BaseModel):
    datetime:            datetime
    city_name:           str
    country:             str
    latitude:            float  = Field(ge=-90,  le=90)
    longitude:           float  = Field(ge=-180, le=180)
    temperature:         float
    feels_like:          float
    temp_min:            float
    temp_max:            float
    pressure:            float  = Field(gt=0)
    humidity:            int    = Field(ge=0, le=100)
    wind_speed:          float  = Field(ge=0)
    wind_deg:            Optional[float] = None
    wind_gust:           Optional[float] = None
    clouds:              Optional[int]   = Field(default=None, ge=0, le=100)
    weather_id:          int
    weather_main:        str
    weather_description: str
    sunrise:             datetime
    sunset:              datetime
    sea_level:           Optional[float] = None
    ground_level:        Optional[float] = None
    sys_id:              Optional[int]   = None
    code:                Optional[int]   = None
    timezone:            Optional[int]   = None

    @field_validator("temp_max")
    @classmethod
    def temp_max_gte_min(cls, v, info):
        if "temp_min" in info.data and v < info.data["temp_min"]:
            raise ValueError(f"temp_max ({v}) não pode ser menor que temp_min ({info.data['temp_min']})")
        return v


def validate_weather_row(row: dict) -> WeatherData:
    return WeatherData(**row)
