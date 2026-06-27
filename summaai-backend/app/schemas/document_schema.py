from pydantic import BaseModel
from typing import List, Optional

# SCHEMA UPLOAD DASAR
class UploadResponse(BaseModel):
    filename: str
    content_type: str
    size: int
    path: str

# SCHEMA METRIK & AUDIT AI
class AuditKeamanan(BaseModel):
    kesimpulan: str
    faithfulness_score: int
    hallucination_score: int

# SCHEMA HASIL PEMROSESAN DOKUMEN (BATCH PIPELINE)
class DocumentResult(BaseModel):
    nama_file: str
    status: str
    hasil_ringkasan_final: str
    action_items: Optional[List[str]] = None
    audit_keamanan: Optional[AuditKeamanan] = None
    download_url: Optional[str] = None

class PipelineBatchResponse(BaseModel):
    status: str
    results: List[DocumentResult]