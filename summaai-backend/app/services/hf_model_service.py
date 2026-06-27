import os
import re
from dotenv import load_dotenv
from huggingface_hub import InferenceClient, InferenceTimeoutError

from app.services.file_parser import parse_document
from app.services.text_cleaner import bersihkan_teks_baku

# ==============================================================================
# INISIALISASI CLOUD API (MURNI HTTP REQUESTS & ANTI-CRASH)
# ==============================================================================
load_dotenv()
hf_token = os.getenv("HF_TOKEN")

MODEL_ID = os.getenv("HF_MODEL_ID", "zoraaa17/mt5-small")
HF_PROVIDER = os.getenv("HF_PROVIDER")

REQUEST_TIMEOUT = int(os.getenv("HF_REQUEST_TIMEOUT", "60"))

client_kwargs = {"token": hf_token, "timeout": REQUEST_TIMEOUT}
if HF_PROVIDER:
    client_kwargs["provider"] = HF_PROVIDER

hf_client = InferenceClient(**client_kwargs)

print(f"[SummaAI] Menghubungkan via Hugging Face InferenceClient ke model: {MODEL_ID}")
print(f"[SummaAI] Timeout: {REQUEST_TIMEOUT}s | Token terdeteksi: {bool(hf_token)}")


# ==============================================================================
# KONFIGURASI RASIO PER CHUNK
# ==============================================================================
def hitung_target_per_chunk(jumlah_kata_total: int, rasio: float, jumlah_chunk: int) -> dict:
    target_kata_total = int(jumlah_kata_total * rasio)
    target_kata_per_chunk = max(10, target_kata_total // max(1, jumlah_chunk))
    
    estimated_tokens_per_chunk = int(target_kata_per_chunk * 1.3)
    max_tokens = min(max(estimated_tokens_per_chunk, 30), 512) 
    min_tokens = int(max_tokens * 0.3)
    
    return {
        "max_new_tokens": max_tokens,
        "min_length": min_tokens,
        "target_kata_total": target_kata_total,
        "label": f"Rasio {int(rasio * 100)}%"
    }


def smart_chunking(text: str, max_chars: int = 3000) -> list:
    words = text.split()
    chunks = []
    current_chunk = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) + 1 > max_chars:
            chunks.append(" ".join(current_chunk))
            current_chunk = [word]
            current_length = len(word)
        else:
            current_chunk.append(word)
            current_length += len(word) + 1
            
    if current_chunk:
        chunks.append(" ".join(current_chunk))
        
    return chunks


def extract_action_items_dummy(summary_text: str) -> list:
    actions = []
    keywords = r'\b(harus|wajib|perlu|segera|lakukan|pastikan|evaluasi|jadwalkan|hubungi|buat)\b'
    
    kalimat_list = summary_text.split('.')
    for kalimat in kalimat_list:
        kalimat = kalimat.strip()
        if len(kalimat) > 10 and re.search(keywords, kalimat.lower()):
            actions.append(kalimat + ".")
            
    return list(dict.fromkeys(actions))


# ==============================================================================
# PIPELINE UTAMA (MURNI HTTP REQUESTS)
# ==============================================================================
def ml_pipeline_single_file(path_input_file: str, rasio: float) -> dict:
    try:
        print(f"[SummaAI] Memproses file: {os.path.basename(path_input_file)}")
        
        isi_teks_mentah = parse_document(path_input_file)
        isi_teks_mentah = bersihkan_teks_baku(isi_teks_mentah)
        
        jumlah_kata_sumber = len(isi_teks_mentah.split())
        if jumlah_kata_sumber < 10:
            return {"status": "error", "message": "Dokumen terlalu pendek atau tidak terbaca."}

        potongan_teks_list = smart_chunking(isi_teks_mentah, max_chars=3000)
        jumlah_chunk = len(potongan_teks_list)
        
        target_config = hitung_target_per_chunk(jumlah_kata_sumber, rasio, jumlah_chunk)
        print(f"[SummaAI] Target: {target_config['label']} | Chunks: {jumlah_chunk}")

        ringkasan_parsial_list = []
        for i, chunk in enumerate(potongan_teks_list):
            print(f"[DEBUG] Menembak API Hugging Face (Chunk {i+1}/{jumlah_chunk})...")

            try:
                hasil_chunk = hf_client.summarization(
                    chunk,
                    model=MODEL_ID,
                    generate_parameters={
                        "max_new_tokens": target_config["max_new_tokens"],
                        "min_length": target_config["min_length"],
                        "repetition_penalty": 1.2,
                        "do_sample": False,
                    },
                    clean_up_tokenization_spaces=True,
                )

                if isinstance(hasil_chunk, dict):
                    ringkasan_text = hasil_chunk.get("summary_text", "") or hasil_chunk.get("generated_text", "")
                else:
                    ringkasan_text = getattr(hasil_chunk, "summary_text", "") or getattr(hasil_chunk, "generated_text", "")

                if not ringkasan_text:
                    print(f"[ERROR] Respons summarization kosong untuk chunk {i+1}")
                    continue

                ringkasan_parsial_list.append(ringkasan_text.strip())
            except Exception as chunk_error:
                return {
                    "status": "error",
                    "message": f"Kegagalan sistem AI pada chunk {i+1}: {str(chunk_error)}"
                }

        ringkasan_final = re.sub(r'\s+', ' ', " ".join(ringkasan_parsial_list)).strip()
        jumlah_kata_ringkasan = len(ringkasan_final.split())
        rasio_aktual = round((jumlah_kata_ringkasan / jumlah_kata_sumber) * 100, 1)

        action_items = extract_action_items_dummy(ringkasan_final)
        print("[SummaAI] Selesai memproses dokumen!")

        return {
            "status": "success",
            "ringkasan": ringkasan_final,
            "actions": action_items,
            "stats": {
                "kata_asli": jumlah_kata_sumber,
                "kata_ringkasan": jumlah_kata_ringkasan,
                "rasio_aktual": rasio_aktual,
                "mode": target_config["label"]
            }
        }

    except InferenceTimeoutError:
        return {"status": "error", "message": "Waktu koneksi habis (Timeout). Server Hugging Face terlalu lama merespons."}
    except Exception as e:
        import traceback
        print(f"[ERROR ML PIPELINE CRITICAL]: {str(e)}")
        traceback.print_exc()
        return {"status": "error", "message": f"Kegagalan sistem AI: {str(e)}"}