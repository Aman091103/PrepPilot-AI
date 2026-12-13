"""
Chat API Endpoints - Handles interview conversation flow
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
import uuid
from datetime import datetime
import json
import re

from app.config.database import get_db
from app.models.database import (
    InterviewSession, 
    ChatMessage, 
    Employee, 
    EmployeeProject, 
    ProjectStatus,
    InterviewResponse,
    QuestionCategory,
    DifficultyLevel
)
from app.models.schemas import SessionCreate, SessionResponse, ChatRequest, ChatResponse
from app.core.orchestrator import Orchestrator
from app.api.deps import get_orchestrator
from app.utils.text_converter import create_voice_friendly_message, extract_question_type

router = APIRouter()


def _get_question_category(question_type: str) -> QuestionCategory:
    """Map string question type to enum."""
    mapping = {
        "theoretical": QuestionCategory.THEORETICAL,
        "practical": QuestionCategory.PRACTICAL,
        "coding": QuestionCategory.CODING,
    }
    return mapping.get(question_type.lower(), QuestionCategory.THEORETICAL)


def _extract_code_from_answer(answer: str) -> tuple:
    """Extract text and code from an answer."""
    code_match = re.search(r'```(?:code|python|sql|java|scala|javascript)?\n?([\s\S]*?)```', answer)
    if code_match:
        code = code_match.group(1).strip()
        text = re.sub(r'```[\s\S]*?```', '', answer).strip()
        return text, code
    return answer, None


def _save_interview_response(
    db: Session,
    session_id: str,
    question_index: int,
    question_text: str,
    question_type: str,
    user_answer: str,
    evaluation: dict,
    difficulty: str = "medium",
    focus_skill: str = None
):
    """Save an interview response to the database."""
    
    # Extract text and code from answer
    answer_text, answer_code = _extract_code_from_answer(user_answer)
    
    # Create response record
    response = InterviewResponse(
        session_id=session_id,
        question_index=question_index,
        question_text=question_text,
        question_type=_get_question_category(question_type),
        difficulty=DifficultyLevel.MEDIUM,  # Default, could be mapped
        focus_skill=focus_skill,
        answer_text=answer_text,
        answer_code=answer_code,
        answered_at=datetime.utcnow(),
        score=evaluation.get("score"),
        technical_accuracy=evaluation.get("technical_accuracy"),
        completeness=evaluation.get("completeness"),
        communication=evaluation.get("communication"),
        strengths=evaluation.get("strengths", []),
        improvements=evaluation.get("improvements", []),
        feedback=evaluation.get("feedback")
    )
    
    db.add(response)


@router.post("/session/create", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    db: Session = Depends(get_db),
    orchestrator: Orchestrator = Depends(get_orchestrator)
):
    """Create new interview session"""
    session_id = str(uuid.uuid4())
    
    # Get employee
    employee = db.query(Employee).filter(Employee.id == session_data.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    employee_name = employee.name
    
    # Priority: Use session_data if provided (from frontend project setup)
    # Otherwise, check for active project in database
    if session_data.client_name and session_data.role and session_data.skills:
        # Frontend provided project data (from ProjectSetupModal or active project)
        client_name = session_data.client_name
        role = session_data.role
        skills = session_data.skills
        experience_level = session_data.experience_level.value if hasattr(session_data.experience_level, 'value') else str(session_data.experience_level)
        job_description = ""  # Will be fetched from project if available
        project_id = session_data.project_id
        needs_project_info = False
        
        # Try to get job_description from project if project_id is provided
        if project_id:
            project = db.query(EmployeeProject).filter(EmployeeProject.id == project_id).first()
            if project and project.job_description:
                job_description = project.job_description
    else:
        # Check for any active project (proposed, booked, or manual setup)
        active_project = db.query(EmployeeProject).filter(
            EmployeeProject.employee_id == session_data.employee_id,
            EmployeeProject.is_active == True
        ).first()
        
        if active_project:
            client_name = active_project.client_name
            role = active_project.role
            skills = active_project.skills
            experience_level = active_project.experience_level.value if active_project.experience_level else "mid"
            job_description = active_project.job_description or ""
            project_id = active_project.id
            needs_project_info = False
        else:
            # No project at all - need to gather info
            client_name = None
            role = None
            skills = None
            experience_level = "mid"
            job_description = ""
            project_id = None
            needs_project_info = True
    
    # Start orchestrator session
    start_result = await orchestrator.start_session(
        employee_name=employee_name,
        client_name=client_name,
        role=role,
        skills=skills,
        experience_level=experience_level,
        job_description=job_description,
        needs_project_info=needs_project_info
    )
    
    context = start_result["session_context"]
    
    # Create session in database
    new_session = InterviewSession(
        id=session_id,
        employee_id=session_data.employee_id,
        project_id=project_id,
        session_type=session_data.session_type or "chat",
        client_name=context.get("client_name") or "Not specified yet",
        role=context.get("role") or "Not specified yet",
        skills=context.get("skills") or [],
        state=context,  # Store full context
        is_active=True
    )
    db.add(new_session)
    
    # Save welcome message
    welcome_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=start_result["message"],
        message_metadata={"state": start_result["state"]}
    )
    db.add(welcome_msg)
    db.commit()
    
    # Prepare response - create spoken version for voice mode
    display_message = start_result["message"]
    spoken_text = None
    
    if session_data.session_type == "voice":
        # For voice mode, create spoken-friendly version
        question_type = extract_question_type(display_message)
        voice_data = create_voice_friendly_message(
            full_message=display_message,
            question_number=None,
            is_coding_question=(question_type == "coding"),
            is_evaluation=False
        )
        spoken_text = voice_data['spoken']
    
    return SessionResponse(
        id=session_id,
        session_id=session_id,
        welcome_message=display_message,
        spoken_text=spoken_text,
        state=start_result["state"],
        client_name=context.get("client_name") or "Not specified yet",
        role=context.get("role") or "Not specified yet",
        skills=context.get("skills") or []
    )


@router.post("/message", response_model=ChatResponse)
async def send_message(
    chat_request: ChatRequest,
    db: Session = Depends(get_db),
    orchestrator: Orchestrator = Depends(get_orchestrator)
):
    """Send a message and get AI response"""
    # Get session
    session = db.query(InterviewSession).filter(
        InterviewSession.id == chat_request.session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if not session.is_active:
        raise HTTPException(status_code=400, detail="Session is no longer active")
    
    # Save user message
    user_msg = ChatMessage(
        session_id=chat_request.session_id,
        role="user",
        content=chat_request.message
    )
    db.add(user_msg)
    db.commit()
    
    # Get session context from database
    session_context = session.state or {}
    
    # Debug: Log time_spent
    print(f"\n[Chat API] Received message with time_spent: {chat_request.time_spent}")
    
    # Process through orchestrator (pass time_spent if provided)
    result = await orchestrator.process_message(
        user_message=chat_request.message,
        session_context=session_context,
        time_spent=chat_request.time_spent
    )
    
    # Check if answer was rejected (time exceeded or cheating detected)
    if result.get("is_rejected"):
        # Don't save rejected answers as assistant messages
        # Return rejection response
        return ChatResponse(
            message=result["message"],
            state=result.get("state"),
            is_complete=False,
            is_rejected=True,
            rejection_reason=result.get("rejection_reason"),
            time_status=result.get("time_status"),
            estimated_time=result.get("estimated_time"),
            session_type=session.session_type
        )
    
    # Save assistant response
    assistant_msg = ChatMessage(
        session_id=chat_request.session_id,
        role="assistant",
        content=result["message"],
        message_metadata={"state": result.get("state"), "evaluation": result.get("evaluation")}
    )
    db.add(assistant_msg)
    
    # Update session state
    if "session_context" in result:
        session.state = result["session_context"]
        flag_modified(session, "state")  # Tell SQLAlchemy the JSON changed
        
        # Update session info if project details were just gathered
        if result.get("state") == "welcome" and result["session_context"].get("client_name"):
            session.client_name = result["session_context"]["client_name"]
            session.role = result["session_context"]["role"]
            session.skills = result["session_context"]["skills"]
    
    if result.get("state") == "complete":
        session.is_active = False
        session.completed_at = datetime.utcnow()
        
        # Save final scores if available
        if "session_context" in result:
            final_context = result["session_context"]
            evaluations = final_context.get("evaluations", [])
            if evaluations:
                avg_score = sum(e.get("score", 0) for e in evaluations) / len(evaluations)
                session.overall_score = round(avg_score, 2)
    
    # Save interview response to database if this was an answer evaluation
    evaluation = result.get("evaluation")
    if evaluation and "session_context" in result:
        ctx = result["session_context"]
        # Get the last entry from interview_history (just evaluated)
        history = ctx.get("interview_history", [])
        if history:
            last_entry = history[-1]
            _save_interview_response(
                db=db,
                session_id=chat_request.session_id,
                question_index=last_entry.get("question_index", 0),
                question_text=last_entry.get("question", ""),
                question_type=last_entry.get("type", "theoretical"),
                user_answer=chat_request.message,
                evaluation=evaluation
            )
    
    db.commit()
    
    # Prepare response based on session type
    display_message = result["message"]
    spoken_text = None
    
    # If voice mode, create spoken version
    if session.session_type == "voice":
        question_type = extract_question_type(display_message)
        is_coding = question_type == "coding"
        is_evaluation = question_type == "evaluation"
        
        voice_data = create_voice_friendly_message(
            full_message=display_message,
            question_number=result.get("question_number"),
            is_coding_question=is_coding,
            is_evaluation=is_evaluation
        )
        
        spoken_text = voice_data['spoken']
    
    return ChatResponse(
        message=display_message,
        spoken_text=spoken_text,
        written_context=result.get("written_context"),
        session_type=session.session_type,
        state=result.get("state"),
        evaluation=result.get("evaluation"),
        question_number=result.get("question_number"),
        total_questions=result.get("total_questions"),
        is_complete=result.get("state") == "complete",
        question_type=result.get("question_type"),
        estimated_time=result.get("estimated_time"),
        time_status=result.get("time_status"),
        is_rejected=False
    )


@router.get("/session/{session_id}/history")
async def get_session_history(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get chat history for a session"""
    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.timestamp.asc()).all()
    
    state = session.state.get("state", "welcome") if session.state else "welcome"
    
    return {
        "session_id": session_id,
        "client_name": session.client_name,
        "role": session.role,
        "skills": session.skills,
        "state": state,
        "is_active": session.is_active,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "timestamp": m.timestamp.isoformat()
            }
            for m in messages
        ]
    }


@router.post("/session/{session_id}/end")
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
    
    session.is_active = False
    session.completed_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Session ended", "session_id": session_id}
