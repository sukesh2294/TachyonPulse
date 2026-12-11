from fastapi import FastAPI
from backend.api.routes.metrics import router
from backend.api.routes.sessions import router as sessions_router

app = FastAPI()
app.include_router(router)
app.include_router(sessions_router)

@app.get("/")
def home():
    return {"message": "TachyonPulse backend is running"}
@app.get("/health")
def health_check():
    return {"status": "healthy"}