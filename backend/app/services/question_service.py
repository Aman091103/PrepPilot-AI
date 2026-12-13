"""
Question Service - Handles fetching and storing questions from/to PostgreSQL
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional, Dict, Any
from app.models.database import (
    QuestionBank, 
    SessionQuestion, 
    QuestionCategory, 
    DifficultyLevel
)


class QuestionService:
    """Service for managing interview questions in the database"""
    
    @staticmethod
    def get_questions_for_interview(
        db: Session,
        skill: str,
        role: Optional[str] = None,
        client_name: Optional[str] = None,
        difficulty: Optional[DifficultyLevel] = None,
        category: Optional[QuestionCategory] = None,
        exclude_ids: List[int] = None,
        limit: int = 10
    ) -> List[QuestionBank]:
        """
        Fetch questions from the question bank based on criteria.
        
        Priority:
        1. Exact match on client + role + skill
        2. Match on role + skill (any client)
        3. Match on skill only
        """
        exclude_ids = exclude_ids or []
        
        query = db.query(QuestionBank).filter(
            QuestionBank.is_active == True,
            QuestionBank.skill.ilike(f"%{skill}%")
        )
        
        # Exclude already asked questions
        if exclude_ids:
            query = query.filter(~QuestionBank.id.in_(exclude_ids))
        
        # Apply optional filters
        if difficulty:
            query = query.filter(QuestionBank.difficulty == difficulty)
        
        if category:
            query = query.filter(QuestionBank.category == category)
        
        # Try to find client-specific questions first
        if client_name:
            client_specific = query.filter(
                QuestionBank.client_name.ilike(f"%{client_name}%")
            ).all()
            if client_specific:
                return client_specific[:limit]
        
        # Then role-specific
        if role:
            role_specific = query.filter(
                or_(
                    QuestionBank.role.ilike(f"%{role}%"),
                    QuestionBank.role == None
                )
            ).all()
            if role_specific:
                return role_specific[:limit]
        
        # Fallback to skill-only match
        return query.order_by(func.random()).limit(limit).all()
    
    @staticmethod
    def get_question_by_id(db: Session, question_id: int) -> Optional[QuestionBank]:
        """Get a single question by ID"""
        return db.query(QuestionBank).filter(QuestionBank.id == question_id).first()
    
    @staticmethod
    def get_next_question(
        db: Session,
        session_id: str,
        skills: List[str],
        role: str,
        client_name: str,
        question_index: int,
        total_questions: int = 10
    ) -> Optional[QuestionBank]:
        """
        Get the next question for a session, rotating through skills
        and increasing difficulty.
        """
        # Get already asked question IDs for this session
        asked_questions = db.query(SessionQuestion.question_id).filter(
            SessionQuestion.session_id == session_id
        ).all()
        exclude_ids = [q[0] for q in asked_questions]
        
        # Determine which skill to focus on (rotate through skills)
        skill_index = question_index % len(skills)
        current_skill = skills[skill_index]
        
        # Determine difficulty based on progression
        if question_index < 3:
            difficulty = DifficultyLevel.EASY
        elif question_index < 7:
            difficulty = DifficultyLevel.MEDIUM
        else:
            difficulty = DifficultyLevel.HARD
        
        # Try to get a question matching criteria
        questions = QuestionService.get_questions_for_interview(
            db=db,
            skill=current_skill,
            role=role,
            client_name=client_name,
            difficulty=difficulty,
            exclude_ids=exclude_ids,
            limit=1
        )
        
        if questions:
            return questions[0]
        
        # Fallback: try without difficulty constraint
        questions = QuestionService.get_questions_for_interview(
            db=db,
            skill=current_skill,
            role=role,
            client_name=client_name,
            exclude_ids=exclude_ids,
            limit=1
        )
        
        if questions:
            return questions[0]
        
        # Last fallback: any question for the skill
        return db.query(QuestionBank).filter(
            QuestionBank.is_active == True,
            QuestionBank.skill.ilike(f"%{current_skill}%"),
            ~QuestionBank.id.in_(exclude_ids) if exclude_ids else True
        ).order_by(func.random()).first()
    
    @staticmethod
    def record_question_asked(
        db: Session,
        session_id: str,
        question_id: int,
        question_order: int
    ) -> SessionQuestion:
        """Record that a question was asked in a session"""
        session_question = SessionQuestion(
            session_id=session_id,
            question_id=question_id,
            question_order=question_order
        )
        db.add(session_question)
        
        # Update usage count on the question
        question = db.query(QuestionBank).filter(QuestionBank.id == question_id).first()
        if question:
            question.times_asked = (question.times_asked or 0) + 1
        
        db.commit()
        db.refresh(session_question)
        return session_question
    
    @staticmethod
    def record_answer(
        db: Session,
        session_id: str,
        question_id: int,
        answer: str,
        scores: Dict[str, int],
        feedback: str
    ) -> Optional[SessionQuestion]:
        """Record the candidate's answer and scores"""
        from datetime import datetime
        
        session_question = db.query(SessionQuestion).filter(
            SessionQuestion.session_id == session_id,
            SessionQuestion.question_id == question_id
        ).first()
        
        if session_question:
            session_question.candidate_answer = answer
            session_question.accuracy_score = scores.get("accuracy")
            session_question.completeness_score = scores.get("completeness")
            session_question.depth_score = scores.get("depth")
            session_question.clarity_score = scores.get("clarity")
            session_question.overall_score = scores.get("overall")
            session_question.ai_feedback = feedback
            session_question.answered_at = datetime.utcnow()
            
            db.commit()
            db.refresh(session_question)
        
        return session_question
    
    @staticmethod
    def add_question(
        db: Session,
        question_text: str,
        skill: str,
        category: QuestionCategory = QuestionCategory.TECHNICAL,
        difficulty: DifficultyLevel = DifficultyLevel.MEDIUM,
        role: Optional[str] = None,
        client_name: Optional[str] = None,
        expected_keywords: List[str] = None,
        tags: List[str] = None
    ) -> QuestionBank:
        """Add a new question to the question bank"""
        question = QuestionBank(
            question_text=question_text,
            skill=skill,
            category=category,
            difficulty=difficulty,
            role=role,
            client_name=client_name,
            expected_keywords=expected_keywords or [],
            tags=tags or []
        )
        db.add(question)
        db.commit()
        db.refresh(question)
        return question
    
    @staticmethod
    def bulk_add_questions(db: Session, questions: List[Dict[str, Any]]) -> int:
        """Add multiple questions to the question bank"""
        count = 0
        for q in questions:
            try:
                question = QuestionBank(
                    question_text=q["question_text"],
                    skill=q["skill"],
                    category=QuestionCategory(q.get("category", "technical")),
                    difficulty=DifficultyLevel(q.get("difficulty", "medium")),
                    role=q.get("role"),
                    client_name=q.get("client_name"),
                    expected_keywords=q.get("expected_keywords", []),
                    tags=q.get("tags", [])
                )
                db.add(question)
                count += 1
            except Exception as e:
                print(f"Error adding question: {e}")
                continue
        
        db.commit()
        return count
    
    @staticmethod
    def get_session_questions(db: Session, session_id: str) -> List[SessionQuestion]:
        """Get all questions asked in a session with their answers"""
        return db.query(SessionQuestion).filter(
            SessionQuestion.session_id == session_id
        ).order_by(SessionQuestion.question_order).all()


# Singleton instance
question_service = QuestionService()
