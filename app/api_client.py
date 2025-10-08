# app/api_client.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()  # baca file .env

API_URL = os.getenv("API_URL")
API_KEY = os.getenv("API_KEY")

def call_api(prompt: str):
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": API_KEY
    }
    payload = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }
    response = requests.post(API_URL, headers=headers, json=payload)
    if response.status_code == 200:
        data = response.json()
        try:
             # Ambil teks jawaban dari LLM
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError):
            return "Terjadi kesalahan. Tidak bisa mengambil jawaban."
    return f"Error: {response.text}"

