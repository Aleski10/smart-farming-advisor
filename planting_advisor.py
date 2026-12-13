# planting_advisor.py
# This file does the THINKING. It takes a Crop and the weather forecast and works out:
#   1. how good each day is for planting (Good / Fair / Poor)
#   2. the best planting window
#   3. how much irrigation is needed
#   4. which pests and diseases to watch for

from datetime import datetime


# ======================================================================
# DATA AT THE TOP OF THE FILE
# ======================================================================

# General, well-known risks for each crop. These are not outbreak reports.
# It is a dictionary inside a dictionary:
#   CROP_RISKS[crop name][weather situation] = a list of problems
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

# Rules we can change in one place (named constants):
HEAVY_RAIN_MM = 30      # this much rain or more in a day: rating "Poor"
VERY_WET_RAIN_MM = 20   # this much rain or more in a day: rating "Fair"
# A night counts as too cold when the coldest hour of the day is more than
# this many degrees below the crop's minimum temperature
NIGHT_COLD_MARGIN = 3


# ======================================================================
# SMALL HELPER FUNCTIONS (they do one tiny job each)
# ======================================================================

def _mean(values):
    """Average of a list. Missing values (None) are ignored.
    Gives back None if there is nothing to average."""
    good_values = []
    for value in values:
        if value is not None:
            good_values.append(value)

    if len(good_values) == 0:
        return None
    return sum(good_values) / len(good_values)


def _get_list(data, name):
    """Get a list out of a dictionary. If it is missing, give back an empty list."""
    value = data.get(name)
    if value is None:
        return []
    return value


def _pretty_date(text):
    """Turn '2026-12-10' into 'Thu 10 Dec'."""
    date_object = datetime.strptime(text, "%Y-%m-%d")
    return date_object.strftime("%a %d %b")


# ======================================================================
# THE PlantingAdvisor CLASS
# ======================================================================

