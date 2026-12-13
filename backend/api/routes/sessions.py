from fastapi import APIRouter,HTTPException
from pydantic import BaseModel,Field
from datetime import datetime, timezone

router = APIRouter()
sessions = []
class SessionCreate(BaseModel):
    pid: int =Field(gt=0)


@router.get("/sessions")
def get_sessions():
    return sessions
@router.get("/sessions/{session_id}")
def get_session(session_id: int):
    for session in sessions:
        if session["id"] == session_id:
            return session
    raise HTTPException(status_code=404, detail="Session not found")

@router.post("/sessions")
def create_session(data: SessionCreate):
    session = {
        "id": len(sessions)+1,
        "pid": data.pid,
        "status": "created",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    sessions.append(session)
    return session

@router.get("/sessions/{session_id}")
def get_session(session_id: int):
    for session in sessions:
        if session["id"] == session_id:
            return session

    return {"message": "Session not found"}