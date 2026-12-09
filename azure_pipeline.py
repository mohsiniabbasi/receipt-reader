import csv
from pydantic import ValidationError
from main import Receipt
from score_azure import read_with_azure
from azure_llm import pick_category

def read_receipt_azure(path):
    fields = read_with_azure(path)
    category = pick_category(fields["text"])
    try:
        receipt = Receipt(date=fields["date"], supplier=fields["supplier"], amount=fields["amount"], category=category)
    except ValidationError as error:
        problems = []
        for problem in error.errors():
            problems.append(problem["msg"])
        return {"ok": False, "azure_said": fields, "category": category, "problems": problems}
    return {"ok": True, "receipt": receipt, "review": fields["review"]}

if __name__ == "__main__":
    with open("answers.csv") as file:
        rows = list(csv.DictReader(file))

    right = 0
    for row in rows:
        fields = read_with_azure("receipts/" + row["file"])
        category = pick_category(fields["text"])
        print(row["file"], fields["supplier"], "->", category, "| right:", row["category"])
        if category == row["category"]:
            right = right + 1

    print(f"Category: {right} of {len(rows)} correct")