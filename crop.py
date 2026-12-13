# crop.py
# This file holds the FACTS about each crop.
# The Crop class is a blueprint: every crop (maize, rice, ...) is built from it.


class Crop:
    # __init__ runs automatically when a new crop is created.
    # It stores the five facts we are given on the crop itself (self).
    def __init__(self, name, min_temperature, max_temperature,
                 growth_duration, water_requirement):

        self.name = name                          # e.g. "Maize"
        self.min_temperature = min_temperature    # coldest comfortable temperature (degrees C)
        self.max_temperature = max_temperature    # hottest comfortable temperature (degrees C)
        self.growth_duration = growth_duration    # days from planting to harvest
        self.water_requirement = water_requirement  # "Low", "Moderate" or "High"

    # A method: asks "is this temperature OK for this crop?"
    def check_temperature(self, temperature):
        if temperature < self.min_temperature:
            return "Temperature is too low."
        elif temperature > self.max_temperature:
            return "Temperature is too high."
        return "Temperature is suitable."


# Our crop database. It is a dictionary:
#   key (lower-case crop name)  ->  value (a Crop object)
# To add a crop, add one more line here.
CROP_DATABASE = {
    "maize": Crop("Maize", 18, 32, 100, "Moderate"),
    "rice": Crop("Rice", 20, 35, 120, "High"),
    "cassava": Crop("Cassava", 20, 35, 270, "Moderate"),
    "tomato": Crop("Tomato", 18, 30, 90, "Moderate")
}


# Finds a crop by name. "MAIZE", "Maize" and "maize" all work.
# If the crop is not in the database, .get() gives back None
# (this is how we handle an unsupported crop).
def get_crop(crop_name):
    return CROP_DATABASE.get(crop_name.lower())
