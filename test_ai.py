
from modules.crop import get_crop
from modules.weather_client import WeatherClient
from modules.planting_advisor import PlantingAdvisor
from modules.ai_advisor import AIAdvisor

# Get crop
crop = get_crop("maize")

# Retrieve weather
weather_client = WeatherClient()
location = weather_client.search_location("Kano")

if location:
    weather = weather_client.get_weather(
        location["latitude"],
        location["longitude"]
    )

    if weather:
        advisor = PlantingAdvisor(crop, weather)

        recommendations = advisor.generate_advice()

        ai = AIAdvisor()

        print("\nGENERATING AI FARMING EXPLANATION...")

        explanation = ai.generate_explanation(
            crop,
            weather,
            recommendations
        )

        print("\nGEMINI AI FARMING ADVICE")
        print("========================")
        print(explanation)

    else:
        print("Weather information unavailable.")

else:
    print("Location not found.")
