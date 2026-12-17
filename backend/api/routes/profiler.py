from fastapi import APIRouter
from pydantic import BaseModel

router=APIRouter()

class FrameInfo(BaseModel):
    function:str
    filename:str
    line_number:int
    module:str
class ThreadStack(BaseModel):
    thread_id:int
    python_thread_id:int
    native_thread_id:int | None
    thread_name:str
    stack: list[FrameInfo]
class Sample(BaseModel):
    timestamp:float
    stacks:list[ThreadStack]
class ProfileData(BaseModel):
    schema_version: str
    session_id: str
    session: dict
    process: dict
    metadata: dict
    sampling: dict
    samples: list[Sample]    
@router.post("/profiler")
def receive_profile(data: ProfileData):
    return {
        "message":"Profile received successfully",
        "session_id":data.session_id,
        "total_samples":len(data.samples)
    }
    