import pytest

@pytest.fixture
def raw_weather_json():
    return {
        "dt": 1715700000,
        "name": "Sao Paulo",
        "coord": {"lon": -46.63, "lat": -23.54},
        "main": {"temp": 295.15, "feels_like": 294.0, "temp_min": 293.0,
                 "temp_max": 297.0, "pressure": 1013, "humidity": 72},
        "wind": {"speed": 3.5, "deg": 180},
        "clouds": {"all": 40},
        "weather": [{"id": 801, "main": "Clouds", "description": "few clouds", "icon": "02d"}],
        "sys": {"id": 123, "country": "BR", "sunrise": 1715673600, "sunset": 1715716800},
        "timezone": -10800,
        "cod": 200
    }