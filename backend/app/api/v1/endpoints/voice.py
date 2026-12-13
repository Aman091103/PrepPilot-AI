from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_orchestrator
from pydantic import BaseModel
from typing import Optional, List

router = APIRouter()

class VoiceMessageRequest(BaseModel):
    session_id: str
    transcript: str
    is_partial: Optional[bool] = False  # True if user is still speaking/adding to answer
    edit_mode: Optional[bool] = False  # True if user edited the transcript

class VoiceTranscriptPreview(BaseModel):
    session_id: str
    partial_transcript: str

class VoiceConfirmRequest(BaseModel):
    """Request to confirm if user wants to continue or is done"""
    session_id: str
    action: str  # "continue", "submit", "cancel"

@router.post("/preview")
async def preview_transcript(
    request: VoiceTranscriptPreview,
    db: Session = Depends(get_db)
):
    """
    Preview partial transcript without processing.
    Allows user to review what was heard before submitting.
    """
    from app.models.database import InterviewSession
    
    # Verify session exists
    session = db.query(InterviewSession).filter(
        InterviewSession.id == request.session_id,
        InterviewSession.is_active == True
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found or inactive")
    
    # Return preview with suggestions
    return {
        "preview": request.partial_transcript,
        "char_count": len(request.partial_transcript),
        "word_count": len(request.partial_transcript.split()),
        "status": "ready_to_edit"
    }

@router.post("/message")
async def send_voice_message(
    request: VoiceMessageRequest,
    db: Session = Depends(get_db),
    orchestrator = Depends(get_orchestrator)
):
    """
    Handle voice message with improved multi-turn support.
    
    Features:
    - Partial answers: User can add to their answer in multiple parts
    - Edit support: User can correct transcription errors
    - Context awareness: AI waits for complete answers
    """
    from app.models.database import InterviewSession, ChatMessage
    from datetime import datetime
    
    # Get session
    session = db.query(InterviewSession).filter(
        InterviewSession.id == request.session_id,
        InterviewSession.is_active == True
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found or inactive")
    
    # Get current state
    session_context = session.state or {}
    
    # Handle partial answers (user is still adding to their response)
    if request.is_partial:
        # Store partial answer in session state
        current_partial = session_context.get("partial_answer", "")
        updated_partial = (current_partial + " " + request.transcript).strip()
        session_context["partial_answer"] = updated_partial
        session.state = session_context
        db.commit()
        
        return {
            "status": "partial_stored",
            "message": "Continue speaking or click Submit when done",
            "spoken_text": "Got it. Continue speaking or click Submit when you're done.",
            "accumulated_text": updated_partial,
            "is_complete": False,
            "wait_for_user": True
        }
    
    # Get full answer (including any partial answer)
    full_answer = request.transcript
    if "partial_answer" in session_context:
        partial = session_context["partial_answer"]
        full_answer = (partial + " " + request.transcript).strip() if partial else request.transcript
        # Clear partial answer after using it
        session_context["partial_answer"] = ""
    
    # Save user message
    user_msg = ChatMessage(
        session_id=request.session_id,
        role="user",
        content=full_answer
    )
    db.add(user_msg)
    db.commit()
    
    # Process with orchestrator (no db parameter)
    result = await orchestrator.process_message(
        user_message=full_answer,
        session_context=session_context
    )
    
    # Update session state
    if "session_context" in result:
        session.state = result["session_context"]
        session.current_question_index = result["session_context"].get("question_index", 0)
    
    if result.get("is_complete"):
        session.is_active = False
        session.completed_at = datetime.utcnow()
    
    # Save AI message
    ai_msg = ChatMessage(
        session_id=request.session_id,
        role="assistant",
        content=result["message"]
    )
    db.add(ai_msg)
    db.commit()
    
    # Convert to voice-friendly format
    from app.utils.text_converter import create_voice_friendly_message
    
    # Check if it's a coding question
    is_coding = result.get("question_type") == "coding" or result.get("written_context") is not None
    
    # Create voice-friendly version
    voice_data = create_voice_friendly_message(
        full_message=result["message"],
        question_number=result.get("question_number"),
        is_coding_question=is_coding,
        is_evaluation=result.get("evaluation") is not None
    )
    
    return {
        "message": voice_data["display"],  # Full markdown message for display
        "spoken_text": voice_data["spoken"],  # Simplified for TTS
        "question_number": result.get("question_number"),
        "total_questions": result.get("total_questions"),
        "is_complete": result.get("is_complete", False),
        "audio_url": None,  # Placeholder for future TTS integration
        "written_context": result.get("written_context"),  # Code examples, test cases
        "evaluation": result.get("evaluation"),
        "state": result.get("session_context", {}).get("state")
    }

@router.post("/confirm")
async def confirm_action(
    request: VoiceConfirmRequest,
    db: Session = Depends(get_db)
):
    """
    Handle user confirmation actions during voice interaction.
    Actions: continue (add more), submit (send answer), cancel (discard)
    """
    from app.models.database import InterviewSession
    
    session = db.query(InterviewSession).filter(
        InterviewSession.id == request.session_id,
        InterviewSession.is_active == True
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found or inactive")
    
    session_context = session.state or {}
    
    if request.action == "cancel":
        # Clear any partial answer
        session_context["partial_answer"] = ""
        session.state = session_context
        db.commit()
        
        return {
            "status": "cancelled",
            "message": "Answer discarded. Start speaking when ready.",
            "spoken_text": "Answer discarded. Start speaking when you're ready."
        }
    
    elif request.action == "continue":
        return {
            "status": "continue",
            "message": "Continue speaking to add to your answer.",
            "spoken_text": "Go ahead, I'm listening."
        }
    
    elif request.action == "submit":
        # User explicitly confirmed - return signal to proceed with submission
        return {
            "status": "ready_to_submit",
            "message": "Submit your answer now.",
            "partial_answer": session_context.get("partial_answer", "")
        }
    
    return {"status": "unknown_action"}
