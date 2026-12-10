import azure.functions as func
import datetime
import json
import logging

app = func.FunctionApp()

@app.route(route="hello", auth_level=func.AuthLevel.ANONYMOUS)
def hello(req: func.HttpRequest) -> func.HttpResponse:
    name = req.params.get("name", "driver")
    logging.info(f"Hello was called")
    return func.HttpResponse(f"Hello, {name}, your receipt function is running")