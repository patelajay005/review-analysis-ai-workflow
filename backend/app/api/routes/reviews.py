from unittest import result

from fastapi import APIRouter, Depends, HTTPException, logger
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import DashboardResponse, ReviewCreate, ReviewResponse
from app.services.review_services import ReviewService
from app.ai.llm_service import LLMService
from app.ai.review_analyzer import ReviewAnalyzer
import logging

router = APIRouter(prefix="/reviews", tags=["Reviews"])
logger = logging.getLogger(__name__)

def get_service() -> ReviewService:
    return ReviewService(ReviewRepository(), ReviewAnalyzer(LLMService()))

@router.post("", response_model=ReviewResponse)
def create_review(request: ReviewCreate, db: Session = Depends(get_db)):
    logger.info("========== CREATE REVIEW START ==========")

    logger.info(
        "Request: customer=%r product=%r rating=%r",
        request.customer_name,
        request.product_name,
        request.rating
    )
    result = get_service().create(db, request)
    logger.info(
        "Result from ReviewService.create(): %r",
        result
    )

    logger.info(
        "Result ID: %r",
        result.id
    )

    logger.info(
        "Result topics: value=%r type=%s",
        result.topics,
        type(result.topics).__name__
    )

    logger.info("========== CREATE REVIEW END ==========")
    return result

@router.get("", response_model=list[ReviewResponse])
def list_reviews(db: Session = Depends(get_db)):
    return ReviewRepository().get_all(db)

@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db)):
    return ReviewRepository().dashboard(db)

@router.get("/{review_id}", response_model=ReviewResponse)
def get_review(review_id: int, db: Session = Depends(get_db)):
    review = ReviewRepository().get(db, review_id)
    logger.info("Starting get_review for review_id=%s", review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review

@router.post("/{review_id}/analyze", response_model=ReviewResponse)
def analyze_review(review_id: int, db: Session = Depends(get_db)):
    try:
        return get_service().analyze(db, review_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

@router.post("/seed")
def seed_reviews(db: Session = Depends(get_db)):
    service = get_service()
    samples = [
        ReviewCreate(customer_name="Aarav", product_name="Laptop Pro X", rating=5,
                     review_text="Excellent performance and battery life. Very happy with the laptop."),
        ReviewCreate(customer_name="Priya", product_name="Laptop Pro X", rating=2,
                     review_text="Battery drains quickly and customer support took too long to respond."),
        ReviewCreate(customer_name="Rohan", product_name="Laptop Pro X", rating=1,
                     review_text="The laptop overheats badly and support did not resolve my problem."),
    ]
    for item in samples:
        service.create(db, item)
    return {"message": "Sample reviews created", "count": len(samples)}