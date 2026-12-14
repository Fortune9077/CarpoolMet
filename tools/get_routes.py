"""Run once: python tools/get_routes.py

Saves the fastest road route between every pair of places in
client/data/routes.json, routes are from the OSRM demo server.
"""
import itertools
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PLACES_FILE = os.path.join(HERE, "..", "client", "data", "places.json")
ROUTES_FILE = os.path.join(HERE, "..", "client", "data", "routes.json")

USER_AGENT = "CarpoolMet-student-project/1.0 (Cardiff Met coursework)"
PAUSE_SECONDS = 2


def ask_osrm(a, b):
    # OSRM requires longitude first, then latitude
    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{a['lng']},{a['lat']};{b['lng']},{b['lat']}"
        "?overview=full&geometries=geojson"
    )
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)
    route = data["routes"][0]  # the first route OSRM gives is the fastest
    # OSRM sends [longitude, latitude], the map wants [latitude, longitude]
    points = [[round(lat, 5), round(lng, 5)] for lng, lat in route["geometry"]["coordinates"]]
    return {
        "distance_m": round(route["distance"]),
        "duration_s": round(route["duration"]),
        "points": points,
    }


def main():
    with open(PLACES_FILE) as f:
        places = json.load(f)

 
    routes = {}
    if os.path.exists(ROUTES_FILE):
        with open(ROUTES_FILE) as f:
            routes = json.load(f)

    # one route per pair; the key is the two codes in alphabetical order
    # because the road between A and B is the same both ways for our map
    for a_code, b_code in itertools.combinations(sorted(places), 2):
        key = a_code + "|" + b_code
        if key in routes:
            continue
        try:
            routes[key] = ask_osrm(places[a_code], places[b_code])
            print("saved", key, routes[key]["distance_m"], "m,", routes[key]["duration_s"], "s")
        except Exception as error:
            print("FAILED", key, error)
        time.sleep(PAUSE_SECONDS)
        with open(ROUTES_FILE, "w") as f:
            json.dump(routes, f)

    print(len(routes), "routes saved in", os.path.normpath(ROUTES_FILE))


if __name__ == "__main__":
    main()