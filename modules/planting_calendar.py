
from datetime import date, datetime, timedelta

from modules.crop import get_crop


# Initial planning estimates, not universal farming schedules.
CROP_ACTIVITIES = {
    "maize": [
        ("First weeding", 21),
        ("Second weeding", 42)
    ],
    "rice": [
        ("First weeding", 21),
        ("Second weeding", 45)
    ],
    "cassava": [
        ("First weeding", 30),
        ("Second weeding", 90)
    ],
    "tomato": [
        ("First weeding", 20),
        ("Second weeding", 40)
    ]
}


class PlantingCalendar:

    def generate_schedule(self, crop, planting_date):

        if isinstance(planting_date, str):
            planting_date = datetime.strptime(
                planting_date, "%Y-%m-%d"
            ).date()

        activities = [
            {
                "activity": "Planting",
                "date": planting_date
            }
        ]

        crop_activities = CROP_ACTIVITIES.get(
            crop.name.lower(), []
        )

        for activity, days in crop_activities:
            activities.append({
                "activity": activity,
                "date": planting_date + timedelta(days=days)
            })

        harvest_date = planting_date + timedelta(
            days=crop.growth_duration
        )

        activities.append({
            "activity": "Estimated harvesting",
            "date": harvest_date
        })

        return activities

    def reminders(self, plans, within_days=7, overdue_days=3):
        """Upcoming (and just-missed) activities across all saved farm plans."""
        today = date.today()
        found = []

        for plan in plans:
            crop = get_crop(str(plan.get("crop", "")))
            if crop is None:
                continue
            try:
                schedule = self.generate_schedule(crop, plan["planting_date"])
            except (KeyError, ValueError):
                continue

            for item in schedule:
                days_left = (item["date"] - today).days
                if -overdue_days <= days_left <= within_days:
                    found.append({
                        "farmer": plan.get("farmer_name", ""),
                        "plot": plan.get("plot_name") or plan.get("location", ""),
                        "crop": crop.name,
                        "activity": item["activity"],
                        "date": item["date"],
                        "days_left": days_left,
                    })

        return sorted(found, key=lambda entry: entry["date"])

