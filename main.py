from fastapi import FastAPI, UploadFile

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Receipt reader is running"}

@app.post("/upload")
def upload(file: UploadFile):
    data = file.file.read()
    return {"filename": file.filename, "size": len(data), "type": file.content_type}