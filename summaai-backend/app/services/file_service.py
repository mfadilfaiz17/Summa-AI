import os
import shutil
from fastapi import UploadFile

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

DEFAULT_UPLOAD_DIR = "temp_uploads"
os.makedirs(DEFAULT_UPLOAD_DIR, exist_ok=True)

async def save_uploaded_file(file: UploadFile, target_dir: str = DEFAULT_UPLOAD_DIR) -> dict:
    """
    Menyimpan file yang diunggah ke disk server secara efisien (streaming/chunking).
    Aman untuk file berukuran besar karena tidak membebani RAM (OOM-safe).
    """
    ext = os.path.splitext(file.filename)[1].lower()
    
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Format file tidak diizinkan: '{ext}'. Hanya mendukung PDF, DOCX, dan TXT.")

    file_path = os.path.join(target_dir, file.filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    finally:
        file.file.close()

    file_size = os.path.getsize(file_path)

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": file_size,
        "path": file_path
    }