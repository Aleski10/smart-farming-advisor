class Crop:
    def __init__(self, name, min_temperature, max_temperature,
                 growth_duration, water_requirement):

        self.name = name
        self.min_temperature = min_temperature
        self.max_temperature = max_temperature
        self.growth_duration = growth_duration
        self.water_requirement = water_requirement

    def check_temperature(self, temperature):
        if temperature < self.min_temperature:
            return "Temperature is too low."
        elif temperature > self.max_temperature:
            return "Temperature is too high."
        return "Temperature is suitable."


# Our initial crop database
CROP_DATABASE = {
    "maize": Crop("Maize", 18, 32, 100, "Moderate"),
    "rice": Crop("Rice", 20, 35, 120, "High"),
    "cassava": Crop("Cassava", 20, 35, 270, "Moderate"),
    "tomato": Crop("Tomato", 18, 30, 90, "Moderate")
}


def get_crop(crop_name):
    return CROP_DATABASE.get(crop_name.lower())