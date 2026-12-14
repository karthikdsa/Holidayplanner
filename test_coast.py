import unittest
from datetime import date
from unittest.mock import patch

import requests
from streamlit.testing.v1 import AppTest

from components import coast
from utils import holiday


class CoastalTests(unittest.TestCase):
    def test_window_and_partial_data(self):
        self.assertEqual(len(holiday.DAYS), 21)
        self.assertEqual(max(holiday.DAYS), date(2027, 1, 3))
        self.assertEqual(holiday.DAYS[date(2026, 12, 25)][2], 35)
        _, live = holiday.parse({"daily": {
            "time": ["2026-12-13", "2026-12-14", "2026-12-15", "invalid"],
            "temperature_2m_max": [64, 67, None, 66],
            "temperature_2m_min": [50, 49, 47, 46],
            "precipitation_probability_max": [0, 42, 20, 0],
        }})
        self.assertEqual(live, {date(2026, 12, 14): (67, 49, 42)})

    @patch("requests.get", side_effect=requests.Timeout)
    def test_offline(self, get):
        self.assertEqual(holiday.fetch(), (None, {}))
        self.assertIsNone(coast.photo(coast.BEACHES[0]))

    @patch("components.coast.gallery_photos", return_value=[None] * 5)
    def test_gallery(self, photos):
        app = AppTest.from_string("""
import streamlit as st
from components import coast
st.session_state.setdefault("plan", {})
st.session_state.target = 1
coast.render()
""", default_timeout=45).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.button), 5)
        app.button[0].click().run()
        self.assertIn(coast.BEACHES[0].name, app.session_state["plan"])

    @patch("components.holiday.forecast")
    def test_weather(self, forecast):
        app = AppTest.from_file("app.py", default_timeout=45).run()
        self.assertTrue(any("Rainy Day Indoor Backup" in m.value for m in app.info))
        forecast.return_value = (("2026-12-24 12:00", 60, 0), {date(2026, 12, 24): (69, 51, 5)})
        app.toggle(key="live_weather").set_value(True).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[1].value, "69°F")
        self.assertFalse(any("Rainy Day Indoor Backup" in m.value for m in app.info))
        forecast.return_value = (None, {})
        app.run()
        self.assertEqual(app.metric[1].value, "63°F")
        self.assertTrue(app.warning)
