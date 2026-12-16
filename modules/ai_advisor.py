
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


class AIAdvisor:

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from your .env file."
            )

        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-3.6-flash"

    def generate_explanation(self, crop, weather, recommendations):

        hourly = weather.get("hourly") or {}

        temperatures = [t for t in (hourly.get("temperature_2m") or [])[:24] if t is not None]
        rainfall = [r for r in (hourly.get("precipitation") or [])[:24] if r is not None]

        if not temperatures:
            raise ValueError("The forecast has no temperature data to explain.")

        average_temperature = sum(temperatures) / len(temperatures)
        total_rainfall = sum(rainfall)
        advice_text = "\n".join(f"- {line}" for line in recommendations)

        prompt = f"""
You are an agricultural information assistant
helping farmers in Nigeria.

Explain the following farming assessment in simple language.

Crop: {crop.name}
Minimum temperature reference: {crop.min_temperature}°C
Maximum temperature reference: {crop.max_temperature}°C
Growth duration estimate: {crop.growth_duration} days
Water requirement category: {crop.water_requirement}

Average temperature over the next 24 hours:
{average_temperature:.1f}°C

Forecast rainfall over the next 24 hours:
{total_rainfall:.1f} mm

System recommendations (these include the best planting window
in the 7-day forecast, irrigation need and the pest and disease watch list):
{advice_text}

Please provide these sections:
1. Weather: a simple explanation of the conditions.
2. Should I plant now? What the best planting window means for this crop,
   and why one week of forecast is not enough on its own.
3. Water and irrigation: what the farmer should do.
4. Pests and diseases: explain the likely risks listed above and simple
   ways to check for and reduce them.
5. Season plan: planting, weeding and harvest, in plain words.
6. What extra information is needed for a reliable decision.

IMPORTANT:
- Use only the weather figures and risks given above.
- Do not invent weather information.
- Pest and disease risks are general risks for these conditions, not
  reports of outbreaks. Do not claim any outbreak is happening.
- Clearly distinguish estimates from confirmed facts.
- Consider Nigerian farming conditions.
- Keep it short and easy to read for a farmer.
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            if not response.text:
                raise RuntimeError("The AI service returned an empty answer.")
            return response.text
        except RuntimeError:
            raise
        except Exception as error:
            print("Gemini API error:", error)
            raise RuntimeError(
                "The AI service could not generate an explanation. "
                "Check your API key and internet connection, then try again."
            ) from error
