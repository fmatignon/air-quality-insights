import os
import json
import datetime
import requests
import boto3

REGION_NAME = os.environ["AWS_DEFAULT_REGION"]
BUCKET_NAME = os.environ["BUCKET_NAME"]

# Initialize S3 client
s3 = boto3.client("s3", region_name=REGION_NAME)

def load_city_coords():
    """Load city coordinates JSON from S3"""
    obj = s3.get_object(Bucket=BUCKET_NAME, Key="city_coords.json")
    return json.loads(obj["Body"].read())

def fetch_city_data(city, coords):
    url = (
        f"https://air-quality-api.open-meteo.com/v1/air-quality?"
        f"latitude={coords['lat']}&longitude={coords['lon']}&"
        f"hourly=pm2_5,pm10,us_aqi"
    )
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

def upload_to_s3(city, data):
    timestamp = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H-%M-%S")
    key = f"raw/{city}/{timestamp}.json"
    s3.put_object(Bucket=BUCKET_NAME, Key=key, Body=json.dumps(data))
    print(f"Uploaded {city} data to {key}")

def lambda_handler(event, context):
    city_coords = load_city_coords()
    for city, coords in city_coords.items():
        print(f"Fetching data for {city}...")
        data = fetch_city_data(city, coords)
        upload_to_s3(city, data)
    return {"status": "success", "cities_fetched": len(city_coords)}