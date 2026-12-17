"""Check the next four three-hour forecasts and text if wet weather is expected."""

from __future__ import annotations

import argparse
import math
import os
import re

import requests
from twilio.rest import Client


FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
ALERT_TEXT = "Wet weather is forecast in the next 12 hours. Bring rain gear."


def required_env(*names: str) -> dict[str, str]:
    missing = [name for name in names if not os.environ.get(name, "").strip()]
    if missing:
        raise ValueError("Missing environment variables: " + ", ".join(missing))
    return {name: os.environ[name].strip() for name in names}


def coordinates() -> tuple[float, float]:
    values = required_env("LATITUDE", "LONGITUDE")
    latitude = float(values["LATITUDE"])
    longitude = float(values["LONGITUDE"])
    if not math.isfinite(latitude) or not -90 <= latitude <= 90:
        raise ValueError("LATITUDE must be between -90 and 90")
    if not math.isfinite(longitude) or not -180 <= longitude <= 180:
        raise ValueError("LONGITUDE must be between -180 and 180")
    return latitude, longitude


def fetch_forecast() -> dict:
    latitude, longitude = coordinates()
    key = required_env("OWM_API_KEY")["OWM_API_KEY"]
    try:
        response = requests.get(
            FORECAST_URL,
            params={"lat": latitude, "lon": longitude, "appid": key, "cnt": 4},
            timeout=20,
        )
        response.raise_for_status()
    except requests.HTTPError:
        # requests includes the API key in the failed URL; keep it out of Actions logs.
        raise RuntimeError(
            f"OpenWeather returned HTTP {response.status_code}; check its API key and access"
        ) from None
    except requests.RequestException:
        raise RuntimeError("OpenWeather request failed; check network access") from None
    return response.json()


def wet_weather_expected(forecast: dict) -> bool:
    periods = forecast.get("list")
    if not isinstance(periods, list) or not periods:
        raise ValueError("Forecast response contains no periods")
    for period in periods:
        conditions = period.get("weather")
        if not isinstance(conditions, list) or not conditions:
            raise ValueError("Forecast period has no weather conditions")
        # OpenWeather codes 2xx–6xx cover thunderstorms, drizzle, rain, and snow.
        if any(200 <= int(condition["id"]) < 700 for condition in conditions):
            return True
    return False


def send_alert() -> None:
    values = required_env(
        "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER", "ALERT_TO_NUMBER"
    )
    for name in ("TWILIO_FROM_NUMBER", "ALERT_TO_NUMBER"):
        if not re.fullmatch(r"\+[1-9]\d{1,14}", values[name]):
            raise ValueError(f"{name} must be an E.164 phone number, such as +15551234567")
    client = Client(values["TWILIO_ACCOUNT_SID"], values["TWILIO_AUTH_TOKEN"])
    client.messages.create(
        body=ALERT_TEXT,
        from_=values["TWILIO_FROM_NUMBER"],
        to=values["ALERT_TO_NUMBER"],
    )
    print("Wet weather expected; Twilio accepted the alert request.")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Check the forecast without sending SMS")
    args = parser.parse_args(argv)
    dry_run = args.dry_run or os.getenv("RAIN_ALERT_DRY_RUN", "").lower() in {"1", "true", "yes"}
    if wet_weather_expected(fetch_forecast()):
        if dry_run:
            print("Wet weather expected; SMS skipped (dry run).")
        else:
            send_alert()
    else:
        print("No wet weather expected in the next four forecast periods; no SMS sent.")


if __name__ == "__main__":
    main()
