from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.utils.file_utils import create_required_directories
from app.api.routes import health, summaries

# ==============================================================================
# LIFESPAN (SERVER EVENTS)
# ==============================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[SummaAI] Memulai server Backend...")
    create_required_directories()
    yield
    print("[SummaAI] Mematikan server Backend...")

# ==============================================================================
# INISIALISASI APLIKASI
# ==============================================================================
app = FastAPI(
    title="SummaAI Backend",
    description="API untuk pemrosesan ringkasan dokumen berbasis Model mT5-small",
    version="1.0.0",
    lifespan=lifespan
)

# ==============================================================================
# KONFIGURASI CORS
# ==============================================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", 
        "http://127.0.0.1:5173",
        "https://summaai.up.railway.app"
    ], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==============================================================================
# REGISTRASI ROUTER
# ==============================================================================
app.include_router(health.router, prefix="/api")
app.include_router(summaries.router, prefix="/api")