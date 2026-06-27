from fastapi import APIRouter
from datetime import datetime

router = APIRouter(
    prefix="/health",
    tags=["Health Check"]
)

@router.get("/")
async def health_check():
    """
    Endpoint ringan untuk mengecek status server.
    Sangat berguna untuk load balancer atau layanan ping uptime.
    """
    return {
        "status": "success",
        "message": "Backend SummaAI berjalan normal!",
        "service": "SummaAI ML API",
        "timestamp": datetime.now().isoformat()
    }