"""Shared test data: a fake 7-day Open-Meteo forecast (no internet needed)."""
import math
from datetime import datetime, timedelta


def fake_weather(kind="normal"):
    """kind: normal | dry | hot | stormy | humid"""
    start = datetime(2026, 12, 10)
    times, temp, rain, prob, humidity, soil = [], [], [], [], [], []
    for hour in range(7 * 24):
        day = hour // 24
        stamp = start + timedelta(hours=hour)
        times.append(stamp.strftime("%Y-%m-%dT%H:%M"))

        t = 24 + 5 * math.sin((hour % 24 - 9) / 24 * 2 * math.pi)
        if kind == "hot" and day >= 2:
            t += 12
        temp.append(round(t, 1))

        r = 0.0
        if kind == "normal" and day in (1, 2, 4) and 14 <= hour % 24 <= 17:
            r = 3.0
        if kind == "stormy" and day == 3 and 10 <= hour % 24 <= 21:
            r = 4.0          # 48 mm over the day
        if kind == "humid" and 13 <= hour % 24 <= 16:
            r = 2.0          # rain every day
        rain.append(r)
        prob.append(70 if r else 5)
        humidity.append(85 if kind == "humid" else 50)
        soil.append(0.2)

    return {
        "hourly": {
            "time": times,
            "temperature_2m": temp,
            "precipitation": rain,
            "precipitation_probability": prob,
            "relative_humidity_2m": humidity,
            "soil_moisture_0_to_1cm": soil,
        }
    }
