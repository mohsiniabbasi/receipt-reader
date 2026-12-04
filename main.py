from fastapi import FastAPI, UploadFile
from dotenv import load_dotenv
import os
import requests
import base64
import json

load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")

def read_receipt(data, mime_type):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"
    headers = {"x-goog-api-key": gemini_key}
    photo = base64.b64encode(data).decode()
    prompt = "Read this receipt. Reply with JSON only, with these keys: date (YYYY-MM-DD), supplier, amount (the total paid as a number), category (one of: fuel, repairs, parking, car_wash, insurance, other)."
    body = {
        "contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": mime_type, "data": photo}}
        ]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    response = requests.post(url, headers=headers, json=body)
    answer = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    return answer

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Receipt reader is running"}

@app.post("/upload")
def upload(file: UploadFile):
    data = file.file.read()
    answer = read_receipt(data, file.content_type)
    return json.loads(answer)