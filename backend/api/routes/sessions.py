from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

sessions = []
class SessionCreate(BaseModel):
    pid: int


@router.get("/sessions")
def get_sessions():
    return sessions

@router.post("/sessions")
def create_session(data: SessionCreate):
    session = {
        "id": len(sessions)+1,
        "pid": data.pid,
        "status": "created"
    }

    sessions.append(session)
    return session

@router.get("/sessions/{session_id}")
def get_session(session_id: int):
    for session in sessions:
        if session["id"] == session_id:
            return session

    return {"message": "Session not found"}