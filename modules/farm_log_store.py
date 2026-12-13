import json
import uuid
from pathlib import Path

from utils.validators import (
    validate_date_text, extract_rainfall_mm, extract_temperatures_c,
)

ACTIVITY_TYPES = [
    "Land preparation",
    "Planting",
    "Weeding",
    "Fertiliser application",
    "Irrigation",
    "Pest or disease control",
    "Harvesting",
    "Other",
]


class FarmLogStore:
    """Saves the planting and activity log for each farm plot to a JSON file."""

    def __init__(self, file_path=None):
        if file_path is None:
            data_folder = Path(__file__).resolve().parent.parent / "data"
            file_path = data_folder / "farm_logs.json"
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load_logs(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _write(self, logs):
        temporary = self.file_path.with_suffix(".tmp")
        with open(temporary, "w", encoding="utf-8") as file:
            json.dump(logs, file, indent=4)
        temporary.replace(self.file_path)

    def add_entry(self, plot, activity, date_text, notes=""):
        """Validate and save one activity. Raises ValueError for bad input."""
        if not plot:
            raise ValueError("Choose a farm plot.")
        if activity not in ACTIVITY_TYPES:
            raise ValueError("Choose an activity from the list.")
        when = validate_date_text(date_text)

        notes = (notes or "").strip()
        entry = {
            "id": uuid.uuid4().hex[:8],
            "plot": plot,
            "activity": activity,
            "date": when.isoformat(),
            "notes": notes,
            "rain_mm_noted": extract_rainfall_mm(notes),
            "temp_c_noted": extract_temperatures_c(notes),
        }
        logs = self.load_logs()
        logs.append(entry)
        self._write(logs)
        return entry

    def delete_entry(self, entry_id):
        logs = self.load_logs()
        remaining = [entry for entry in logs if entry.get("id") != entry_id]
        self._write(remaining)
        return len(remaining) != len(logs)
