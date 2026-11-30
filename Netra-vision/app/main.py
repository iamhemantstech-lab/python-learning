
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from database import init_db
from routes.analyse import router as analyse_router


app = FastAPI(
    title="Netra Vision APP",
    description="AI-Powered crop disease detection using Gemini Vision. Upload plant photos, get disease diagnosis and treatment plans.",
    version="1.0.0"
)

@app.on_event("startup")
async def startup_event():
    init_db()

@app.get("/health")
async def root():
    return {"message": "Netra Vision App is running"}

app.include_router(analyse_router)
