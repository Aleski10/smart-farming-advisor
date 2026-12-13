from datetime import datetime

# General, well-known risks for each crop. These are not outbreak reports.
CROP_RISKS = {
    "maize": {
        "wet": ["Leaf blight and rust diseases", "Maize streak virus (spread by leafhoppers)"],
        "dry": ["Fall armyworm", "Stem borers"],
        "always": ["Fall armyworm", "Stem borers", "Maize streak virus"],
    },
    "rice": {
        "wet": ["Rice blast", "Brown spot", "Bacterial leaf blight"],
        "dry": ["Stem borers", "Rice yellow mottle virus", "Birds at grain filling"],
        "always": ["Rice blast", "Stem borers", "Rice yellow mottle virus"],
    },
    "cassava": {
        "wet": ["Cassava bacterial blight", "Root rots in waterlogged soil"],
        "dry": ["Cassava green mite", "Cassava mealybug"],
        "always": ["Cassava mosaic disease (spread by whiteflies)", "Cassava mealybug"],
    },
    "tomato": {
        "wet": ["Early and late blight", "Bacterial wilt", "Fruit rot"],
        "dry": ["Spider mites", "Whiteflies and aphids (virus spread)", "Tuta absoluta"],
        "always": ["Tuta absoluta (tomato leaf miner)", "Bacterial wilt", "Fruit borer"],
    },
}

# Rough weekly rainfall a rain-fed crop needs, by water requirement category (mm)
WEEKLY_RAIN_NEED = {"low": 15, "moderate": 25, "high": 40}
# Minimum daily rain that counts as "moist enough to plant" (mm)
DAILY_RAIN_NEED = {"low": 1, "moderate": 2, "high": 5}


def _mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


