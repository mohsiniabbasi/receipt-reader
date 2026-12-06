# Receipt Reader

Take a photo of a UK receipt. An AI model reads the date, supplier, amount and category, Python checks the answer, and the receipt is saved only after you confirm it, linked to the original photo as tax evidence.

I built it for my own expenses as a self-employed driver. It is Portfolio Project 2; Project 1 is the [income tracker](https://github.com/mohsiniabbasi/python-income-tracker) it is meant to feed.

## How it works

```
photo ──► /upload ──► photo saved first (evidence)
                 ──► Gemini reads it, replies in JSON
                 ──► Pydantic checks the JSON
                 ──► you see the result (nothing saved yet)

you check or correct it ──► /confirm ──► checked again ──► saved in SQLite, linked to the photo
```

- **The photo is saved before the AI is called**, so the evidence is kept even if the AI fails.
- **The AI suggests, you decide.** `/upload` never writes to the database. `/confirm` does, and only if the photo really exists.
- **The AI's answer is never trusted as it is.** A Pydantic model refuses a date in the future or more than 2 years old, an amount of zero or less, and any category outside a fixed list (fuel, repairs, parking, car_wash, insurance, other).

## Measured accuracy

`score.py` runs every receipt in the test set through the reader and compares each field with an answer key written by hand. These are real runs on 8 of my own receipts (32 fields):

| Run | Change | Fields correct |
|---|---|---|
| 1 | Starting point (gemini-2.5-flash-lite) | 23 / 32 = 72% |
| 2 | Temperature 0, so the same receipt gives the same answer | 25 / 32 = 78% |
| 3 | Better prompt: today's date, "faint 2026 can look like 2020", NET + VAT = TOTAL, tyres count as repairs | 27 / 32 = 84% |
| 4 | Model gemini-2.5-flash | **31 / 32 = 97%** |

Most early mistakes were faint print: years read as 2020 instead of 2026, and a 6 read as an 8. The one miss left is an amount (£56.02 read as £58.02).

**Honest caveat:** the prompt was improved using the same 8 receipts it is scored on, so 97% is optimistic. The next step is a bigger test set of 30–50 receipts.

## Privacy

Real receipts, their answer key, the saved photos and the database are all in `.gitignore` and never leave my PC. The `samples` folder holds 3 made-up receipts (fictional businesses, stamped SAMPLE) so you can try it.

## Run it

```
python -m pip install fastapi uvicorn python-multipart requests python-dotenv pydantic
```

Create a `.env` file with your own key:

```
GEMINI_API_KEY=your-key-here
```

Start the server:

```
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs, use **POST /upload** with a photo from `samples`, then send the result to **POST /confirm** with the `photo` name it returned.

## Files

| File | What it does |
|---|---|
| `main.py` | FastAPI app: `/upload`, `/confirm`, the Gemini call and the Pydantic model |
| `score.py` | Accuracy script: scores the reader against the answer key |
| `samples/` | 3 made-up receipts and their answers |

## What I learned

- FastAPI routes, file uploads, and how a JSON body and a query parameter reach a function
- Sending an image to an AI model (base64) and asking for JSON back
- Checking AI output with Pydantic instead of trusting it
- Measuring an AI feature with a fixed test set, changing one thing at a time, and writing down before and after
- Keeping evidence and private data out of a public repo

## Next

- Grow the test set to 30–50 receipts and re-score
- Ask for net and VAT too, and let Python check net + VAT = total
- Let `score.py` score the `samples` folder
- Send confirmed receipts into the income tracker as expenses
