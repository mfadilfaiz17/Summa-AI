import os
import csv
from langdetect import detect, LangDetectException

# ==============================================================================
# KONFIGURASI PATH DATA
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEXICON_PATH = os.path.join(BASE_DIR, "data", "colloquial-indonesian-lexicon.csv")
KBBI_PATH = os.path.join(BASE_DIR, "data", "list_KBBI.txt")

kamus_gaul = {}
set_kbbi = set() 

def muat_data_bahasa():
    """Memuat Lexicon dan daftar KBBI ke dalam memori saat server menyala."""
    if os.path.exists(LEXICON_PATH):
        try:
            with open(LEXICON_PATH, mode='r', encoding='utf-8') as file:
                reader = csv.reader(file)
                next(reader, None) # Lewati header
                for baris in reader:
                    if len(baris) >= 2:
                        kamus_gaul[baris[0].strip().lower()] = baris[1].strip().lower()
            print(f"[SummaAI] Berhasil memuat {len(kamus_gaul):,} kata dari Lexicon CSV.")
        except Exception as e:
            print(f"[ERROR] Gagal membaca kamus Lexicon: {str(e)}")
    else:
        print(f"[WARNING] File lexicon tidak ditemukan di {LEXICON_PATH}!")

    if os.path.exists(KBBI_PATH):
        try:
            with open(KBBI_PATH, mode='r', encoding='utf-8') as file:
                for line in file:
                    kata = line.strip().lower()
                    if kata:
                        set_kbbi.add(kata)
            print(f"[SummaAI] Berhasil memuat {len(set_kbbi):,} kata baku dari KBBI TXT.")
        except Exception as e:
            print(f"[ERROR] Gagal membaca list KBBI: {str(e)}")
    else:
        print(f"[WARNING] File KBBI tidak ditemukan di {KBBI_PATH}!")

muat_data_bahasa()

# ==============================================================================
# FUNGSI PEMBERSIHAN TEKS
# ==============================================================================
def bersihkan_teks_baku(teks: str) -> str:
    """
    Membersihkan teks dari bahasa slang, dengan deteksi bahasa otomatis.
    Daftar KBBI siap digunakan untuk validasi tingkat lanjut di masa depan.
    """
    if not kamus_gaul or not teks.strip():
        return teks
        
    try:
        # Deteksi bahasa dari 1000 karakter pertama agar sangat cepat
        bahasa_terdeteksi = detect(teks[:1000])
    except LangDetectException:
        bahasa_terdeteksi = "unknown"
        
    if bahasa_terdeteksi != 'id':
        print(f"[SummaAI Cleaner] Dokumen bahasa asing ('{bahasa_terdeteksi}'). Bypass KBBI.")
        return teks
        
    print("[SummaAI Cleaner] Dokumen Bahasa Indonesia terdeteksi. Merapikan teks...")
    kata_kata = teks.split()
    kata_bersih = []
    
    for kata in kata_kata:
        kata_lower = kata.lower()
        
        if kata_lower in kamus_gaul:
            kata_bersih.append(kamus_gaul[kata_lower])
        else:
            kata_bersih.append(kata)
    
    return " ".join(kata_bersih)