class PlantingAdvisor:

    def __init__(self, crop, weather):
        self.crop = crop
        self.weather = weather
        self._days = None

    # ----- shared helpers -------------------------------------------------
    def _water_key(self):
        key = str(self.crop.water_requirement).lower()
        return key if key in WEEKLY_RAIN_NEED else "moderate"

    def daily_summary(self):
        """One record per forecast day, with a planting rating for each."""
        if self._days is not None:
            return self._days

        hourly = (self.weather or {}).get("hourly") or {}
        times = hourly.get("time") or []
        series = {
            "temps": hourly.get("temperature_2m") or [],
            "rain": hourly.get("precipitation") or [],
            "humidity": hourly.get("relative_humidity_2m") or [],
            "soil": hourly.get("soil_moisture_0_to_1cm") or [],
        }

        grouped = {}
        for index, stamp in enumerate(times):
            record = grouped.setdefault(
                str(stamp)[:10], {"temps": [], "rain": 0.0, "humidity": [], "soil": []}
            )
            for name in ("temps", "humidity", "soil"):
                if index < len(series[name]) and series[name][index] is not None:
                    record[name].append(series[name][index])
            if index < len(series["rain"]) and series["rain"][index] is not None:
                record["rain"] += series["rain"][index]

        days = []
        for date_text, record in grouped.items():
            if not record["temps"]:
                continue
            day = {
                "date": date_text,
                "avg_temp": _mean(record["temps"]),
                "max_temp": max(record["temps"]),
                "rain": record["rain"],
                "humidity": _mean(record["humidity"]),
                "soil": _mean(record["soil"]),
            }
            day["rating"], day["reason"] = self._rate_day(day)
            days.append(day)

        self._days = days
        return days

    def _rate_day(self, day):
        crop = self.crop
        if day["avg_temp"] < crop.min_temperature:
            return "Poor", "Too cool for this crop"
        if day["avg_temp"] > crop.max_temperature:
            return "Poor", "Too hot for this crop"
        if day["rain"] >= 30:
            return "Poor", "Heavy rain: seed washout and waterlogging risk"
        if day["rain"] >= 20:
            return "Fair", "Very wet; check drainage first"
        if day["rain"] < DAILY_RAIN_NEED[self._water_key()]:
            return "Fair", "Dry; plant only if you can irrigate"
        return "Good", "Temperature and rain both suit the crop"

    # ----- the three extra pieces the brief asks for ----------------------
    def best_planting_window(self):
        """Longest run of Good days, else of Good or Fair days, in the forecast."""
        days = self.daily_summary()

        for accepted, quality in ((("Good",), "Good"), (("Good", "Fair"), "Fair")):
            best_length, best_start, length = 0, 0, 0
            for index, day in enumerate(days):
                length = length + 1 if day["rating"] in accepted else 0
                if length > best_length:
                    best_length, best_start = length, index - length + 1
            if best_length:
                first = days[best_start]["date"]
                last = days[best_start + best_length - 1]["date"]
                window_days = days[best_start:best_start + best_length]
                return {
                    "start": first,
                    "end": last,
                    "days": best_length,
                    "quality": quality,
                    "label": self._label(first, last, best_length),
                    # True when every day is only acceptable because it is dry
                    "irrigation_only": all(
                        d["reason"].startswith("Dry") for d in window_days
                    ),
                }
        return None

    @staticmethod
    def _label(first, last, count):
        def pretty(text):
            return datetime.strptime(text, "%Y-%m-%d").strftime("%a %d %b")
        if first == last:
            return pretty(first)
        return f"{pretty(first)} to {pretty(last)} ({count} days)"

    def irrigation_advice(self):
        days = self.daily_summary()
        if not days:
            return {"level": "Unknown", "message": "Not enough forecast data."}

        weekly_rain = sum(d["rain"] for d in days) * 7 / len(days)
        need = WEEKLY_RAIN_NEED[self._water_key()]
        shortfall = need - weekly_rain
        soil = _mean([d["soil"] for d in days[:3]])

        if soil is not None and soil < 0.15:
            soil_note = " Topsoil looks dry in the forecast."
        elif soil is not None and soil > 0.35:
            soil_note = " Topsoil looks wet in the forecast."
        else:
            soil_note = ""

        if shortfall > need * 0.5:
            level, text = "High", (
                f"Forecast rain is about {weekly_rain:.0f} mm a week against roughly "
                f"{need} mm that {self.crop.name.lower()} needs. Plan regular irrigation."
            )
        elif shortfall > 0:
            level, text = "Moderate", (
                f"Rain (about {weekly_rain:.0f} mm a week) covers part of the roughly "
                f"{need} mm needed. Irrigate if the soil dries out between showers."
            )
        else:
            level, text = "Low", (
                f"Forecast rain (about {weekly_rain:.0f} mm a week) should meet the crop's "
                "needs. Focus on drainage if the ground stays wet."
            )
        return {"level": level, "message": text + soil_note, "weekly_rain": weekly_rain}

    def pest_disease_risks(self):
        """Weather-based pest and disease watch list for this crop."""
        days = self.daily_summary()
        risks = CROP_RISKS.get(self.crop.name.lower(), {})
        humidity = _mean([d["humidity"] for d in days])
        weekly_rain = sum(d["rain"] for d in days) * 7 / len(days) if days else 0
        rainy_days = sum(1 for d in days if d["rain"] >= 1)
        avg_temp = _mean([d["avg_temp"] for d in days])

        if (humidity is not None and humidity >= 75) or rainy_days >= 4:
            level = "Higher risk of fungal and bacterial diseases"
            reason = "Humid, wet weather helps leaf diseases and rots spread."
            watch = risks.get("wet", [])
        elif avg_temp is not None and avg_temp >= 31 and weekly_rain < 10:
            level = "Higher risk of leaf-feeding and sucking pests"
            reason = "Hot, dry weather favours insects and mites."
            watch = risks.get("dry", [])
        else:
            level = "Normal seasonal risk"
            reason = "Conditions don't strongly favour one group of problems."
            watch = risks.get("always", [])

        return {"level": level, "reason": reason, "watch_for": watch}

    def details(self):
        return {
            "days": self.daily_summary(),
            "window": self.best_planting_window(),
            "irrigation": self.irrigation_advice(),
            "pests": self.pest_disease_risks(),
        }

    # ----- plain-text advice (used by the app and the AI prompt) ----------
    def generate_advice(self):
        hourly = (self.weather or {}).get("hourly") or {}
        temperatures = [t for t in (hourly.get("temperature_2m") or [])[:24] if t is not None]
        rainfall = [r for r in (hourly.get("precipitation") or [])[:24] if r is not None]

        if not temperatures:
            return ["Forecast data is incomplete, so no advice could be generated."]

        average_temperature = sum(temperatures) / len(temperatures)
        total_rainfall = sum(rainfall)
        temperature_advice = self.crop.check_temperature(average_temperature)

        advice = [
            f"Crop: {self.crop.name}",
            f"Average temperature: {average_temperature:.1f} °C",
            f"Rainfall in the next 24 hours: {total_rainfall:.1f} mm",
            f"Temperature assessment: {temperature_advice}",
        ]

        if total_rainfall < 2:
            advice.append("Rainfall is low. Monitor soil moisture and irrigation needs.")
        elif total_rainfall > 30:
            advice.append("Heavy rainfall is forecast. Check drainage and flood risks.")
        else:
            advice.append("Some rainfall is forecast. Monitor field conditions.")

        window = self.best_planting_window()
        if window and window["irrigation_only"]:
            advice.append(
                "No rain-fed planting window in the next 7 days: it stays dry. "
                f"Plant only if you can irrigate ({window['label']} are the mildest days)."
            )
        elif window:
            advice.append(
                f"Best planting window in the next 7 days: {window['label']} "
                f"({window['quality'].lower()} conditions). Also check your local planting season."
            )
        else:
            advice.append(
                "No day in the next 7 days has suitable conditions for planting. "
                "Wait for a better forecast."
            )

        advice.append(f"Irrigation need: {self.irrigation_advice()['message']}")

        pests = self.pest_disease_risks()
        if pests["watch_for"]:
            advice.append(
                f"Pest and disease watch: {pests['level'].lower()}. "
                f"Look out for {', '.join(pests['watch_for'])}."
            )
        return advice
