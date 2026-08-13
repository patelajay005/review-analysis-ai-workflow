from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models.review import Review
import logging

logger = logging.getLogger(__name__)

class ReviewRepository:
    def create(self, db: Session, review: Review) -> Review:
        db.add(review)
        db.commit()
        db.refresh(review)
        logger.debug(
            "Created review with ID: %s and content: %s",
            review.id,
            review
        )
        return review

    def get(self, db: Session, review_id: int) -> Review | None:
        return db.get(Review, review_id)

    def get_all(self, db: Session, limit: int = 50) -> list[Review]:
        stmt = select(Review).order_by(Review.created_at.desc()).limit(limit)
        return list(db.scalars(stmt))

    def save(self, db: Session, review: Review) -> Review:
        db.add(review)
        db.commit()
        db.refresh(review)
        return review

    def dashboard(self, db: Session) -> dict:
        total = db.scalar(select(func.count(Review.id))) or 0
        avg = db.scalar(select(func.avg(Review.rating))) or 0
        positive = db.scalar(select(func.count()).where(Review.sentiment == "positive")) or 0
        neutral = db.scalar(select(func.count()).where(Review.sentiment == "neutral")) or 0
        negative = db.scalar(select(func.count()).where(Review.sentiment == "negative")) or 0
        return {"total_reviews": total, "average_rating": round(float(avg), 2),
                "positive": positive, "neutral": neutral, "negative": negative}

    def negative_reviews(self, db: Session, limit: int = 10) -> list[Review]:
        stmt = (select(Review).where(Review.sentiment == "negative")
                .order_by(Review.created_at.desc()).limit(limit))
        return list(db.scalars(stmt))

    def topic_counts(self, db: Session) -> dict:
        reviews = db.scalars(select(Review).where(Review.topics.is_not(None))).all()
        counts: dict[str, int] = {}
        for review in reviews:
            for topic in (review.topics or "").split(","):
                topic = topic.strip()
                if topic:
                    counts[topic] = counts.get(topic, 0) + 1
        return dict(sorted(counts.items(), key=lambda x: x[1], reverse=True)[:10])