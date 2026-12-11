from fastapi import APIRouter
router = APIRouter()

@router.get("/metrics")
def get_metrics():
    return {"message": "Metrics API is ready"}