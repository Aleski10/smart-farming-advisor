from modules.crop import get_crop
from modules.weather_client import WeatherClient
from modules.planting_advisor import PlantingAdvisor

# Select crop
crop = get_crop("maize")

# Get weather for Kano
weather_client = WeatherClient()
location = weather_client.search_location("Kano")

if location:
    weather = weather_client.get_weather(
        location["latitude"],
        location["longitude"]
    )

    if weather and crop:
        advisor = PlantingAdvisor(crop, weather)

        recommendations = advisor.generate_advice()

        print("\nSMART FARMING ADVISOR")
        print("=====================")

        for recommendation in recommendations:
            print(recommendation)
    else:
        print("Unable to retrieve weather or crop information.")
else:
    print("Location not found.")