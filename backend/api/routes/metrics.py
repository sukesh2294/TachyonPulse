
from fastapi import APIRouter
from backend.services.profile_processor import process_profile
router=APIRouter()

@router.get("/metrics")
def get_metrics():
    profile_data = [
    {"function": "fetch_data", "samples": 20},
    {"function": "process_data", "samples": 50},
    {"function": "fetch_data", "samples": 30},
    {"function": "process_data", "samples": 100},
    {"function": "send_response", "samples": -10},
    {"function": "", "samples": 40}
]
    result =process_profile(profile_data)
    return result