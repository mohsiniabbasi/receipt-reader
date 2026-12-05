import csv
import json
from main import read_receipt

with open("answers.csv") as file:
    rows = list(csv.DictReader(file))

correct = 0
total = 0
for row in rows:
    with open("receipts/" + row["file"], "rb") as photo:
        data = photo.read()
    gemini = json.loads(read_receipt(data, "image/jpeg"))
    if type(gemini) == list:
        gemini = gemini[0]
    print(row["file"])
    print("  right: ", row["date"], row["supplier"], row["amount"], row["category"])
    print("  gemini:", gemini["date"], gemini["supplier"], gemini["amount"], gemini["category"])

    checks = {
        "date": row["date"] == gemini["date"],
        "supplier": row["supplier"].lower() in gemini["supplier"].lower(),
        "amount": round(float(row["amount"]), 2) == round(float(gemini["amount"]), 2),
        "category": row["category"] == gemini["category"],
    }
    for field, ok in checks.items():
        total = total + 1
        if ok:
            correct = correct + 1
        else:
            print("    WRONG:", field)

print(f"Score: {correct} of {total} fields correct = {correct / total * 100:.0f}%")