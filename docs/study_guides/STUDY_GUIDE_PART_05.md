# Part 5: AI Integration (Gemini)

**Name:** ____________________

**Your job in one sentence:** you connect the app to Gemini so it can explain the assessment in simple
language, and you make sure the AI is kept honest and its failures are handled.

## Your files

| File | What it is |
|---|---|
| `modules/ai_advisor.py` | `AIAdvisor` class |
| `tests/test_ai_advisor.py` | 5 tests using mocks |
| `test_ai.py` (original) | The team's first command-line test of Gemini |
| `.env` (not shared) | Holds `GEMINI_API_KEY` |
| `requirements.txt` | Lists `google-genai` and `python-dotenv` |

## Where you fit

`app.py`'s AI Assistant page calls `AIAdvisor().generate_explanation(crop, weather, recommendations)` when the user
presses **Explain my assessment**. If you raise an error, the page catches it and shows the message.

## Brief concepts you demonstrate

- **Gemini API** use (required by the brief).
- **Exception handling:** missing key, failed API request, empty reply, missing forecast data.
- **File handling:** reading the key from a `.env` file instead of writing it in the code.
- **OOP:** the client and model name live inside the object.

## Code walkthrough

**`__init__`**
- `load_dotenv()` (top of the file) reads `.env` into environment variables.
- `os.getenv("GEMINI_API_KEY")` gets the key. If it is missing we raise `ValueError("GEMINI_API_KEY is missing from your .env file.")`.
- `genai.Client(api_key=...)` creates the connection; `self.model` is the model name (`gemini-3.6-flash`).

**`generate_explanation(crop, weather, recommendations)`**
1. Reads the first 24 hours of temperature and rainfall, dropping missing (`None`) values with a list comprehension.
2. No temperatures → raises `ValueError` (nothing to explain).
3. Computes average temperature and total rainfall.
4. Joins the system's recommendations into bullet lines.
5. Builds the **prompt**: who the AI is (information assistant for farmers in Nigeria), the crop facts, the weather numbers, the
   system's recommendations (which include the planting window, irrigation and pest watch), and six sections to write.
6. **Rules in the prompt** keep it honest: only use the numbers given, do not invent weather, pest risks are *general risks not outbreaks*,
   separate estimates from facts, consider Nigerian conditions, keep it short.
7. `self.client.models.generate_content(model=..., contents=prompt)` calls Gemini.
8. Empty reply → raises `RuntimeError`. Any other exception is printed for developers and re-raised as a friendly
   `RuntimeError` using `raise ... from error` (which keeps the original error attached).

### Why the design is safe

The AI never decides alone. It receives **our** numbers and advice and only rephrases and expands them. That is called
*grounding* and it reduces made-up information. The answer is still labelled "AI-generated, confirm with local experts".

## Show it live

1. Run an assessment, open **AI Assistant** (sidebar), press **Explain my assessment**.
2. Rename `.env` and try again: "GEMINI_API_KEY is missing" appears in the app, no crash.
3. Show the prompt in `ai_advisor.py` and point at the "IMPORTANT" rules.
4. `python -m unittest tests.test_ai_advisor -v` (works without a key or internet).

## Questions you may be asked

1. **Why a `.env` file?** Keys must not be written in code or shared; `.env` stays on your computer and is kept out of Git.
2. **What is a prompt?** The instruction text we send to the model.
3. **How do you stop the AI from inventing facts?** We give it the real numbers and say not to invent weather or outbreaks; and the page tells users to confirm with experts.
4. **What happens offline or when the quota is used up?** The call fails, we raise a clear `RuntimeError`, and the page shows it.
5. **Why does the AI get the recommendations as well as raw numbers?** So its explanation matches the rest of the app (window, irrigation, pest watch).
6. **What does `raise ... from error` do?** Raises a new error while keeping the original as the cause.
7. **How do the tests work without calling Gemini?** `unittest.mock` replaces `genai.Client` and `os.getenv` with fakes.
8. **Is the free tier enough?** It has rate limits; for a class project and demos it is fine, but wait a minute if it complains.
9. **Why is the model name stored in `self.model`?** One place to change it.
10. **Could the AI replace the PlantingAdvisor?** It could, but then results would be unpredictable and unverifiable. Rule-based advice first, AI to explain.

## Make it yours

1. **Language option**: add a `language` parameter ("English", "Hausa", "Yoruba", "Igbo") that adds "Reply in {language}" to the prompt, and a dropdown on the AI page (coordinate with Part 7). Add a test that the prompt contains the chosen language.
2. **Save the last explanation to a file** (`data/last_ai_explanation.txt`) and load it when the page opens.
3. **Add a follow-up question**: a method `answer_question(question, crop, recommendations)` with a test using a mock.

## 60-second script

"I built the AI advisor with the Gemini API. The key is read from a `.env` file so it is never in the code. The
advisor sends Gemini the crop facts, the real forecast numbers and our own recommendations, and asks for a plain-language
explanation with six sections. The prompt forbids inventing weather or claiming outbreaks, so the AI only explains what our
system found. Missing key, no internet, quota errors and empty replies are all handled and shown as friendly messages. I tested
it with mocks so the tests need neither internet nor a key."
