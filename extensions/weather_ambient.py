"""weather_ambient.py -- OPTIONAL: use a weather service instead of assuming the room temperature.

The twin never needs this. It assumes 20 degC, and you can type any other value into
the page or pass --t-amb to the Python tools. If you would rather look the value up,
bring YOUR OWN Google Weather API key (https://developers.google.com/maps/documentation/weather):

    export GOOGLE_WEATHER_API_KEY=...        # or put that line in local/.env.local (gitignored)
    python extensions/weather_ambient.py --lat 49.87 --lon 8.65
    python src/data_io.py --mode log --port /dev/cu.usbmodem... \\
        --t-amb "$(python extensions/weather_ambient.py --lat 49.87 --lon 8.65)"

Prints one number [degC] and nothing else. It is the OUTDOOR temperature, so a
thermometer next to the rig beats it. The key is never printed and never written into
any page: a key inside an HTML file is readable by everyone who opens it.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / "local" / ".env.local"
API_URL = "https://weather.googleapis.com/v1/currentConditions:lookup"


def load_key() -> str:
    """The environment wins; otherwise local/.env.local; otherwise empty."""
    key = os.environ.get("GOOGLE_WEATHER_API_KEY", "")
    if not key and ENV_FILE.is_file():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("GOOGLE_WEATHER_API_KEY="):
                key = line.split("=", 1)[1].strip().strip("\"'")
    return key


def ambient_degC(lat: float, lon: float, timeout_s: float = 4.0) -> float:
    key = load_key()
    if not key:
        raise RuntimeError("no GOOGLE_WEATHER_API_KEY in the environment or local/.env.local")
    query = urllib.parse.urlencode({"key": key, "location.latitude": lat,
                                    "location.longitude": lon, "unitsSystem": "METRIC"})
    try:
        with urllib.request.urlopen(f"{API_URL}?{query}", timeout=timeout_s) as r:
            return float(json.load(r)["temperature"]["degrees"])
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"weather service answered HTTP {e.code}") from None
    except Exception as e:   # type only: the message could contain the URL, and with it the key
        raise RuntimeError(f"weather lookup failed ({type(e).__name__})") from None


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--lat", type=float, required=True)
    p.add_argument("--lon", type=float, required=True)
    a = p.parse_args()
    try:
        print(f"{ambient_degC(a.lat, a.lon):.1f}")
    except RuntimeError as err:
        sys.exit(f"{err}")
