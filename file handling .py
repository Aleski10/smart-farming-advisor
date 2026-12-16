
import json
import re
import uuid
from pathlib import Path
from datetime import datetime


# ==============================
# REGEX VALIDATORS
# ==============================

def validate_location_name(text):
    pattern = r"^[A-Za-z][A-Za-z .,'\-]{1,59}$"

    if not isinstance(text, str) or not re.fullmatch(pattern, text.strip()):
        return "Invalid location name."

    return None


def parse_coordinates(text):
    pattern = r"^\s*(-?\d{1,3}(?:\.\d+)?)\s*[,;\s]\s*(-?\d{1,3}(?:\.\d+)?)\s*$"

    match = re.fullmatch(pattern, text) if isinstance(text, str) else None

    if not match:
        return None

    lat, lon = float(match.group(1)), float(match.group(2))

    if not (4.2 <= lat <= 13.9 and 2.6 <= lon <= 14.7):
        raise ValueError("Coordinates are outside Nigeria.")

    return lat, lon


def validate_date_text(date):
    if not isinstance(date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        return "Date must be YYYY-MM-DD."

    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return "Invalid calendar date."

    return None


def extract_rainfall_mm(notes):
    if not isinstance(notes, str):
        return []

    return [float(x) for x in re.findall(
        r"(\d+(?:\.\d+)?)\s*mm\b", notes, re.IGNORECASE
    )]


def extract_temperatures_c(notes):
    if not isinstance(notes, str):
        return []

    return [float(x) for x in re.findall(
        r"(-?\d+(?:\.\d+)?)\s*°?\s*C\b", notes, re.IGNORECASE
    )]


# ==============================
# FARM PLAN STORAGE
# ==============================

class FarmStorage:

    def __init__(self, file_path="data/farm_plans.json"):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load_plans(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return []

    def save_plan(self, plan):
        if not isinstance(plan, dict):
            raise ValueError("Plan must be a dictionary.")

        for field in ["crop", "location", "date"]:
            if not plan.get(field):
                raise ValueError(f"Missing field: {field}")

        if validate_location_name(plan["location"]):
            raise ValueError("Invalid location name.")

        if validate_date_text(plan["date"]):
            raise ValueError("Invalid date.")

        plans = self.load_plans()
        plans.append(plan)
        self._write(plans)
        return True

    def _write(self, data):
        temp_file = self.file_path.with_name(self.file_path.name + ".tmp")

        try:
            with open(temp_file, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)

            temp_file.replace(self.file_path)
        finally:
            if temp_file.exists():
                temp_file.unlink()

    def delete_plan(self, index):
        plans = self.load_plans()

        if not isinstance(index, int) or isinstance(index, bool):
            return False

        if index < 0 or index >= len(plans):
            return False

        plans.pop(index)
        self._write(plans)
        return True


# ==============================
# FARM ACTIVITY LOG
# ==============================

class FarmLogStore:

    ACTIVITY_TYPES = [
        "Planting", "Weeding", "Irrigation",
        "Fertilizing", "Harvesting", "Pest Control",
        "Land Preparation", "Other"
    ]

    def __init__(self, file_path="data/farm_logs.json"):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load_entries(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return []

    def add_entry(self, plot, activity, date_text, notes):
        if not isinstance(plot, str) or not plot.strip():
            raise ValueError("Invalid plot name.")

        if activity not in self.ACTIVITY_TYPES:
            raise ValueError("Invalid activity.")

        if validate_date_text(date_text):
            raise ValueError("Invalid date.")

        if not isinstance(notes, str):
            raise ValueError("Notes must be text.")

        entry = {
            "id": uuid.uuid4().hex[:8],
            "plot": plot.strip(),
            "activity": activity,
            "date": date_text,
            "notes": notes,
            "rain_mm_noted": extract_rainfall_mm(notes),
            "temp_c_noted": extract_temperatures_c(notes)
        }

        entries = self.load_entries()
        entries.append(entry)
        self._write(entries)
        return entry

    def _write(self, data):
        temp_file = self.file_path.with_name(self.file_path.name + ".tmp")

        try:
            with open(temp_file, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)

            temp_file.replace(self.file_path)
        finally:
            if temp_file.exists():
                temp_file.unlink()

    def delete_entry(self, entry_id):
        entries = self.load_entries()
        updated = [e for e in entries if e.get("id") != entry_id]

        if len(entries) == len(updated):
            return False

        self._write(updated)
        return True


# ==============================
# SIMPLE TEST / DEMONSTRATION
# ==============================

if __name__ == "__main__":

    storage = FarmStorage()
    logs = FarmLogStore()

    print("Location:", validate_location_name("Kano"))
    print("Coordinates:", parse_coordinates("9.61, 6.55"))
    print("Date:", validate_date_text("2026-12-31"))

    print("Rainfall:", extract_rainfall_mm("12 mm rain"))
    print("Temperature:", extract_temperatures_c("34 °C"))

    # Save a farm plan
    plan = {
        "crop": "Rice",
        "location": "Kano",
        "date": "2026-12-31"
    }

    storage.save_plan(plan)

    # Save an activity log
    entry = logs.add_entry(
        "Plot A",
        "Planting",
        "2026-12-31",
        "12 mm rain, 34 °C"
    )

    print("\nSaved Farm Plans:", storage.load_plans())
    print("\nSaved Activity:", entry)

    print("\nPart 4 completed successfully!")
