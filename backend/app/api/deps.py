from typing import Generator
from sqlalchemy.orm import Session
from app.config.database import SessionLocal
from app.core.orchestrator import Orchestrator
from app.agents.question_agent import QuestionAgent
from app.agents.evaluation_agent import EvaluationAgent
from app.agents.coding_agent import CodingAgent
from app.agents.swot_agent import SwotAgent
from app.agents.cheating_agent import CheatingDetectionAgent
from app.services.llm_service import llm_service
from app.services.vector_service import vector_service
from app.services.embedding_service import embedding_service


def get_db() -> Generator[Session, None, None]:
    """Database session dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Create singleton agents
_question_agent = None
_evaluation_agent = None
_coding_agent = None
_swot_agent = None
_cheating_agent = None
_orchestrator = None


def get_orchestrator() -> Orchestrator:
    """Get orchestrator instance with all agents (singleton)"""
    global _question_agent, _evaluation_agent, _coding_agent, _swot_agent, _cheating_agent, _orchestrator
    
    if _orchestrator is None:
        # Initialize agents
        _question_agent = QuestionAgent(
            llm_service=llm_service,
            vector_service=vector_service,
            embedding_service=embedding_service
        )
        _evaluation_agent = EvaluationAgent(llm_service=llm_service)
        _coding_agent = CodingAgent(llm_service=llm_service)
        _swot_agent = SwotAgent(llm_service=llm_service)
        _cheating_agent = CheatingDetectionAgent(llm_service=llm_service)
        
        # Create orchestrator
        _orchestrator = Orchestrator(
            question_agent=_question_agent,
            evaluation_agent=_evaluation_agent,
            coding_agent=_coding_agent,
            swot_agent=_swot_agent,
            llm_service=llm_service,
            cheating_agent=_cheating_agent
        )
    
    return _orchestrator
