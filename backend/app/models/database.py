from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, ForeignKey, Enum, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class ProjectStatus(str, enum.Enum):
    PROPOSED = "proposed"
    BOOKED = "booked"
    NONE = "none"  # No project assigned - needs to fill details manually

class QuestionCategory(str, enum.Enum):
    THEORETICAL = "theoretical"
    PRACTICAL = "practical"
    CODING = "coding"

class DifficultyLevel(str, enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"

class ExperienceLevel(str, enum.Enum):
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"

class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    firebase_uid = Column(String, unique=True, index=True)
    
    # Current project status - determines flow
    project_status = Column(Enum(ProjectStatus), default=ProjectStatus.NONE)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    projects = relationship("EmployeeProject", back_populates="employee")
    sessions = relationship("InterviewSession", back_populates="employee")


class EmployeeProject(Base):
    """
    Projects assigned to employees (proposed or booked).
    Also stores manually entered project details when status is 'none'.
    """
    __tablename__ = "employee_projects"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    
    # Project details
    status = Column(Enum(ProjectStatus), nullable=False)
    client_name = Column(String, nullable=False)
    project_name = Column(String)
    role = Column(String, nullable=False)
    experience_level = Column(Enum(ExperienceLevel), default=ExperienceLevel.MID)
    skills = Column(JSON)  # ["Python", "Spark", "SQL"]
    job_description = Column(Text)  # Full JD text
    
    # Is this the active/current project for the employee
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    employee = relationship("Employee", back_populates="projects")
    sessions = relationship("InterviewSession", back_populates="project")

class InterviewSession(Base):
    __tablename__ = "interview_sessions"
    
    id = Column(String, primary_key=True, index=True)  # UUID
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("employee_projects.id"))
    
    # Session data
    session_type = Column(String)  # "chat" or "voice"
    client_name = Column(String, nullable=False)
    role = Column(String, nullable=False)
    skills = Column(JSON, nullable=False)
    experience_level = Column(Enum(ExperienceLevel), default=ExperienceLevel.MID)
    
    # Interview state
    state = Column(JSON)  # Stores orchestrator state
    questions_asked = Column(JSON, default=list)
    current_question_index = Column(Integer, default=0)
    
    # Final scores
    overall_score = Column(Float)
    swot_analysis = Column(JSON)  # {"strengths": [], "weaknesses": [], ...}
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    
    # Relationships
    employee = relationship("Employee", back_populates="sessions")
    project = relationship("EmployeeProject", back_populates="sessions")
    messages = relationship("ChatMessage", back_populates="session")
    responses = relationship("InterviewResponse", back_populates="session")


class InterviewResponse(Base):
    """
    Stores each question asked, answer given, and its evaluation.
    This is the core table for tracking interview performance.
    """
    __tablename__ = "interview_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("interview_sessions.id"), nullable=False)
    
    # Question details
    question_index = Column(Integer, nullable=False)  # Order in interview (0-10)
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionCategory), nullable=False)  # theoretical/practical/coding
    difficulty = Column(Enum(DifficultyLevel), default=DifficultyLevel.MEDIUM)
    focus_skill = Column(String)  # Primary skill being tested
    
    # Answer details
    answer_text = Column(Text)  # The verbal/text answer
    answer_code = Column(Text)  # Code submitted (if any)
    answered_at = Column(DateTime)
    
    # Evaluation scores (0-10)
    score = Column(Float)
    technical_accuracy = Column(Float)
    completeness = Column(Float)
    communication = Column(Float)
    
    # Feedback
    strengths = Column(JSON)  # ["strength1", "strength2"]
    improvements = Column(JSON)  # ["area1", "area2"]
    feedback = Column(Text)  # AI-generated feedback
    
    # Timestamps
    asked_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("InterviewSession", back_populates="responses")

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("interview_sessions.id"), nullable=False)
    
    role = Column(String, nullable=False)  # "user", "assistant", "system"
    content = Column(String, nullable=False)
    message_metadata = Column(JSON)  # For storing additional info
    
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("InterviewSession", back_populates="messages")


class QuestionBank(Base):
    """
    Pre-stored interview questions for RAG retrieval.
    Used as context for generating new questions.
    """
    __tablename__ = "question_bank"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Question content
    question_text = Column(Text, nullable=False)
    category = Column(Enum(QuestionCategory), default=QuestionCategory.THEORETICAL)
    difficulty = Column(Enum(DifficultyLevel), default=DifficultyLevel.MEDIUM)
    
    # Targeting criteria
    client_name = Column(String, index=True)  # NULL = applicable to all clients
    role = Column(String, index=True)  # e.g., "Data Engineer", "Backend Developer"
    skill = Column(String, index=True, nullable=False)  # Primary skill
    
    # Additional metadata
    expected_keywords = Column(JSON)  # Keywords expected in good answer
    tags = Column(JSON)  # ["optimization", "debugging", "architecture"]
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)