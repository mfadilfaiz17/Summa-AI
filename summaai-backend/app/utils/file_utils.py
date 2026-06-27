import os

# ==============================================================================
# KONFIGURASI DIREKTORI SISTEM
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) 
ROOT_DIR = os.path.dirname(BASE_DIR) 

UPLOAD_DIR = os.path.join(ROOT_DIR, "temp_uploads")
GENERATED_DOCS_DIR = os.path.join(ROOT_DIR, "generated", "docs")

def create_required_directories():
    """
    Fungsi ini akan membuat semua folder yang dibutuhkan sistem sekaligus.
    Sangat disarankan untuk dipanggil satu kali saat FastAPI pertama kali menyala (di main.py).
    """
    directories = [
        UPLOAD_DIR,
        GENERATED_DOCS_DIR
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"[SummaAI System] Direktori dicek/dibuat: {directory}")

def cleanup_file_aman(file_path: str):
    """
    Fungsi utilitas untuk menghapus file sementara dengan aman.
    Mencegah aplikasi crash jika file tiba-tiba tidak ditemukan atau sedang di-lock oleh Windows.
    """
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"[SummaAI Warning] Gagal menghapus file sampah {file_path}: {str(e)}")