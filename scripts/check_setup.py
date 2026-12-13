"""Run this once after cloning:  python scripts/check_setup.py

It checks that your computer is ready to run, test and present the project.
"""
import importlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

problems = []


def report(ok, text, fix=""):
    print(("  PASS  " if ok else "  FAIL  ") + text)
    if not ok:
        problems.append(fix or text)


print("\nSmart Farming Advisor: setup check\n")

# 1. Python version
report(sys.version_info >= (3, 9), f"Python {sys.version.split()[0]}",
       "Install Python 3.9 or newer from python.org")

# 2. Packages
packages = {
    "streamlit": "streamlit", "pandas": "pandas", "plotly": "plotly",
    "requests": "requests", "dotenv": "python-dotenv", "google.genai": "google-genai",
}
for module, pip_name in packages.items():
    try:
        importlib.import_module(module)
        report(True, f"package {pip_name}")
    except ImportError:
        report(False, f"package {pip_name} is missing",
               "Run: pip install -r requirements.txt   (is your venv activated?)")

# 3. .env key (needed only for the AI page)
env_file = ROOT / ".env"
has_key = env_file.exists() and "GEMINI_API_KEY=" in env_file.read_text(encoding="utf-8")
print(("  PASS  " if has_key else "  WARN  ") +
      (".env found with GEMINI_API_KEY" if has_key else
       ".env not found: the AI page will not work. Copy .env.example to .env and add your key."))

# 4. Git identity (so your commits carry your name)
for key in ("user.name", "user.email"):
    result = subprocess.run(["git", "config", key], capture_output=True, text=True)
    value = result.stdout.strip()
    print(("  PASS  " if value else "  WARN  ") +
          (f"git {key} = {value}" if value else
           f"git {key} is not set. Run: git config --global {key} \"...\""))

# 5. The tests
print("\nRunning the unit tests...")
run = subprocess.run(
    [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."],
    capture_output=True, text=True,
)
last_line = (run.stderr.strip().splitlines() or ["(no output)"])[-1]
report(run.returncode == 0, f"unit tests: {last_line}",
       "Tests failed. Run: python -m unittest discover -s tests -t . -v   and read the error")

print()
if problems:
    print("Fix these first:")
    for item in problems:
        print("  -", item)
    sys.exit(1)
print("All good. Start the app with:  streamlit run app.py")
