import os
import shutil
from typing import List
from datetime import datetime

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.concurrency import run_in_threadpool

# [Koreksi 1]: Import file_parser dihapus total dari sini
from app.services.hf_model_service import ml_pipeline_single_file 
from app.services.export_service import simpan_ke_docx

router = APIRouter(tags=["Pipeline & Summaries"])

UPLOAD_DIR = "temp_uploads"
GENERATED_DIR = "generated/docs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(GENERATED_DIR, exist_ok=True)

# ==============================================================================
# PIPELINE BATCH PROCESSING
# ==============================================================================
@router.post("/pipeline/batch")
async def process_batch_pipeline(
    files: List[UploadFile] = File(...),
    rasio_ringkas: float = Form(50.0, ge=20.0, le=80.0) 
):
    results = []
    rasio_desimal = float(rasio_ringkas) / 100.0

    for file in files:
        if not file.filename:
            continue

        # [Koreksi 2]: Pengamanan Path Traversal & Pencegahan file saling timpa
        safe_filename = os.path.basename(file.filename)
        unique_prefix = datetime.now().strftime("%H%M%S%f")
        file_path = os.path.join(UPLOAD_DIR, f"{unique_prefix}_{safe_filename}")
    
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            ml_result = await run_in_threadpool(
                ml_pipeline_single_file,
                path_input_file=file_path,
                rasio=rasio_desimal
            )
            
            if ml_result.get("status") == "success":
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                base_name = os.path.splitext(safe_filename)[0]
                docx_filename = f"{base_name}_ringkasan_{timestamp}.docx"
                docx_path = os.path.join(GENERATED_DIR, docx_filename)
                
                simpan_ke_docx(
                    ringkasan=ml_result["ringkasan"],
                    actions=ml_result["actions"],
                    stats=ml_result["stats"],
                    nama_file_sumber=safe_filename,
                    path_output_docx=docx_path
                )
                
                results.append({
                    "nama_file": safe_filename,
                    "status": "success",
                    "hasil_ringkasan_final": ml_result["ringkasan"],
                    "action_items": ml_result["actions"],
                    "audit_keamanan": ml_result.get("audit_keamanan", {
                        "kesimpulan": "Diproses AI",
                        "faithfulness_score": 0,
                        "hallucination_score": 0
                    }),
                    "download_url": f"/api/download/docs/{docx_filename}"
                })
            else:
                results.append({
                    "nama_file": safe_filename,
                    "status": "error",
                    "hasil_ringkasan_final": ml_result.get("message", "Gagal memproses dokumen.")
                })
                
        except Exception as e:
            results.append({
                "nama_file": safe_filename,
                "status": "error",
                "hasil_ringkasan_final": f"Error Internal: {str(e)}"
            })
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

    return {
        "status": "success",
        "results": results
    }

# ==============================================================================
# ROUTE DOWNLOAD FILE DOCX
# ==============================================================================
@router.get("/download/docs/{filename}")
async def download_document(filename: str):
    file_path = os.path.join(GENERATED_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File dokumen tidak ditemukan.")

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )