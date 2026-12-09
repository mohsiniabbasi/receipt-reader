import os
import csv
from dotenv import load_dotenv
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

load_dotenv()

client = DocumentIntelligenceClient(
    os.getenv("AZURE_DI_ENDPOINT"),
    AzureKeyCredential(os.getenv("AZURE_DI_KEY"))
)

def read_with_azure(path):
    with open(path, "rb") as photo:
        poller = client.begin_analyze_document("prebuilt-receipt", photo)
    result = poller.result()
    fields = result.documents[0].fields

    answer = {"date": "", "supplier": "", "amount": 0, "review": False}
    answer["text"] = result.content
    if "TransactionDate" in fields:
        answer["date"] = str(fields["TransactionDate"].value_date)
    if "MerchantName" in fields:
        answer["supplier"] = fields["MerchantName"].content
    if "Total" in fields:
        answer["amount"] = fields["Total"].value_currency.amount
    for name in ["TransactionDate", "MerchantName", "Total"]:
        if name not in fields or fields[name].confidence < 0.9:
            answer["review"] = True
    if answer["date"] in ["", "None"]:
        answer["review"] = True
    
    return answer


if __name__ == "__main__":
    with open("answers.csv") as file:
        rows = list(csv.DictReader(file))

    correct = 0
    total = 0
    caught = 0
    extra = 0
    wrong = 0

    for row in rows:
        azure = read_with_azure("receipts/" + row["file"])
        print(row["file"])
        print("  right:", row["date"], row["supplier"], row["amount"])
        print("  azure:", azure["date"], azure["supplier"], azure["amount"])
        print("  review:", azure["review"])

        checks = {
            "date": row["date"] == azure["date"],
            "supplier": row["supplier"].lower() in azure["supplier"].lower(),
            "amount": round(float(row["amount"]), 2) == round(float(azure["amount"]), 2),
        }
        for field, ok in checks.items():
            total = total + 1
            if ok:
                correct = correct + 1
            else:
                print("    WRONG:", field)

        all_right = all(checks.values())
        if not all_right:
            wrong = wrong + 1
            if azure["review"]:
                caught = caught + 1
        elif azure["review"]:
            extra = extra + 1

    print(f"Azure score: {correct} of {total} fields correct = {correct / total * 100:.0f}%")
    print(f"Caught for review: {caught} of {wrong} wrong receipts")
    print(f"Extra work: {extra} of {len(rows) - wrong} right receipts flagged")
