from fastapi import APIRouter

router = APIRouter()

sessions = []


@router.get("/sessions")
def get_sessions():
    return sessions