class PlantingAdvisor:

    def __init__(self, crop, weather):
        self.crop = crop          # a Crop object (from crop.py)
        self.weather = weather    # the forecast data (a dictionary)
        self._days = None         # empty for now: filled in the first time we need it

    # ----- shared helpers -------------------------------------------------
    def _water_key(self):
        """The crop's water need as lower-case text: 'low', 'moderate' or 'high'."""
        key = str(self.crop.water_requirement).lower()
        if key in WEEKLY_RAIN_NEED:
            return key
        return "moderate"   # safe default if the text is unexpected

    def _get_hourly(self):
        """The hourly part of the forecast. Empty dictionary if it is missing."""
        if self.weather and self.weather.get("hourly"):
            return self.weather["hourly"]
        return {}

    def daily_summary(self):
        """Turn the hourly forecast into ONE record per day, each with a planting rating."""

        # If we already did this work, just give the saved answer.
        if self._days is not None:
            return self._days

        # Step 1: get the hourly lists out of the forecast.
        hourly = self._get_hourly()
        times = _get_list(hourly, "time")
        temps = _get_list(hourly, "temperature_2m")
        rains = _get_list(hourly, "precipitation")
        humidities = _get_list(hourly, "relative_humidity_2m")
        soils = _get_list(hourly, "soil_moisture_0_to_1cm")

        # Step 2: sort the hours into days.
        # days_data looks like: {"2026-12-10": {"temps": [...], "rain": 3.2, ...}, ...}
        days_data = {}
        for index in range(len(times)):
            date_text = str(times[index])[:10]    # "2026-12-10T05:00" -> "2026-12-10"

            # First time we see this date: make an empty record for it.
            if date_text not in days_data:
                days_data[date_text] = {"temps": [], "rain": 0.0, "humidity": [], "soil": []}
            record = days_data[date_text]

            # Add this hour's numbers (only if the number exists).
            if index < len(temps) and temps[index] is not None:
                record["temps"].append(temps[index])
            if index < len(humidities) and humidities[index] is not None:
                record["humidity"].append(humidities[index])
            if index < len(soils) and soils[index] is not None:
                record["soil"].append(soils[index])
            if index < len(rains) and rains[index] is not None:
                record["rain"] = record["rain"] + rains[index]   # rain is ADDED UP

        # Step 3: summarise each day and rate it.
        days = []
        for date_text in days_data:
            record = days_data[date_text]

            # A day with no temperature readings at all cannot be rated: skip it.
            if len(record["temps"]) == 0:
                continue

            day = {
                "date": date_text,
                "avg_temp": _mean(record["temps"]),
                "max_temp": max(record["temps"]),
                "min_temp": min(record["temps"]),   # coldest hour (used by the night rule)
                "rain": record["rain"],
                "humidity": _mean(record["humidity"]),
                "soil": _mean(record["soil"]),
            }
            rating, reason = self._rate_day(day)
            day["rating"] = rating
            day["reason"] = reason
            days.append(day)

        # Save the answer so we do not have to work it out again.
        self._days = days
        return days

    def _rate_day(self, day):
        """Give one day a rating (Good / Fair / Poor) and a reason.
        The rules are checked from the top. The FIRST rule that is true wins."""
        crop = self.crop

        # Rule 1: too cool on average
        if day["avg_temp"] < crop.min_temperature:
            return "Poor", "Too cool for this crop"

        # Rule 2: too hot on average
        if day["avg_temp"] > crop.max_temperature:
            return "Poor", "Too hot for this crop"

        # Rule 3 (night rule): the day looks fine on average, but the coldest hour is too cold
        coldest = day.get("min_temp")
        if coldest is not None and coldest < crop.min_temperature - NIGHT_COLD_MARGIN:
            return "Poor", "Nights too cold for this crop"

        # Rule 4: heavy rain washes seeds away
        if day["rain"] >= HEAVY_RAIN_MM:
            return "Poor", "Heavy rain: seed washout and waterlogging risk"

        # Rule 5: very wet
        if day["rain"] >= VERY_WET_RAIN_MM:
            return "Fair", "Very wet; check drainage first"

        # Rule 6: too dry for this crop
        if day["rain"] < DAILY_RAIN_NEED[self._water_key()]:
            return "Fair", "Dry; plant only if you can irrigate"

        # Nothing was wrong
        return "Good", "Temperature and rain both suit the crop"

    # ----- the three extra pieces the brief asks for ----------------------
    def _longest_run(self, days, accepted_ratings):
        """Find the longest run of days in a row whose rating is in accepted_ratings.
        Gives back (length of the run, position where the run starts)."""
        best_length = 0
        best_start = 0
        length = 0          # length of the run we are in right now

        for index in range(len(days)):
            if days[index]["rating"] in accepted_ratings:
                length = length + 1     # the run continues
            else:
                length = 0              # the run is broken: start counting again

            if length > best_length:    # a new record: remember it
                best_length = length
                best_start = index - length + 1

        return best_length, best_start

    def _make_window(self, days, start, length, quality):
        """Build the planting-window answer from the days it covers."""
        window_days = days[start:start + length]
        first = window_days[0]["date"]
        last = window_days[-1]["date"]

        # True when every day is only acceptable because it is dry
        irrigation_only = True
        for day in window_days:
            if not day["reason"].startswith("Dry"):
                irrigation_only = False

        return {
            "start": first,
            "end": last,
            "days": length,
            "quality": quality,
            "label": self._label(first, last, length),
            "irrigation_only": irrigation_only,
        }

    def best_planting_window(self):
        """The longest run of Good days. If there is none, the longest run of Good or Fair days."""
        days = self.daily_summary()

        # First try: only Good days
        length, start = self._longest_run(days, ["Good"])
        if length > 0:
            return self._make_window(days, start, length, "Good")

        # Second try: Good or Fair days
        length, start = self._longest_run(days, ["Good", "Fair"])
        if length > 0:
            return self._make_window(days, start, length, "Fair")

        # No suitable days at all
        return None

    @staticmethod
    def _label(first, last, count):
        """Friendly text for a window, e.g. 'Thu 10 Dec to Sat 12 Dec (3 days)'."""
        if first == last:
            return _pretty_date(first)
        return f"{_pretty_date(first)} to {_pretty_date(last)} ({count} days)"

    def irrigation_advice(self):
        """Compare the forecast rain with what the crop needs."""
        days = self.daily_summary()
        if len(days) == 0:
            return {"level": "Unknown", "message": "Not enough forecast data."}

        # Add up the rain, then scale it to one week.
        rain_values = []
        for day in days:
            rain_values.append(day["rain"])
        weekly_rain = sum(rain_values) * 7 / len(days)

        need = WEEKLY_RAIN_NEED[self._water_key()]
        shortfall = need - weekly_rain      # how much rain is missing (negative = enough)

        # Look at the soil moisture of the first 3 days.
        soil_values = []
        for day in days[:3]:
            soil_values.append(day["soil"])
        soil = _mean(soil_values)

        if soil is not None and soil < 0.15:
            soil_note = " Topsoil looks dry in the forecast."
        elif soil is not None and soil > 0.35:
            soil_note = " Topsoil looks wet in the forecast."
        else:
            soil_note = ""

        # Decide the level.
        if shortfall > need * 0.5:
            level = "High"
            text = (
                f"Forecast rain is about {weekly_rain:.0f} mm a week against roughly "
                f"{need} mm that {self.crop.name.lower()} needs. Plan regular irrigation."
            )
        elif shortfall > 0:
            level = "Moderate"
            text = (
                f"Rain (about {weekly_rain:.0f} mm a week) covers part of the roughly "
                f"{need} mm needed. Irrigate if the soil dries out between showers."
            )
        else:
            level = "Low"
            text = (
                f"Forecast rain (about {weekly_rain:.0f} mm a week) should meet the crop's "
                "needs. Focus on drainage if the ground stays wet."
            )

        return {"level": level, "message": text + soil_note, "weekly_rain": weekly_rain}

    def pest_disease_risks(self):
        """Weather-based pest and disease watch list for this crop."""
        days = self.daily_summary()
        risks = CROP_RISKS.get(self.crop.name.lower(), {})

        # Collect the numbers we need from the days.
        humidity_values = []
        avg_temp_values = []
        rain_values = []
        rainy_days = 0
        for day in days:
            humidity_values.append(day["humidity"])
            avg_temp_values.append(day["avg_temp"])
            rain_values.append(day["rain"])
            if day["rain"] >= 1:
                rainy_days = rainy_days + 1

        humidity = _mean(humidity_values)
        avg_temp = _mean(avg_temp_values)
        if len(days) > 0:
            weekly_rain = sum(rain_values) * 7 / len(days)
        else:
            weekly_rain = 0

        # Humid and wet: diseases. Hot and dry: pests. Otherwise: the usual list.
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
        """Everything bundled together for the app's cards."""
        return {
            "days": self.daily_summary(),
            "window": self.best_planting_window(),
            "irrigation": self.irrigation_advice(),
            "pests": self.pest_disease_risks(),
        }

    # ----- plain-text advice (used by the app and the AI prompt) ----------
    def generate_advice(self):
        """A list of plain sentences telling the farmer what to do."""
        hourly = self._get_hourly()

        # Use only the first 24 hours (the next day), ignoring missing values.
        temperatures = []
        for t in _get_list(hourly, "temperature_2m")[:24]:
            if t is not None:
                temperatures.append(t)

        rainfall = []
        for r in _get_list(hourly, "precipitation")[:24]:
            if r is not None:
                rainfall.append(r)

        if len(temperatures) == 0:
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

        # Comment on the next 24 hours of rain.
        if total_rainfall < 2:
            advice.append("Rainfall is low. Monitor soil moisture and irrigation needs.")
        elif total_rainfall > 30:
            advice.append("Heavy rainfall is forecast. Check drainage and flood risks.")
        else:
            advice.append("Some rainfall is forecast. Monitor field conditions.")

        # Planting window.
        window = self.best_planting_window()
        if window is not None and window["irrigation_only"]:
            advice.append(
                "No rain-fed planting window in the next 7 days: it stays dry. "
                f"Plant only if you can irrigate ({window['label']} are the mildest days)."
            )
        elif window is not None:
            advice.append(
                f"Best planting window in the next 7 days: {window['label']} "
                f"({window['quality'].lower()} conditions). Also check your local planting season."
            )
        else:
            advice.append(
                "No day in the next 7 days has suitable conditions for planting. "
                "Wait for a better forecast."
            )

        # Irrigation.
        advice.append(f"Irrigation need: {self.irrigation_advice()['message']}")

        # Pests and diseases.
        pests = self.pest_disease_risks()
        if len(pests["watch_for"]) > 0:
            problems = ", ".join(pests["watch_for"])
            advice.append(
                f"Pest and disease watch: {pests['level'].lower()}. "
                f"Look out for {problems}."
            )
        return advice
