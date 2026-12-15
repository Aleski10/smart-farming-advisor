class WeatherAlerts:
    """Warns about heavy rain, heatwaves and dry spells across the 7-day forecast."""

    HEAVY_RAIN_MM = 30        # in one day
    HEAT_DAY_C = 37           # daily maximum counted as a hot day
    HEATWAVE_DAYS = 3         # consecutive hot days
    DRY_DAY_MM = 1            # a day under this is "dry"
    DRY_SPELL_DAYS = 5        # consecutive dry days

    def _daily(self, weather):
        hourly = (weather or {}).get("hourly") or {}
        times = hourly.get("time") or []
        temps = hourly.get("temperature_2m") or []
        rain = hourly.get("precipitation") or []

        days = {}
        for index, stamp in enumerate(times):
            day = days.setdefault(str(stamp)[:10], {"max": None, "rain": 0.0})
            if index < len(temps) and temps[index] is not None:
                day["max"] = temps[index] if day["max"] is None else max(day["max"], temps[index])
            if index < len(rain) and rain[index] is not None:
                day["rain"] += rain[index]
        return days

    @staticmethod
    def _longest_run(flags):
        """Return (length, start_index) of the longest run of True values."""
        best = (0, 0)
        length = 0
        for index, flag in enumerate(flags):
            length = length + 1 if flag else 0
            if length > best[0]:
                best = (length, index - length + 1)
        return best

    def generate_alerts(self, weather):
        days = self._daily(weather)
        if not days:
            return ["Weather forecast data is incomplete."]

        dates = list(days.keys())
        alerts = []

        # Heavy rain, any day in the forecast
        for day in dates:
            if days[day]["rain"] >= self.HEAVY_RAIN_MM:
                alerts.append(
                    f"HEAVY RAINFALL WARNING: about {days[day]['rain']:.0f} mm is forecast on "
                    f"{day}. Check drainage and possible waterlogging."
                )

        # Heatwave: several hot days in a row
        hot = [(days[d]["max"] or 0) >= self.HEAT_DAY_C for d in dates]
        length, start = self._longest_run(hot)
        if length >= self.HEATWAVE_DAYS:
            alerts.append(
                f"HEATWAVE WARNING: {length} days at or above {self.HEAT_DAY_C} °C "
                f"from {dates[start]}. Protect young plants and plan extra watering."
            )
        elif any(hot):
            alerts.append(
                f"HIGH TEMPERATURE ADVISORY: some days reach {self.HEAT_DAY_C} °C or more. "
                "Monitor crops and soil moisture."
            )

        # Dry spell: several near-rainless days in a row
        dry = [days[d]["rain"] < self.DRY_DAY_MM for d in dates]
        length, start = self._longest_run(dry)
        if length >= self.DRY_SPELL_DAYS:
            alerts.append(
                f"DRY SPELL WARNING: {length} days with almost no rain from {dates[start]}. "
                "Plan irrigation and protect soil moisture, for example with mulch."
            )
        elif sum(days[d]["rain"] for d in dates) < 2:
            alerts.append(
                "LOW RAINFALL ADVISORY: very little rain is forecast. "
                "Monitor soil moisture and irrigation needs."
            )

        if not alerts:
            alerts.append("No major weather alerts detected in the 7-day forecast.")

        return alerts
