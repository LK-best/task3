import requests
from math import radians, cos, sin, asin, sqrt


def geocode(address, api_key="8013b162-6b42-4997-9691-77b7074026e0"):
    server = "http://geocode-maps.yandex.ru/1.x/"
    params = {
        "apikey": api_key,
        "geocode": address,
        "format": "json"
    }
    response = requests.get(server, params=params)
    if not response:
        return None
    json_response = response.json()
    features = json_response["response"]["GeoObjectCollection"]["featureMember"]
    if not features:
        return None
    return features[0]["GeoObject"]


def get_coordinates(toponym):
    pos = toponym["Point"]["pos"]
    lon, lat = map(float, pos.split())
    return lon, lat


def get_spn(toponym):
    envelope = toponym["boundedBy"]["Envelope"]
    lower = envelope["lowerCorner"].split()
    upper = envelope["upperCorner"].split()
    dx = abs(float(upper[0]) - float(lower[0]))
    dy = abs(float(upper[1]) - float(lower[1]))
    return dx, dy


def get_address(toponym):
    return toponym["metaDataProperty"]["GeocoderMetaData"]["text"]


def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    return 6371000 * c


def format_distance(meters):
    if meters < 1000:
        return f"{meters:.0f} м"
    return f"{meters / 1000:.1f} км"


def search_nearby(lon, lat, text, results=1, api_key="dda3ddba-c9ea-4ead-9010-f43fbc15c6e3"):
    server = "https://search-maps.yandex.ru/v1/"
    params = {
        "apikey": api_key,
        "text": text,
        "ll": f"{lon},{lat}",
        "spn": "0.01,0.01",
        "type": "biz",
        "results": results,
        "lang": "ru_RU"
    }
    response = requests.get(server, params=params)
    if not response or response.status_code != 200:
        return []
    json_response = response.json()
    if "features" not in json_response:
        return []
    return json_response["features"]


def get_work_hours(feature):
    meta = feature["properties"].get("CompanyMetaData", {})
    hours_list = meta.get("Hours", {}).get("Availabilities", [])
    if not hours_list:
        return None, "Не указано"
    h = hours_list[0]
    if h.get("TwentyFourHours"):
        return True, "Круглосуточно"
    if "Intervals" in h:
        intervals = []
        for interval in h["Intervals"]:
            fr = interval.get("from", "")
            to = interval.get("to", "")
            intervals.append(f"{fr}-{to}")
        return False, ", ".join(intervals)
    return None, "Не указано"