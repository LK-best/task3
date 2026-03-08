import sys
from io import BytesIO
import requests
from PIL import Image
from dop_file import (geocode, get_coordinates, get_address,
                       haversine, format_distance, search_nearby,
                       get_work_hours)


address_to_find = input("Введите адрес: ")

toponym = geocode(address_to_find)

if not toponym:
    print("Адрес не найден!")
    sys.exit(1)

lon, lat = get_coordinates(toponym)
address = get_address(toponym)

pharmacies = search_nearby(lon, lat, "аптека", results=10)

if not pharmacies:
    print("Аптеки не найдены!")
    sys.exit(1)


markers = [f"{lon},{lat},pm2rdl"]
all_lons = [lon]
all_lats = [lat]

for i, ph in enumerate(pharmacies, 1):
    ph_lon, ph_lat = ph["geometry"]["coordinates"]
    ph_name = ph["properties"].get("name", "Неизвестно")
    ph_address = ph["properties"].get("description", "Адрес не указан")

    check, hours_text = get_work_hours(ph)

    distance = haversine(lon, lat, ph_lon, ph_lat)

    if check is True:
        color = "gn"
    elif check is False:
        color = "bl"
    else:
        color = "gr"

    markers.append(f"{ph_lon},{ph_lat},pm2{color}l")
    all_lons.append(ph_lon)
    all_lats.append(ph_lat)


center_lon = (min(all_lons) + max(all_lons)) / 2
center_lat = (min(all_lats) + max(all_lats)) / 2

spn_lon = (max(all_lons) - min(all_lons)) * 1.3
spn_lat = (max(all_lats) - min(all_lats)) * 1.3
spn_lon = max(spn_lon, 0.005)
spn_lat = max(spn_lat, 0.005)

pt = "~".join(markers)

map_params = {
    "ll": f"{center_lon},{center_lat}",
    "spn": f"{spn_lon},{spn_lat}",
    "pt": pt,
    "apikey": "f3a0fe3a-b07e-4840-a1da-06f18b2ddf13"
}

response = requests.get("https://static-maps.yandex.ru/v1", params=map_params)

if not response:
    print(f"Ошибка карты: {response.status_code}")
    sys.exit(1)

im = BytesIO(response.content)
opened_image = Image.open(im)
opened_image.show()