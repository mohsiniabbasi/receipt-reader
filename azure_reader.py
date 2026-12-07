import os
from dotenv import load_dotenv
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

load_dotenv()

client = DocumentIntelligenceClient(
    os.getenv("AZURE_DI_ENDPOINT"),
    AzureKeyCredential(os.getenv("AZURE_DI_KEY"))
)

with open("receipts/r05.jpg", "rb") as photo:
    poller = client.begin_analyze_document("prebuilt-receipt", photo)

result = poller.result()
receipt = result.documents[0]

merchant = receipt.fields["MerchantName"]
date = receipt.fields["TransactionDate"]
total = receipt.fields["Total"]

print("Supplier:", merchant.content, "| confidence", merchant.confidence)
print("Date:", date.value_date, "| confidence", date.confidence)
print("Date text:", date.content)
print("Amount:", total.value_currency.amount, "| confidence", total.confidence)