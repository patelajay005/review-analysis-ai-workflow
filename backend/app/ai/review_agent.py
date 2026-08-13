import json
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from sqlalchemy.orm import Session
from app.ai.agent_tools import ReviewAgentTools
from app.config.settings import settings

class AgentPlan(BaseModel):
    tool: str = Field(description="One of: sentiment_statistics, top_complaints, recent_negative_reviews, none")
    limit: int = Field(default=5, ge=1, le=20)

class ReviewAgent:
    # Educational two-stage agent:
    # 1. Gemini selects a tool.
    # 2. Python executes the tool against PostgreSQL.
    # 3. Gemini creates the final answer.

    def __init__(self, db: Session):
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.model = settings.gemini_model
        self.tools = ReviewAgentTools(db)

    def run(self, question: str) -> tuple[str, str | None]:
        plan_prompt = f"""
You are a review analytics agent.
Choose exactly one tool:
- sentiment_statistics: overall counts, sentiment distribution, average rating
- top_complaints: most common topics/complaints
- recent_negative_reviews: recent negative review examples
- none: if no database tool is necessary

Question:
{question}
"""
        response = self.client.models.generate_content(
            model=self.model, contents=plan_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=AgentPlan.model_json_schema(),
                temperature=0,
            ),
        )
        plan = AgentPlan.model_validate_json(response.text)

        if plan.tool == "sentiment_statistics":
            data = self.tools.get_sentiment_statistics()
        elif plan.tool == "top_complaints":
            data = self.tools.get_top_complaints()
        elif plan.tool == "recent_negative_reviews":
            data = self.tools.get_recent_negative_reviews(plan.limit)
        else:
            data = {"message": "No database tool was required."}

        final_prompt = f"""
Answer the user's question using only the supplied database result.
Do not invent statistics.
Question: {question}
Database result: {json.dumps(data, default=str)}
Give a concise business-friendly answer.
"""
        final = self.client.models.generate_content(
            model=self.model, contents=final_prompt,
            config=types.GenerateContentConfig(temperature=0.2),
        )
        return final.text or "No answer generated.", plan.tool