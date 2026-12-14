
from fastapi import APIRouter
from backend.services.profile_processor import process_profile
router=APIRouter()

@router.get("/metrics")
def get_metrics():
    profile_data = [
        {"function":"fetch_data", "samples": 60},
        {"function":"process_data", "samples": 30},
        {"function":"send_response", "samples": 10}
    ]
    result =process_profile(profile_data)
    return result