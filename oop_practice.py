class Crop:

    def __init__(self, name, planting_period):

        self.name = name
        self.planting_period = planting_period

    def display_information(self):

        print("Crop:", self.name)
        print("Planting period:", self.planting_period)

    def recommend_crop(self):
        print(f"{self.name} is selected for cultivation during the {self.planting_period}.")


# Creating an object
maize = Crop("Maize", "Rainy season")
rice = Crop("Rice", "Dry season")

# Calling the method
maize.display_information()
rice.display_information()

# Calling the recommend_crop method
maize.recommend_crop()
rice.recommend_crop()
