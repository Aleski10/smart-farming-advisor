"""Input validation and value extraction using regular expressions."""
import re
from datetime import datetime

# Letters, spaces and a few separators, e.g. "Jos", "Port Harcourt", "Jos, Plateau State"
LOCATION_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .,'\-]{1,59}$")

# Two decimal numbers separated by a comma or space, e.g. "9.61, 6.55"
COORDINATE_PATTERN = re.compile(
    r"^\s*(-?\d{1,3}(?:\.\d+)?)\s*[,;\s]\s*(-?\d{1,3}(?:\.\d+)?)\s*$"
)

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RAINFALL_PATTERN = re.compile(r"(\d+(?:\.\d+)?)\s*mm\b", re.IGNORECASE)
TEMPERATURE_PATTERN = re.compile(r"(-?\d+(?:\.\d+)?)\s*°?\s*C\b")

# Rough bounding box of Nigeria, used to catch mistyped coordinates
NIGERIA_LAT = (4.2, 13.9)
NIGERIA_LON = (2.6, 14.7)


def validate_location_name(text):
    """Return None when the name looks valid, otherwise a short message."""
    if not text or not text.strip():
        return "Enter your farm location."
    if not LOCATION_PATTERN.match(text.strip()):
        return (
            "Location names can only contain letters, spaces, commas, "
            "hyphens and apostrophes. To use coordinates, type them like 9.61, 6.55."
        )
    return None


def parse_coordinates(text):
    """Return (latitude, longitude) if the text is a coordinate pair, else None.

    Raises ValueError when it is a coordinate pair outside Nigeria.
    """
    match = COORDINATE_PATTERN.match(text or "")
    if not match:
        return None
    latitude, longitude = float(match.group(1)), float(match.group(2))
    if not (NIGERIA_LAT[0] <= latitude <= NIGERIA_LAT[1]
            and NIGERIA_LON[0] <= longitude <= NIGERIA_LON[1]):
        raise ValueError(
            "Those coordinates are outside Nigeria. Latitude should be between "
            f"{NIGERIA_LAT[0]} and {NIGERIA_LAT[1]}, longitude between "
            f"{NIGERIA_LON[0]} and {NIGERIA_LON[1]}."
        )
    return latitude, longitude


def validate_date_text(text):
    """Return a date object for YYYY-MM-DD text, or raise ValueError."""
    if not DATE_PATTERN.match(text or ""):
        raise ValueError("Dates must look like 2026-12-31.")
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("That date doesn't exist on the calendar.")


def extract_rainfall_mm(text):
    """Pull rainfall amounts (in mm) out of free text such as notes or advice."""
    return [float(value) for value in RAINFALL_PATTERN.findall(text or "")]


def extract_temperatures_c(text):
    """Pull temperatures (in °C) out of free text."""
    return [float(value) for value in TEMPERATURE_PATTERN.findall(text or "")]
