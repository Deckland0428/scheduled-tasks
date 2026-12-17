"""Small checks for forecast handling and the no-SMS manual path."""

import os
import unittest
from unittest.mock import patch

import main


def forecast(*codes: int) -> dict:
    return {"list": [{"weather": [{"id": code}]} for code in codes]}


class RainAlertTests(unittest.TestCase):
    def test_detects_wet_weather_across_forecast_periods(self):
        self.assertTrue(main.wet_weather_expected(forecast(800, 801, 500, 800)))
        self.assertTrue(main.wet_weather_expected(forecast(600)))

    def test_clear_forecast_does_not_alert(self):
        self.assertFalse(main.wet_weather_expected(forecast(800, 801, 803, 804)))

    def test_rejects_missing_forecast(self):
        with self.assertRaisesRegex(ValueError, "no periods"):
            main.wet_weather_expected({"list": []})

    def test_dry_run_never_calls_twilio(self):
        with patch.object(main, "fetch_forecast", return_value=forecast(500)), patch.object(
            main, "send_alert"
        ) as send:
            main.main(["--dry-run"])
            send.assert_not_called()

    def test_live_run_calls_twilio_only_for_wet_weather(self):
        with patch.dict(os.environ, {"RAIN_ALERT_DRY_RUN": ""}), patch.object(
            main, "fetch_forecast", return_value=forecast(800)
        ), patch.object(main, "send_alert") as send:
            main.main([])
            send.assert_not_called()
        with patch.dict(os.environ, {"RAIN_ALERT_DRY_RUN": ""}), patch.object(
            main, "fetch_forecast", return_value=forecast(500)
        ), patch.object(main, "send_alert") as send:
            main.main([])
            send.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
