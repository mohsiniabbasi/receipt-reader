from fastapi import FastAPI, UploadFile
from dotenv import load_dotenv
import os
import requests
import base64
import json
import sqlite3
import datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator, ValidationError

load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")

os.makedirs("saved_photos", exist_ok=True)

db = sqlite3.connect(os.getenv("RECEIPTS_DB", "receipts.db"), check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS receipts (date TEXT, supplier TEXT, amount REAL, category TEXT, photo TEXT)")

class Receipt(BaseModel):
    date: datetime.date
    supplier: str
    amount: float = Field(gt=0)
    category: Literal["fuel", "repairs", "parking", "car_wash", "insurance", "other"]

    @field_validator("date")
    @classmethod
    def date_is_sensible(cls, value):
        today = datetime.date.today()
        if value > today:
            raise ValueError("date is in the future")
        if value < today - datetime.timedelta(days=730):
            raise ValueError("date is more than 2 years old")
        return value

def read_receipt(data, mime_type):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    headers = {"x-goog-api-key": gemini_key}
    photo = base64.b64encode(data).decode()
    today = datetime.date.today()
    prompt = (f"Today is {today}. Read this UK receipt. Reply with ONE JSON object only (never a list), with these keys: "
              "date (YYYY-MM-DD), supplier, amount (the total as a number), category. "
              "Rules: the receipt is recent, from the last 2 years, so check the year carefully: faint print can make 2026 look like 2020. "
              "If the date appears more than once on the receipt, use the clearest one. "
              "For the amount, check it adds up: NET + VAT = TOTAL in the VAT summary. Faint print can make 6 look like 8. "
              "The amount is the full total of the sale, even if part was paid with points. "
              "Category must be one of: fuel, repairs, parking, car_wash, insurance, other. Tyres, parts and servicing are repairs.")
    body = {
        "contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": mime_type, "data": photo}}
        ]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0}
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
    photo_name = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + file.filename
    with open("saved_photos/" + photo_name, "wb") as photo_file:
        photo_file.write(data)
    answer = read_receipt(data, file.content_type)
    try:
        receipt = Receipt.model_validate_json(answer)
    except ValidationError as error:
        problems = []
        for problem in error.errors():
            problems.append(problem["msg"])
        return {"ok": False, "gemini_said": json.loads(answer), "problems": problems}
    return {"ok": True, "receipt": receipt, "photo": photo_name}

@app.post("/confirm")
def confirm(receipt: Receipt, photo: str):
    if not os.path.exists("saved_photos/" + photo):
        return {"saved": False, "problem": "photo not found"}
    db.execute("INSERT INTO receipts (date, supplier, amount, category, photo) VALUES (?, ?, ?, ?, ?)",
               (str(receipt.date), receipt.supplier, receipt.amount, receipt.category, photo))
    db.commit()
    return {"saved": True}