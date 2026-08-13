from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.ai.review_agent import ReviewAgent
from app.database.connection import get_db
from app.schemas.agent import AgentRequest, AgentResponse

router = APIRouter(prefix="/agent", tags=["GenAI Agent"])

@router.post("/chat", response_model=AgentResponse)
def agent_chat(request: AgentRequest, db: Session = Depends(get_db)):
    try:
        answer, tool = ReviewAgent(db).run(request.question)
        return AgentResponse(answer=answer, tool_used=tool)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))