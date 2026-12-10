import azure.functions as func
import datetime
import json
import logging
import io
import os
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

app = func.FunctionApp()

@app.route(route="hello", auth_level=func.AuthLevel.ANONYMOUS)
def hello(req: func.HttpRequest) -> func.HttpResponse:
    name = req.params.get("name", "driver")
    logging.info(f"Hello was called")
    return func.HttpResponse(f"Hello, {name}, your receipt function is running")

@app.blob_trigger(arg_name="photo", path="receipts/{name}", connection="AzureWebJobsStorage", source=func.BlobSource.EVENT_GRID)
@app.blob_output(arg_name="result", path="results/{name}.json", connection="AzureWebJobsStorage")
def read_receipt(photo: func.InputStream, result: func.Out[str]):
    logging.info(f"New receipt: {photo.name}, {photo.length} bytes")

    client = DocumentIntelligenceClient(
        os.getenv("AZURE_DI_ENDPOINT"),
        AzureKeyCredential(os.getenv("AZURE_DI_KEY"))
    )
    poller = client.begin_analyze_document("prebuilt-receipt", io.BytesIO(photo.read()))
    fields = poller.result().documents[0].fields

    answer = {"file": photo.name, "date": "", "supplier": "", "amount": 0, "review": False}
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

    result.set(json.dumps(answer))
    logging.info(f"Saved result: {answer}")