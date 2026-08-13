from app.ai.llm_service import LLMService
from app.schemas.review import ReviewAnalysis

class ReviewAnalyzer:
    def __init__(self, llm: LLMService):
        self.llm = llm

    def analyze(self, review_text: str, rating: int, product_name: str) -> ReviewAnalysis:
        prompt = f"""
You are a customer-review analysis engine.
Analyze the review without inventing facts.
Product: {product_name}
Rating: {rating}/5
Review:
{review_text}
"""
        raw = self.llm.generate_json(prompt, ReviewAnalysis.model_json_schema())
        return ReviewAnalysis.model_validate_json(raw)