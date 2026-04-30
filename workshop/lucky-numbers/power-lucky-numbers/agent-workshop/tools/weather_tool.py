"""
Weather Tool
- 도시명과 예보 일수를 받아 날씨 정보를 반환하는 @tool 함수
- 실제 API 대신 시뮬레이션 데이터를 사용 (데모용)
"""

import random
from datetime import datetime, timedelta
from strands import tool


@tool
def weather(city: str, forecast_days: int = 3) -> dict:
    """
    Get weather forecast for a given city.

    Args:
        city (str): Name of the city to get weather for (e.g., "Seoul", "Busan")
        forecast_days (int): Number of days to forecast (1-7, default: 3)

    Returns:
        dict: Weather forecast data including temperature, condition, and humidity
              for each requested day
    """
    if forecast_days < 1 or forecast_days > 7:
        return {"error": "forecast_days must be between 1 and 7"}

    conditions = ["맑음", "구름 조금", "흐림", "비", "소나기", "눈"]
    condition_weights = [0.35, 0.25, 0.20, 0.10, 0.07, 0.03]

    # 도시별 기온 오프셋 (시뮬레이션용)
    city_temp_offset = {
        "서울": 0, "seoul": 0,
        "부산": 3, "busan": 3,
        "제주": 5, "jeju": 5,
        "대구": 2, "daegu": 2,
        "인천": -1, "incheon": -1,
    }
    offset = city_temp_offset.get(city.lower(), 0)

    # 현재 월 기준 기본 기온 설정
    month = datetime.now().month
    if month in [12, 1, 2]:
        base_temp = 2
    elif month in [3, 4, 5]:
        base_temp = 14
    elif month in [6, 7, 8]:
        base_temp = 28
    else:
        base_temp = 16

    forecast = []
    for i in range(forecast_days):
        date = (datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d")
        temp_high = base_temp + offset + random.randint(-3, 5)
        temp_low = temp_high - random.randint(5, 10)
        condition = random.choices(conditions, weights=condition_weights, k=1)[0]
        humidity = random.randint(40, 85)

        forecast.append({
            "date": date,
            "condition": condition,
            "temp_high": temp_high,
            "temp_low": temp_low,
            "humidity": humidity,
        })

    return {
        "city": city,
        "forecast_days": forecast_days,
        "forecast": forecast,
        "note": "시뮬레이션 데이터입니다. 실제 날씨와 다를 수 있습니다.",
    }
