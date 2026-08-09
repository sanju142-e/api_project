from fastapi import FastAPI, Header, HTTPException
from dotenv import load_dotenv
import sqlite3
import os

load_dotenv()

API_KEY = os.getenv("API_KEY")
DB_FILE = "phone_index.db"

app = FastAPI(title="SiriDemo2026 API")


def check_api_key(x_api_key):
    if not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="API_KEY is not configured"
        )

    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )


@app.get("/")
def home():
    return {
        "status": "online",
        "api": "SiriDemo API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": os.path.exists(DB_FILE)
    }


@app.get("/search")
def search(
    phone: str,
    x_api_key: str = Header(None)
):
    check_api_key(x_api_key)

    phone = phone.strip()

    if not phone.isdigit():
        raise HTTPException(
            status_code=400,
            detail="Phone number must contain digits only"
        )

    if not os.path.exists(DB_FILE):
        raise HTTPException(
            status_code=500,
            detail="phone_index.db not found"
        )

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row

    try:
        row = conn.execute(
            """
            SELECT
                name,
                mobile_number,
                address,
                city,
                pincode
            FROM records
            WHERE mobile_number = ?
            LIMIT 1
            """,
            (phone,)
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        return {
            "status": "not_found"
        }

    return {
        "status": "found",
        "name": row["name"],
        "mobile_number": row["mobile_number"],
        "address": row["address"],
        "city": row["city"],
        "pincode": row["pincode"]
    }