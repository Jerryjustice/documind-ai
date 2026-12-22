
from fastapi import FastAPI

from app.core.config import settings
from app.api.documents import router as documents_router
from app.api.questions import router as questions_router


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)


@app.get("/")
def home():
    return {
        "message": "Welcome to DocuMind AI!",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


app.include_router(documents_router)
app.include_router(questions_router)
