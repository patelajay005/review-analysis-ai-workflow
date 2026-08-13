from sqlalchemy.orm import Session
from app.models.review import Review
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import ReviewAnalysis, ReviewCreate
from app.ai.review_analyzer import ReviewAnalyzer
import logging

logger = logging.getLogger(__name__)

class ReviewService:
    def __init__(self, repository: ReviewRepository, analyzer: ReviewAnalyzer | None):
        self.repository = repository
        self.analyzer = analyzer

    def create(self, db: Session, request: ReviewCreate) -> Review:
        logger.info(
                "Creating review: customer=%r product=%r rating=%r",
                request.customer_name,
                request.product_name,
                request.rating
            )
        review = Review(customer_name=request.customer_name, product_name=request.product_name,
                        rating=request.rating, review_text=request.review_text)
        review = self.repository.create(db, review)

        logger.info(
        "Review created in DB: id=%r customer=%r product=%r",
        review.id,
        review.customer_name,
        review.product_name
        )
        if review.id is None:
            raise RuntimeError("Database did not generate review ID")
        
        review =  self.analyze(db, review.id)
        logger.info(
            "Review analysis completed: id=%s topics=%r sentiment=%r",
            review.id,
            review.topics,
            review.sentiment
        )
        return review

    def analyze(self, db: Session, review_id: int) -> Review:
        logger.info("Starting analysis for review_id=%s", review_id)
        review = self.repository.get(db, review_id)
        if not review:
            raise ValueError("Review not found")
        if self.analyzer is None:
            raise RuntimeError("Analyzer is not configured")

        analysis: ReviewAnalysis = self.analyzer.analyze(
            review.review_text, review.rating, review.product_name
        )

        logger.info("AI analysis result: %s", analysis)
        logger.info(
                "AI topics before conversion: value=%r type=%s",
                analysis.topics,
                type(analysis.topics).__name__,
        )

        review.sentiment = analysis.sentiment
        review.sentiment_score = analysis.sentiment_score
        review.summary = analysis.summary
        review.topics = ",".join(analysis.topics or [])
        logger.info(
            "Review topics after conversion: value=%r type=%s",
            review.topics,
            type(review.topics).__name__,
        )
        review.emotion = analysis.emotion
        review.urgency = analysis.urgency
        review.recommended_action = analysis.recommended_action
        review.confidence = analysis.confidence
        logger.info(
            "Review before save: id=%s, sentiment=%r, topics=%r",
            review.id,
            review.sentiment,
            review.topics,
        )
        return self.repository.save(db, review)
