from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class ReviewCreate(BaseModel):
    customer_name: str = "Anonymous"
    product_name: str
    rating: int = Field(ge=1, le=5)
    review_text: str = Field(min_length=3)


class ReviewAnalysis(BaseModel):
    sentiment: str
    sentiment_score: float = Field(ge=-1, le=1)
    summary: str
    topics: list[str]
    positive_points: list[str]
    negative_points: list[str]
    emotion: str
    urgency: str
    recommended_action: str
    confidence: float = Field(ge=0, le=1)


class ReviewResponse(BaseModel):
    id: int
    customer_name: str
    product_name: str
    rating: int
    review_text: str

    sentiment: str | None = None
    sentiment_score: float | None = None
    summary: str | None = None

    topics: list[str] = Field(default_factory=list)

    emotion: str | None = None
    urgency: str | None = None
    recommended_action: str | None = None
    confidence: float | None = None

    created_at: datetime

    @field_validator("topics", mode="before")
    @classmethod
    def validate_topics(cls, value):
        print(
            ">>> ReviewResponse.validate_topics()"
            f" value={value!r}"
            f" type={type(value).__name__}"
        )

        if value is None:
            return []

        if isinstance(value, str):
            return [
                topic.strip()
                for topic in value.split(",")
                if topic.strip()
            ]

        if isinstance(value, list):
            return value

        return []

    model_config = {
        "from_attributes": True
    }


class DashboardResponse(BaseModel):
    total_reviews: int
    average_rating: float
    positive: int
    neutral: int
    negative: int