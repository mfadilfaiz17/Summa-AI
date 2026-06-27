import os
import fitz
from docx import Document

# ==============================================================================
# FUNGSI ROUTER UTAMA
# ==============================================================================
def parse_document(file_path: str) -> str:
    """
    Fungsi pendeteksi ekstensi.
    WAJIB mengembalikan string murni agar bisa langsung dipotong oleh Tokenizer mT5.
    """
    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return parse_pdf(file_path)
    elif extension == ".docx":
        return parse_docx(file_path)
    elif extension == ".txt":
        return parse_txt(file_path)
    else:
        raise ValueError(f"Format file tidak didukung: {extension}")

# ==============================================================================
# FUNGSI PARSER SPESIFIK
# ==============================================================================
def parse_pdf(file_path: str) -> str:
    """Membaca teks dari PDF menggunakan context manager (OOM Safe)."""
    full_text = []
    
    with fitz.open(file_path) as document:
        for page in document:
            text = page.get_text()
            if text.strip():
                full_text.append(text.strip())
                
    return "\n".join(full_text)

def parse_docx(file_path: str) -> str:
    """Membaca teks dari Word (DOCX), mengabaikan paragraf kosong dan spasi berlebih."""
    document = Document(file_path)
    paragraphs = []
    
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text: 
            paragraphs.append(text)
            
    return "\n".join(paragraphs)

def parse_txt(file_path: str) -> str:
    """Membaca TXT dengan fallback encoding ganda agar tidak crash."""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    except UnicodeDecodeError:
        with open(file_path, "r", encoding="latin-1") as file:
            return file.read()