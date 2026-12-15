from pathlib import Path
from fastapi import FastAPI, File, UploadFile
from fastapi.staticfiles import StaticFiles

from database.utils.media_upload_flow import MEDIA_DIR, upload_media

app = FastAPI(title="SY OLE Morocco-Security - Media Upload Test")

app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")


@app.post("/test-upload")
async def test_upload_endpoint(file: UploadFile = File(...)):
    return await (upload_media
                  (file))
@app.get("/")
def root():
    return {"status": "ok", "upload_endpoint": "/test-upload", "docs": "/docs"}