import unittest
from unittest.mock import patch, MagicMock

from modules.ai_advisor import AIAdvisor
from modules.crop import get_crop
from tests.helpers import fake_weather


class AIAdvisorTests(unittest.TestCase):
    def test_missing_key_raises_clear_error(self):
        with patch("modules.ai_advisor.os.getenv", return_value=None):
            with self.assertRaises(ValueError):
                AIAdvisor()

    def make_advisor(self):
        with patch("modules.ai_advisor.os.getenv", return_value="fake-key"), \
             patch("modules.ai_advisor.genai.Client"):
            return AIAdvisor()

    def test_returns_model_text(self):
        advisor = self.make_advisor()
        advisor.client.models.generate_content.return_value = MagicMock(text="Plant soon.")
        text = advisor.generate_explanation(get_crop("maize"), fake_weather(), ["advice"])
        self.assertEqual(text, "Plant soon.")

    def test_prompt_contains_crop_and_recommendations(self):
        advisor = self.make_advisor()
        advisor.client.models.generate_content.return_value = MagicMock(text="ok")
        advisor.generate_explanation(get_crop("rice"), fake_weather(), ["Look out for blast"])
        prompt = advisor.client.models.generate_content.call_args.kwargs["contents"]
        self.assertIn("Rice", prompt)
        self.assertIn("Look out for blast", prompt)

    def test_api_failure_becomes_runtime_error(self):
        advisor = self.make_advisor()
        advisor.client.models.generate_content.side_effect = Exception("quota")
        with self.assertRaises(RuntimeError):
            advisor.generate_explanation(get_crop("maize"), fake_weather(), [])

    def test_empty_forecast_raises(self):
        advisor = self.make_advisor()
        with self.assertRaises(ValueError):
            advisor.generate_explanation(get_crop("maize"), {"hourly": {}}, [])

    def test_empty_reply_keeps_its_own_message(self):
        advisor = self.make_advisor()
        advisor.client.models.generate_content.return_value = MagicMock(text="")
        with self.assertRaises(RuntimeError) as context:
            advisor.generate_explanation(get_crop("maize"), fake_weather(), ["advice"])
        self.assertIn("empty", str(context.exception))
if __name__ == "__main__":
    unittest.main()
