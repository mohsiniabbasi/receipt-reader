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
    fields = poller.result().documents[0].fields

    answer = {"date": "", "supplier": "", "amount": 0}
    if "TransactionDate" in fields:
        answer["date"] = str(fields["TransactionDate"].value_date)
    if "MerchantName" in fields:
        answer["supplier"] = fields["MerchantName"].content
    if "Total" in fields:
        answer["amount"] = fields["Total"].value_currency.amount
    return answer


with open("answers.csv") as file:
    rows = list(csv.DictReader(file))

correct = 0
total = 0
for row in rows:
    azure = read_with_azure("receipts/" + row["file"])
    print(row["file"])
    print("  right:", row["date"], row["supplier"], row["amount"])
    print("  azure:", azure["date"], azure["supplier"], azure["amount"])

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

print(f"Azure score: {correct} of {total} fields correct = {correct / total * 100:.0f}%")