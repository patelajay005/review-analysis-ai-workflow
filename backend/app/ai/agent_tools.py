from sqlalchemy.orm import Session
from app.repositories.review_repository import ReviewRepository

class ReviewAgentTools:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ReviewRepository()

    def get_sentiment_statistics(self) -> dict:
        """Get overall review counts and average rating."""
        return self.repository.dashboard(self.db)

    def get_top_complaints(self) -> dict:
        """Get the most frequently detected review topics."""
        return self.repository.topic_counts(self.db)

    def get_recent_negative_reviews(self, limit: int = 5) -> list[dict]:
        """Get recent reviews classified as negative."""
        reviews = self.repository.negative_reviews(self.db, limit)
        return [{"product": r.product_name, "rating": r.rating,
                 "review": r.review_text, "summary": r.summary} for r in reviews]