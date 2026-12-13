from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_orchestrator
from app.models.database import InterviewSession, ChatMessage
from app.models.schemas import SessionResponse
from datetime import datetime
from typing import Dict, Any

router = APIRouter()

@router.post("/{session_id}/end")
async def end_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """End an interview session"""
    
    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if not session.is_active:
        raise HTTPException(status_code=400, detail="Session already ended")
    
    # Mark session as inactive
    session.is_active = False
    session.completed_at = datetime.utcnow()
    
    db.commit()
    
    return {
        "message": "Session ended successfully",
        "session_id": session_id,
        "completed_at": session.completed_at
    }

@router.get("/{session_id}/analysis")
async def get_session_analysis(
    session_id: str,
    db: Session = Depends(get_db),
    orchestrator = Depends(get_orchestrator)
):
    """Get analysis for a completed session"""
    
    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get all messages in the session
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.timestamp).all()
    
    # Generate analysis using orchestrator
    try:
        analysis_result = await orchestrator.generate_final_evaluation(
            db=db,
            session_id=session_id,
            session_context=session.state
        )
        
        return {
            "session_id": session_id,
            "employee_id": session.employee_id,
            "client_name": session.client_name,
            "role": session.role,
            "skills": session.skills,
            "total_questions": len(session.questions_asked),
            "duration_minutes": _calculate_session_duration(session),
            "analysis": analysis_result.get("evaluation", {}),
            "messages_count": len(messages),
            "completed_at": session.completed_at
        }
    except Exception as e:
        # If analysis fails, return basic session info
        return {
            "session_id": session_id,
            "employee_id": session.employee_id,
            "client_name": session.client_name,
            "role": session.role,
            "skills": session.skills,
            "total_questions": len(session.questions_asked),
            "duration_minutes": _calculate_session_duration(session),
            "messages_count": len(messages),
            "completed_at": session.completed_at,
            "error": "Analysis generation failed",
            "error_details": str(e)
        }

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get session details"""
    
    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return session

def _calculate_session_duration(session: InterviewSession) -> float:
    """Calculate session duration in minutes"""
    if session.completed_at:
        duration = session.completed_at - session.created_at
        return round(duration.total_seconds() / 60, 2)
    else:
        # If session is still active
        duration = datetime.utcnow() - session.created_at
        return round(duration.total_seconds() / 60, 2)
