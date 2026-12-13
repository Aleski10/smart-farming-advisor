import json
from pathlib import Path

from modules.crop import get_crop
from utils.validators import validate_date_text


class FarmStorage:

    def __init__(self, file_path=None):
        if file_path is None:
            # Locate the data folder in the main project directory
            data_folder = Path(__file__).resolve().parent.parent / "data"
            file_path = data_folder / "farm_plans.json"

        self.file_path = Path(file_path)

        # Create the folder if it doesn't exist
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load_plans(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []

        except FileNotFoundError:
            return []

        except json.JSONDecodeError:
            return []

    def _write(self, plans):
        temporary = self.file_path.with_suffix(".tmp")
        with open(temporary, "w", encoding="utf-8") as file:
            json.dump(plans, file, indent=4)
        temporary.replace(self.file_path)

    def save_plan(self, plan):
        """Validate and save one farm plan. Raises ValueError for bad input."""
        required = ("farmer_name", "location", "crop", "farm_size", "planting_date")
        missing = [key for key in required if plan.get(key) in (None, "")]
        if missing:
            raise ValueError(f"Missing farm plan details: {', '.join(missing)}.")
        if get_crop(str(plan["crop"])) is None:
            raise ValueError(f"“{plan['crop']}” isn't a supported crop.")
        validate_date_text(str(plan["planting_date"]))

        plans = self.load_plans()
        plans.append(plan)
        self._write(plans)
        return True

    def delete_plan(self, index):
        plans = self.load_plans()
        if 0 <= index < len(plans):
            del plans[index]
            self._write(plans)
            return True
        return False
