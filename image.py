import requests
import os
import random
import time
import csv

COUNTRY = "SG"
COUNTRY_LIST = ["SG", "TH", "JP", "UK", "EG"]
SAVE_DIR = os.path.join("data", COUNTRY)
os.makedirs(SAVE_DIR, exist_ok=True)

TARGET_IMAGES = 2000

def getLatitude(country):
    with open("location_data.csv") as file:
        reader = csv.DictReader(file)

        locations = [
            row for row in reader
            if row["COUNTRY"] == COUNTRY
        ]

    location = random.choice(locations)
    print(f"The Place is {location["COUNTRY"]} {location["CITY"]}")

    return location

    file.close()






API_URL = "https://graph.mapillary.com/images"

TOKEN = "MLY|27838334509141207|7e77e7226f2bb980366c2d4402859597"

def GetPhotos(lat, lng):

    # Make a small bounding box around the random point
    box_size = 0.005

    bbox = (
        f"{lng - box_size},"
        f"{lat - box_size},"
        f"{lng + box_size},"
        f"{lat + box_size}"
    )

    params = {
        "access_token": TOKEN,
        "fields": "id,thumb_256_url,computed_geometry",
        "bbox": bbox,
        "limit": 100
    }

    try:

        response = requests.get(
            API_URL,
            params=params,
            timeout=30
        )

        if response.status_code != 200:
            print("API error:", response.status_code)
            print(response.text)
            return []

        data = response.json()

        return data.get("data", [])

    except requests.RequestException as e:

        print("Request error:", e)

        return []


def DownloadImage(url, filename):

    try:
        response = requests.get(url,timeout=15)

        if response.status_code != 200:
            print("Image download error:", response.status_code)
            return False

        with open(filename, "wb") as f:
            f.write(response.content)

        return True

    except requests.RequestException:

        return False

for COUNTRY in COUNTRY_LIST:

    existing_files = [
    f for f in os.listdir(SAVE_DIR)
    if f.startswith(f"{COUNTRY}_") and f.endswith(".jpg")
    ]

    downloaded = len(existing_files)

    print(f"Already have {downloaded} images")

    SAVE_DIR = os.path.join("data", COUNTRY)
    os.makedirs(SAVE_DIR, exist_ok=True)

    existing_files = [
        f for f in os.listdir(SAVE_DIR)
        if f.startswith(f"{COUNTRY}_") and f.endswith(".jpg")
    ]

    downloaded = len(existing_files)

    print(f"\n========== {COUNTRY} ==========")
    print(f"Already have {downloaded}/{TARGET_IMAGES} images")

    if downloaded >= TARGET_IMAGES:
        print("Already reached target!")
        continue

    used_photos = set()

    while downloaded < TARGET_IMAGES:

        location = getLatitude(COUNTRY)

        MIN_LAT = float(location["MIN_LAT"])
        MAX_LAT = float(location["MAX_LAT"])
        MIN_LNG = float(location["MIN_LNG"])
        MAX_LNG = float(location["MAX_LNG"])

        lat = random.uniform(MIN_LAT, MAX_LAT)
        lng = random.uniform(MIN_LNG, MAX_LNG)

        print(f"\nSearching: {lat:.5f}, {lng:.5f}")

        photos = GetPhotos(lat, lng)

        print(f"Found {len(photos)} photos")

        for photo in photos:
            if downloaded >= TARGET_IMAGES:
                break

            photo_id = photo.get("id")

            if photo_id is None:
                continue

            if photo_id in used_photos:
                continue

            image_url = photo.get("thumb_256_url")

            if not image_url:
                continue

            filename = os.path.join(
                SAVE_DIR,
                f"{COUNTRY}_{downloaded:04d}.jpg"
            )

            if os.path.exists(filename):
                continue

            #print(f"Downloading {downloaded + 1}/{TARGET_IMAGES}")

            success = DownloadImage(
                image_url,
                filename
            )

            if success:

                used_photos.add(photo_id)
                downloaded += 1

                print(f"Saved {filename}")

        time.sleep(0.5)

    print(f"Finished {COUNTRY}: {downloaded} images")


print("\n========================")
print("Finished!")
print(f"Downloaded {downloaded} images")
print(f"Saved to: {SAVE_DIR}")
print("========================")