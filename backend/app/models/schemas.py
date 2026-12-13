from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class ProjectStatus(str, Enum):
    PROPOSED = "proposed"
    BOOKED = "booked"
    NONE = "none"

class ExperienceLevel(str, Enum):
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"

class QuestionType(str, Enum):
    THEORETICAL = "theoretical"
    PRACTICAL = "practical"
    CODING = "coding"

# ============================================================================
# Employee Schemas
# ============================================================================

class EmployeeBase(BaseModel):
    email: EmailStr
    name: str

class EmployeeCreate(EmployeeBase):
    firebase_uid: str

class EmployeeResponse(EmployeeBase):
    id: int
    project_status: ProjectStatus = ProjectStatus.NONE
    created_at: datetime
    
    class Config:
        from_attributes = True

class EmployeeWithProject(EmployeeResponse):
    """Employee with their active project details"""
    active_project: Optional["ProjectResponse"] = None


# ============================================================================
# Project Schemas
# ============================================================================

class ProjectBase(BaseModel):
    client_name: str
    role: str
    skills: List[str]
    experience_level: ExperienceLevel = ExperienceLevel.MID

class ProjectSetup(ProjectBase):
    """For manual project setup when status is 'none'"""
    project_name: Optional[str] = None
    job_description: Optional[str] = None

class ProjectInfo(ProjectBase):
    status: ProjectStatus
    project_name: Optional[str] = None
    job_description: Optional[str] = None

class ProjectResponse(ProjectInfo):
    id: int
    employee_id: int
    is_active: bool = True
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Interview Response Schemas (Q&A Tracking)
# ============================================================================

class InterviewResponseCreate(BaseModel):
    """For creating a new interview response record"""
    session_id: str
    question_index: int
    question_text: str
    question_type: QuestionType
    difficulty: str = "medium"
    focus_skill: Optional[str] = None

class InterviewResponseUpdate(BaseModel):
    """For updating with answer and evaluation"""
    answer_text: Optional[str] = None
    answer_code: Optional[str] = None
    score: Optional[float] = None
    technical_accuracy: Optional[float] = None
    completeness: Optional[float] = None
    communication: Optional[float] = None
    strengths: Optional[List[str]] = None
    improvements: Optional[List[str]] = None
    feedback: Optional[str] = None

class InterviewResponseOut(BaseModel):
    """Full interview response with all details"""
    id: int
    session_id: str
    question_index: int
    question_text: str
    question_type: str
    difficulty: str
    focus_skill: Optional[str]
    answer_text: Optional[str]
    answer_code: Optional[str]
    score: Optional[float]
    technical_accuracy: Optional[float]
    completeness: Optional[float]
    communication: Optional[float]
    strengths: Optional[List[str]]
    improvements: Optional[List[str]]
    feedback: Optional[str]
    asked_at: datetime
    answered_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================================================
# Session Schemas
# ============================================================================

class SessionCreate(BaseModel):
    employee_id: int
    project_id: Optional[int] = None
    session_type: str = "chat"  # "chat" or "voice"
    # These can come from project or be provided directly
    client_name: Optional[str] = None
    role: Optional[str] = None
    skills: Optional[List[str]] = None
    experience_level: ExperienceLevel = ExperienceLevel.MID

class SessionResponse(BaseModel):
    id: str
    session_id: str
    welcome_message: str
    spoken_text: Optional[str] = None  # Simplified text for voice mode
    state: str
    client_name: str
    role: str
    skills: List[str]
    experience_level: str = "mid"
    estimated_time: Optional[int] = None  # Estimated time for first question in seconds
    
    class Config:
        from_attributes = True

class SessionSummary(BaseModel):
    """Summary of a completed interview session"""
    id: str
    session_type: str
    client_name: str
    role: str
    overall_score: Optional[float]
    total_questions: int
    completed_at: Optional[datetime]
    responses: List[InterviewResponseOut] = []


# ============================================================================
# Message Schemas
# ============================================================================

class MessageCreate(BaseModel):
    session_id: str
    content: str

class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Chat Request/Response
# ============================================================================

class ChatRequest(BaseModel):
    session_id: str
    message: str
    time_spent: Optional[int] = None  # Time spent on this answer in seconds

class ChatResponse(BaseModel):
    message: str  # Full message for display
    spoken_text: Optional[str] = None  # Simplified for TTS
    written_context: Optional[str] = None  # Code/tables for editor
    question_number: Optional[int] = None
    total_questions: Optional[int] = None
    is_complete: bool = False
    evaluation: Optional[Dict[str, Any]] = None
    state: Optional[str] = None
    session_type: Optional[str] = None
    question_type: Optional[str] = None  # "theoretical", "practical", "coding"
    # Time tracking fields
    estimated_time: Optional[int] = None  # Estimated time for current question in seconds
    time_status: Optional[str] = None  # "normal", "late", "flagged_cheating", "insufficient_answer"
    is_rejected: bool = False  # True if answer was rejected (time exceeded or cheating)
    rejection_reason: Optional[str] = None  # Reason for rejection

class MessageHistory(BaseModel):
    session_id: str
    messages: List[MessageResponse]
    is_active: bool


# Update forward references
EmployeeWithProject.model_rebuild()