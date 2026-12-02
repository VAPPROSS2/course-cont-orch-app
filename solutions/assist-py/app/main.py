[Reading 250 lines from start (total: 250 lines, 0 remaining)]

from datetime import datetime, timezone
import json
import os
import socket

import httpx
import psycopg2
import redis
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="Personal Assistant")

OWNER = os.getenv("APP_OWNER", "anonymous")
SECRET_KEY = os.getenv("APP_SECRET", "default_secret")
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
CACHE_TTL = int(os.getenv("CACHE_TTL", "120"))
PORT = int(os.getenv("PORT", "5448"))

redis_client = redis.from_url(REDIS_URL, decode_responses=True) if REDIS_URL else None
memory_notes: list[str] = []


class Note(BaseModel):
    text: str


def open_database():
    if not DATABASE_URL:
        return None
    return psycopg2.connect(DATABASE_URL, connect_timeout=5)


def ensure_notes_table(connection):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id BIGSERIAL PRIMARY KEY,
                owner TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )


def database_is_healthy() -> bool:
    if not DATABASE_URL:
        return True
    connection = None
    try:
        connection = open_database()
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return True
    except Exception:
        return False
    finally:
        if connection:
            connection.close()


def redis_is_healthy() -> bool:
    if not redis_client:
        return True
    try:
        return bool(redis_client.ping())
    except redis.exceptions.RedisError:
        return False


@app.get("/")
async def root():
    return {
        "message": f"Hello, {OWNER}!",
        "service": "personal-assistant",
        "version": "3.0",
        "hostname": socket.gethostname(),
        "server_time": datetime.now(timezone.utc).isoformat(),
        "endpoints": ["/me", "/notes", "/weather/{city}", "/secret/{key}", "/health", "/cache/stats"],
    }


@app.get("/health")
async def health():
    db_ok = database_is_healthy()
    redis_ok = redis_is_healthy()
    healthy = db_ok and redis_ok
    result = {
        "status": "healthy" if healthy else "unhealthy",
        "owner": OWNER,
        "database": db_ok,
        "redis": redis_ok if redis_client else None,
    }
    if not healthy:
        return JSONResponse(status_code=503, content=result)
    return result


@app.get("/me")
async def me():
    return {
        "owner": OWNER,
        "secret_prefix": SECRET_KEY[:6] if SECRET_KEY != "default_secret" else "NOT_SET",
    }


@app.get("/secret/{key}")
async def secret(key: str):
    if key == SECRET_KEY:
        return {"flag": f"LAB2_SUCCESS_{OWNER.upper()}", "message": "The secret key is correct!"}
    return {"error": "The secret key is incorrect", "hint": "Check the APP_SECRET environment variable"}


WEATHER_CODES: dict[int, str] = {
    0: "Clear", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle",
    53: "Drizzle", 55: "Dense drizzle", 61: "Slight rain",
    63: "Rain", 65: "Heavy rain", 71: "Slight snow",
    73: "Snow", 75: "Heavy snow", 80: "Rain showers",
    81: "Heavy rain showers", 82: "Violent rain showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail",
    99: "Heavy thunderstorm with hail",
}


@app.get("/weather/{city}")
async def weather(city: str):
    cache_key = f"weather:{OWNER}:{city.lower()}"
    if redis_client:
        try:
            cached = redis_client.get(cache_key)
            if cached:
                result = json.loads(cached)
                result["source"] = "cache"
                return result
        except redis.exceptions.RedisError:
            pass

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            geo_response = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1, "language": "en"},
            )
            geo_response.raise_for_status()
            geo_data = geo_response.json()
            if not geo_data.get("results"):
                return {"error": f"City '{city}' not found"}

            location = geo_data["results"][0]
            latitude = location["latitude"]
            longitude = location["longitude"]
            weather_response = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
                },
            )
            weather_response.raise_for_status()
            current = weather_response.json()["current"]
            code = current.get("weather_code", -1)
            result = {
                "city": location.get("name", city),
                "country": location.get("country", ""),
                "coordinates": {"lat": latitude, "lon": longitude},
                "temperature_c": current["temperature_2m"],
                "humidity_pct": current["relative_humidity_2m"],
                "wind_km_h": current["wind_speed_10m"],
                "condition": WEATHER_CODES.get(code, f"Code {code}"),
                "source": "api",
            }
            if redis_client:
                try:
                    redis_client.setex(cache_key, CACHE_TTL, json.dumps(result))
                except redis.exceptions.RedisError:
                    pass
            return result
    except Exception as error:
        return {"error": f"Failed to get weather: {type(error).__name__}: {error}"}


@app.get("/cache/stats")
async def cache_stats():
    if not redis_client:
        return {"owner": OWNER, "ttl_seconds": CACHE_TTL, "cached_count": 0, "cached_cities": []}
    try:
        keys = redis_client.keys(f"weather:{OWNER}:*")
        return {
            "owner": OWNER,
            "ttl_seconds": CACHE_TTL,
            "cached_count": len(keys),
            "cached_cities": sorted(key.split(":")[-1] for key in keys),
        }
    except redis.exceptions.RedisError as error:
        raise HTTPException(status_code=503, detail=f"Redis is unavailable: {error}")


@app.post("/notes")
async def create_note(note: Note):
    if not DATABASE_URL:
        memory_notes.append(note.text)
        return {"status": "saved", "note_id": len(memory_notes) - 1, "total": len(memory_notes)}

    connection = None
    try:
        connection = open_database()
        with connection:
            ensure_notes_table(connection)
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO notes (owner, text) VALUES (%s, %s) RETURNING id",
                    (OWNER, note.text),
                )
                note_id = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM notes WHERE owner = %s", (OWNER,))
                total = cursor.fetchone()[0]
        return {"status": "saved", "note_id": note_id, "total": total}
    except Exception as error:
        raise HTTPException(status_code=503, detail=f"Database is unavailable: {error}")
    finally:
        if connection:
            connection.close()


@app.get("/notes")
async def list_notes():
    if not DATABASE_URL:
        return {"notes": memory_notes, "count": len(memory_notes)}

    connection = None
    try:
        connection = open_database()
        with connection:
            ensure_notes_table(connection)
            with connection.cursor() as cursor:
                cursor.execute("SELECT text FROM notes WHERE owner = %s ORDER BY id", (OWNER,))
                notes = [row[0] for row in cursor.fetchall()]
        return {"notes": notes, "count": len(notes)}
    except Exception as error:
        raise HTTPException(status_code=503, detail=f"Database is unavailable: {error}")
    finally:
        if connection:
            connection.close()

[executed on device: HOME-PC (e6e0ac5b-fa1d-4b2a-ae2e-d82fd4bf130e)]