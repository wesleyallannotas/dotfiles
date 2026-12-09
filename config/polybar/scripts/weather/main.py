import argparse
import os
import sys

import requests

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
GEOCODING_URL = "https://api.openweathermap.org/geo/1.0/reverse"
# Get your API KEY here https://openweathermap.org/api,
# and set an environment variable for OPENWEATHER_API_KEY with your API KEY.
OPENWEATHER_API_KEY = "970606528befaa317698cc75083db8b2"
API_KEY = os.environ.get("OPENWEATHER_API_KEY", OPENWEATHER_API_KEY)


def get_city() -> str:
    try:
        r = requests.get("https://ipapi.co/json", headers={"User-agent": "Mozilla/5.0"})
        return r.json()["city"]
    except Exception:
        return "london"


def unit_suffix(unit: str) -> str:
    match unit:
        case "metric":
            unit = "ºC"
        case "imperial":
            unit = "ºF"
        case _:
            unit = " K"

    return unit


def get_location(lat: float, lon: float, api_key: str) -> str | None:
    """City, state and country of the coordinates (OpenWeather reverse geocoding)."""
    try:
        r = requests.get(
            f"{GEOCODING_URL}?lat={lat}&lon={lon}&limit=1&appid={api_key}",
            headers={"User-agent": "Mozilla/5.0"},
            timeout=10,
        )
        place = r.json()[0]
        return ", ".join(filter(None, (place["name"], place.get("state"), place["country"])))
    except Exception:
        return None


def get_weather(location: str, lang: str, unit: str, api_key: str) -> dict[str, str] | None:
    try:
        r = requests.get(
            f"{OPENWEATHER_URL}?{location}&lang={lang}&units={unit}&appid={api_key}",
            headers={"User-agent": "Mozilla/5.0"},
            timeout=10,
        )
        data = r.json()
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        unit = unit_suffix(unit)

        return {
            "temp": f"{int(temp)}{unit}",
            "desc": desc.title(),
            # Fallback for the location when reverse geocoding fails.
            "place": f"{data['name']}, {data['sys']['country']}",
            "coord": data["coord"],
        }
    except Exception:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Display information about the weather.",
    )
    parser.add_argument(
        "-c",
        metavar="CITY",
        dest="city",
        type=str,
        nargs="+",
        help="city name",
    )
    parser.add_argument(
        "-i",
        metavar="CITY_ID",
        dest="city_id",
        type=str,
        nargs=1,
        help="OpenWeather city ID (takes precedence over city name)",
    )
    parser.add_argument(
        "-l",
        metavar="LANG",
        dest="lang",
        type=str,
        nargs=1,
        help="language (en, es, fr, ja, pt, pt_br, ru, zh_cn)",
    )
    parser.add_argument(
        "-u",
        metavar="metric/imperial",
        choices=("metric", "imperial"),
        dest="unit",
        type=str,
        nargs=1,
        help="unit of temperature (default: kelvin)",
    )
    parser.add_argument(
        "-a",
        metavar="API_KEY",
        dest="api_key",
        nargs=1,
        help="API Key",
    )
    parser.add_argument(
        "-L",
        "--location",
        action="store_true",
        dest="location",
        help="append city, state and country",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        dest="verbose",
        help="verbose mode",
    )

    args = parser.parse_args()

    api_key = args.api_key[0] if args.api_key else API_KEY
    if args.city_id:
        location = f"id={args.city_id[0]}"
    else:
        location = f"q={' '.join(args.city) if args.city else get_city()}"
    lang = args.lang[0] if args.lang else "en"
    unit = args.unit[0] if args.unit else "standard"

    weather = get_weather(location, lang, unit, api_key)
    if not weather:
        print("--")
        sys.exit(1)

    out = weather["temp"]
    if args.verbose:
        out += f", {weather['desc']}"
    if args.location:
        coord = weather["coord"]
        out += f", {get_location(coord['lat'], coord['lon'], api_key) or weather['place']}"
    print(out)


if __name__ == "__main__":
    main()
