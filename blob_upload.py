import os
import datetime
from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient

load_dotenv()

service = BlobServiceClient.from_connection_string(os.getenv("AZURE_STORAGE_CONNECTION_STRING"))
container = service.get_container_client("receipts")

name = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "-r02.jpg" 
with open("receipts/r02.jpg", "rb") as photo:
    container.upload_blob(name, photo)

for blob in container.list_blobs():
    print(blob.name, blob.size)