import unittest

from utils.validators import (
    validate_location_name, parse_coordinates, validate_date_text,
    extract_rainfall_mm, extract_temperatures_c,
)


class LocationTests(unittest.TestCase):
    def test_valid_names(self):
        for name in ("Kano", "Port Harcourt", "Jos, Plateau State", "Ife-Ife"):
            self.assertIsNone(validate_location_name(name), name)

    def test_invalid_names(self):
        for name in ("", "   ", "J0s", "Kano!!", "12345", "<script>"):
            self.assertIsNotNone(validate_location_name(name), name)


class CoordinateTests(unittest.TestCase):
    def test_valid_pairs(self):
        self.assertEqual(parse_coordinates("9.61, 6.55"), (9.61, 6.55))
        self.assertEqual(parse_coordinates("12.0 8.5"), (12.0, 8.5))

    def test_not_coordinates(self):
        self.assertIsNone(parse_coordinates("Kano"))

    def test_outside_nigeria(self):
        with self.assertRaises(ValueError):
            parse_coordinates("51.5, -0.1")


class DateTests(unittest.TestCase):
    def test_valid_date(self):
        self.assertEqual(validate_date_text("2026-12-31").day, 31)

    def test_bad_format(self):
        for text in ("31/12/2026", "2026-1-5", "", "tomorrow"):
            with self.assertRaises(ValueError):
                validate_date_text(text)

    def test_impossible_date(self):
        with self.assertRaises(ValueError):
            validate_date_text("2026-02-30")


class ExtractionTests(unittest.TestCase):
    def test_rainfall(self):
        self.assertEqual(extract_rainfall_mm("12 mm rain, then 3.5mm"), [12.0, 3.5])
        self.assertEqual(extract_rainfall_mm("no numbers"), [])

    def test_temperature(self):
        self.assertEqual(extract_temperatures_c("hit 36.5 °C at noon"), [36.5])
        self.assertEqual(extract_temperatures_c("5 Cows"), [])


if __name__ == "__main__":
    unittest.main()
