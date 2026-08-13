from pydantic import BaseModel, Field

class AgentRequest(BaseModel):
    question: str = Field(min_length=3)

class AgentResponse(BaseModel):
    answer: str
    tool_used: str | None = None
