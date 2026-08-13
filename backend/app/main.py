from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import settings
from app.database.base import Base
from app.database.connection import engine
from app.models import Review
from app.api.routes.reviews import router as review_router
from app.api.routes.agent import router as agent_router
from app.core.logging_config import logging

app = FastAPI(title="Review AI Platform", version="1.0.0")
logger = logging.getLogger(__name__)

origins = [
    x.strip() 
    for x in settings.cors_origins.split(",") 
    if x.strip()
]
app.add_middleware(CORSMiddleware, allow_origins=origins,
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    logger.info("Starting up...")
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "UP"}

app.include_router(review_router, prefix="/api/v1")
app.include_router(agent_router, prefix="/api/v1")