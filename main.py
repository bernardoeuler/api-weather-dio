from fastapi import FastAPI
import httpx

app = FastAPI(title="Weather API")

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


@app.get("/weather")
async def get_weather(city: str):
    # 1. Buscar coordenadas pelo nome da cidade
    async with httpx.AsyncClient() as client:
        geo_resp = await client.get(GEOCODING_URL, params={"name": city})
        geo_data = geo_resp.json()

    if "results" not in geo_data or not geo_data["results"]:
        return {"error": f"City '{city}' not found"}

    # Pega a primeira correspondência
    lat = geo_data["results"][0]["latitude"]
    lon = geo_data["results"][0]["longitude"]

    # 2. Buscar clima usando as coordenadas
    async with httpx.AsyncClient() as client:
        weather_resp = await client.get(
            WEATHER_URL,
            params={
                "latitude": lat,
                "longitude": lon,
                "current_weather": True
            }
        )
        weather_data = weather_resp.json()

    if "current_weather" not in weather_data:
        return {"error": "Could not fetch weather data"}

    return {
        "city": city,
        "latitude": lat,
        "longitude": lon,
        "temperature": weather_data["current_weather"]["temperature"],
        "windspeed": weather_data["current_weather"]["windspeed"],
        "time": weather_data["current_weather"]["time"]
    }

