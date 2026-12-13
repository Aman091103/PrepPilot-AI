"""
Interview Orchestrator - Routes between agents and manages interview flow

Flow:
1. WELCOME → User starts interview
2. QUESTIONING → Question Agent generates question
3. EVALUATING → User answers, Evaluation Agent scores
4. CODING → (Optional) Coding Agent for code questions
5. COMPLETE → SWOT Agent generates final analysis

Time Tracking:
- Each question has an estimated_time
- Answers exceeding time limit are rejected
- Quick answers (< 30s) are checked for cheating
"""
from typing import Dict, Any, Optional, List
from enum import Enum
from sqlalchemy.orm import Session
import json


class InterviewState(str, Enum):
    """States of the interview conversation."""
    WELCOME = "welcome"                    # Initial greeting
    GATHERING_INFO = "gathering_info"      # Collecting project details
    QUESTIONING = "questioning"            # AI asked a question, waiting for answer
    AWAITING_CODE = "awaiting_code"        # Waiting for code submission
    COMPLETE = "complete"                  # Interview finished


class Orchestrator:
    """
    Central controller for interview flow.
    
    Manages state transitions and routes to appropriate agents:
    - QuestionAgent: Generates interview questions using RAG
    - EvaluationAgent: Evaluates candidate answers
    - CodingAgent: Handles coding questions and reviews code
    - CheatingAgent: Detects suspicious quick submissions
    - SwotAgent: Generates final SWOT analysis
    
    Question Flow: 5 theoretical → 4 practical → 2 coding (11 total)
    """
    
    def __init__(
        self,
        question_agent,
        evaluation_agent,
        coding_agent,
        swot_agent,
        llm_service,
        cheating_agent=None
    ):
        self.question_agent = question_agent
        self.evaluation_agent = evaluation_agent
        self.coding_agent = coding_agent
        self.swot_agent = swot_agent
        self.llm_service = llm_service
        self.cheating_agent = cheating_agent
        
        # Question flow for testing: 2 theoretical, 1 practical, 1 coding (4 total)
        self.max_questions = 4
        self.theoretical_count = 2  # Questions 0-1
        self.practical_count = 1    # Question 2
        self.coding_count = 1       # Question 3
    
    async def start_session(
        self,
        employee_name: str,
        client_name: str = None,
        role: str = None,
        skills: List[str] = None,
        experience_level: str = "mid",
        job_description: str = "",
        needs_project_info: bool = False
    ) -> Dict[str, Any]:
        """
        Initialize a new interview session.
        
        If needs_project_info is True, start in GATHERING_INFO state.
        Otherwise, start in WELCOME state with provided project info.
        
        Returns session context with welcome message.
        """
        session_context = {
            "employee_name": employee_name,
            "client_name": client_name,
            "role": role,
            "skills": skills,
            "experience_level": experience_level,
            "job_description": job_description,  # For enhanced SWOT analysis
            "question_index": 0,
            "questions_asked": [],
            "answers": [],
            "evaluations": [],
            "interview_history": [],  # Full Q&A history for SWOT
            "current_question": None,
            "current_question_metadata": {}
        }
        
        if needs_project_info:
            # Need to gather project information first
            session_context["state"] = InterviewState.GATHERING_INFO.value
            welcome_message = self._generate_info_gathering_message(employee_name)
        else:
            # Have project info, proceed to welcome
            session_context["state"] = InterviewState.WELCOME.value
            welcome_message = self._generate_welcome_message(
                name=employee_name,
                role=role,
                client=client_name,
                skills=skills
            )
        
        return {
            "message": welcome_message,
            "state": session_context["state"],
            "session_context": session_context
        }
    
    async def process_message(
        self,
        user_message: str,
        session_context: Dict[str, Any],
        time_spent: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Process user message and route to appropriate agent.
        
        Args:
            user_message: The user's response
            session_context: Current session state
            time_spent: Time taken to answer in seconds (optional)
        
        State Machine:
        WELCOME → (user ready) → QUESTIONING
        QUESTIONING → (user answers) → evaluate → QUESTIONING (next) or COMPLETE
        AWAITING_CODE → (user submits code) → code review → QUESTIONING (next) or COMPLETE
        """
        current_state = session_context.get("state", "welcome")
        
        # Route based on current state
        if current_state == InterviewState.WELCOME.value:
            return await self._handle_welcome(user_message, session_context)
        
        elif current_state == InterviewState.GATHERING_INFO.value:
            return await self._handle_gathering_info(user_message, session_context)
        
        elif current_state == InterviewState.QUESTIONING.value:
            return await self._handle_answer(user_message, session_context, time_spent)
        
        elif current_state == InterviewState.AWAITING_CODE.value:
            return await self._handle_code_submission(user_message, session_context)
        
        elif current_state == InterviewState.COMPLETE.value:
            return {
                "message": "This interview has been completed. Thank you for participating!",
                "state": InterviewState.COMPLETE.value,
                "is_complete": True
            }
        
        return {"message": "Unknown state", "error": True}
    
    async def _handle_welcome(
        self,
        user_message: str,
        session_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle welcome state - start questioning when user is ready."""
        
        # User acknowledged welcome, generate first question
        session_context["state"] = InterviewState.QUESTIONING.value
        return await self._generate_next_question(session_context)
    
    async def _handle_gathering_info(
        self,
        user_message: str,
        session_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Parse user message to extract project info."""
        
        extraction_prompt = f"""Extract interview details from this conversational message:

"{user_message}"

The user is telling you about their job interview. Extract:
1. client_name: The company they're interviewing at (e.g., Amazon, Google, Microsoft)
2. role: The job position (e.g., Data Engineer, Software Developer, Backend Engineer)
3. skills: Technical skills mentioned (e.g., Python, Java, SQL, AWS, Spark)

Respond ONLY with valid JSON, no other text:
{{"client_name": "company name or null", "role": "job title or null", "skills": ["skill1", "skill2"] or []}}

Examples:
- "Amazon for data engineering, skills Java Python SQL" → {{"client_name": "Amazon", "role": "Data Engineer", "skills": ["Java", "Python", "SQL"]}}
- "I'm interviewing at Google as a backend developer" → {{"client_name": "Google", "role": "Backend Developer", "skills": []}}

Now extract from the user's message above:"""
        
        messages = [
            {"role": "system", "content": "You are a data extraction assistant. Extract information from conversational text and return ONLY valid JSON. Be flexible with how users express things - 'data engineering' means 'Data Engineer' role, etc."},
            {"role": "user", "content": extraction_prompt}
        ]
        
        response = await self.llm_service.generate_completion(
            messages=messages,
            temperature=0.1,
            max_tokens=200
        )
        
        print(f"Extraction response: {response}")  # Debug logging
        
        try:
            import re
            # Remove markdown code blocks if present
            response = re.sub(r'```json\s*', '', response)
            response = re.sub(r'```\s*', '', response)
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                extracted = json.loads(json_match.group())
                print(f"Extracted data: {extracted}")  # Debug logging
            else:
                print(f"No JSON found in response: {response}")
                extracted = {}
        except Exception as e:
            print(f"JSON parsing error: {e}, response: {response}")
            extracted = {}
        
        # Update context with extracted info
        if extracted.get("client_name"):
            session_context["client_name"] = extracted["client_name"]
        if extracted.get("role"):
            session_context["role"] = extracted["role"]
        if extracted.get("skills") and len(extracted["skills"]) > 0:
            session_context["skills"] = extracted["skills"]
        
        # Check if we have all required info
        missing = []
        if not session_context.get("client_name"):
            missing.append("client/company name")
        if not session_context.get("role"):
            missing.append("role/position")
        if not session_context.get("skills") or len(session_context.get("skills", [])) == 0:
            missing.append("technical skills")
        
        if missing:
            missing_str = ", ".join(missing)
            return {
                "message": f"Got it! I still need: {missing_str}. Please provide these details.",
                "state": InterviewState.GATHERING_INFO.value,
                "session_context": session_context
            }
        
        # All info gathered - move to welcome
        welcome = self._generate_welcome_message(
            name=session_context.get("employee_name", "there"),
            role=session_context["role"],
            client=session_context["client_name"],
            skills=session_context["skills"]
        )
        session_context["state"] = InterviewState.WELCOME.value
        
        return {
            "message": welcome,
            "state": InterviewState.WELCOME.value,
            "session_context": session_context
        }
    
    async def _handle_answer(
        self,
        user_answer: str,
        session_context: Dict[str, Any],
        time_spent: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Process user's answer to a question.
        
        Flow:
        1. Check time constraints (reject if over limit or suspicious)
        2. Evaluate the answer using EvaluationAgent
        3. Store evaluation
        4. Generate next question or complete interview
        """
        # Debug logging
        print(f"\n[Orchestrator._handle_answer] time_spent={time_spent}, answer_len={len(user_answer)}")
        
        current_question = session_context.get("current_question", "")
        question_metadata = session_context.get("current_question_metadata", {})
        estimated_time = question_metadata.get("estimated_time", 180)  # Default 3 mins
        
        # Initialize time tracking in session if not present
        if "time_tracking" not in session_context:
            session_context["time_tracking"] = {
                "questions_on_time": 0,
                "questions_late": 0,
                "questions_flagged": 0,
                "total_time_spent": 0,
                "warnings": []
            }
        
        # Initialize cheating detection variables
        cheating_detected = False
        cheating_reason = ""
        late_submission = False
        
        # Step 1: Time validation (only if time_spent is provided)
        time_status = "normal"
        if time_spent is not None:
            session_context["time_tracking"]["total_time_spent"] += time_spent
            
            # Check for time exceeded - mark as late but DON'T reject
            if time_spent > estimated_time:
                session_context["time_tracking"]["questions_late"] += 1
                late_submission = True
                time_status = "late"
            
            # Check for suspicious typing speed using cheating agent
            # Calculate typing speed to decide if we need to check
            answer_length = len(user_answer.strip())
            word_count = len(user_answer.split())
            chars_per_second = answer_length / max(time_spent, 1)
            
            # Normal typing: ~40 WPM = 3-4 chars/sec
            # Fast typing: ~80 WPM = 6-7 chars/sec
            # Suspicious: > 8 chars/sec for substantial content (>30 chars)
            should_check_cheating = (
                self.cheating_agent and 
                answer_length > 30 and  # Only check substantial answers
                chars_per_second > 5    # Faster than 5 chars/sec warrants a check
            )
            
            if should_check_cheating:
                cheating_result = await self.cheating_agent.execute({
                    "question": current_question,
                    "answer": user_answer,
                    "time_spent": time_spent,
                    "estimated_time": estimated_time,
                    "question_type": question_metadata.get("question_type", "theoretical")
                })
                
                time_status = cheating_result.get("time_status", "normal")
                
                if cheating_result.get("recommendation") == "reject_and_reask":
                    # Don't reject - instead mark as cheating for 0 score evaluation
                    cheating_detected = True
                    cheating_reason = cheating_result.get("reason", "Suspicious submission detected")
                    session_context["time_tracking"]["questions_flagged"] += 1
                    session_context["time_tracking"]["warnings"].append({
                        "question_index": session_context["question_index"],
                        "reason": cheating_reason
                    })
                elif cheating_result.get("recommendation") == "warn":
                    session_context["time_tracking"]["warnings"].append({
                        "question_index": session_context["question_index"],
                        "reason": cheating_result.get("reason", "Quick submission noted")
                    })
            
            # Track on-time submissions
            if time_status == "normal":
                session_context["time_tracking"]["questions_on_time"] += 1
        
        # Check if answer contains code (from code editor)
        has_code = "```code" in user_answer or "```" in user_answer
        
        # Step 2: Evaluate the answer first (we need feedback even for late/cheating)
        eval_context = {
            "question": current_question,
            "answer": user_answer,
            "role": session_context["role"],
            "skills": session_context["skills"],
            "difficulty": question_metadata.get("difficulty", "medium"),
            "expected_concepts": question_metadata.get("expected_concepts", []),
            "question_type": question_metadata.get("question_type", "theoretical"),
            "has_code": has_code
        }
        
        # Get actual evaluation feedback
        actual_evaluation = await self.evaluation_agent.execute(eval_context)
        
        # Step 3: Apply penalties for late submission or cheating (score becomes 0)
        if late_submission:
            # Late submission: Score 0 but keep the feedback
            time_over = time_spent - estimated_time
            mins_over = time_over // 60
            secs_over = time_over % 60
            
            evaluation = {
                "score": 0,
                "technical_accuracy": 0,
                "completeness": 0,
                "communication": 0,
                "strengths": actual_evaluation.get("strengths", []),
                "improvements": actual_evaluation.get("improvements", []) + ["Time management - exceeded the time limit"],
                "feedback": f"**⚠️ Time Limit Exceeded - Score: 0/10**\n\nYou took {time_spent // 60}:{time_spent % 60:02d} but the time limit was {estimated_time // 60}:{estimated_time % 60:02d} (exceeded by {mins_over}:{secs_over:02d}).\n\n**Feedback on your answer:**\n{actual_evaluation.get('feedback', 'No feedback available.')}",
                "late_submission": True,
                "original_score": actual_evaluation.get("score", 0)
            }
        elif cheating_detected:
            # Cheating detected: Score 0 but keep the feedback
            evaluation = {
                "score": 0,
                "technical_accuracy": 0,
                "completeness": 0,
                "communication": 0,
                "strengths": [],
                "improvements": ["Answer was flagged for suspicious submission patterns"],
                "feedback": f"**⚠️ Answer Flagged - Score: 0/10**\n\nYour answer was flagged due to suspicious submission patterns ({cheating_reason}).\n\n**Feedback on your answer:**\n{actual_evaluation.get('feedback', 'No feedback available.')}",
                "cheating_detected": True,
                "cheating_reason": cheating_reason,
                "original_score": actual_evaluation.get("score", 0)
            }
        else:
            # Normal evaluation
            evaluation = actual_evaluation
        
        # Add time info to evaluation
        if time_spent is not None:
            evaluation["time_spent"] = time_spent
            evaluation["estimated_time"] = estimated_time
            evaluation["time_status"] = time_status
        
        # Store in history
        session_context["answers"].append(user_answer)
        session_context["evaluations"].append(evaluation)
        session_context["interview_history"].append({
            "question": current_question,
            "answer": user_answer,
            "score": evaluation.get("score", 5),
            "feedback": evaluation.get("feedback", ""),
            "type": question_metadata.get("question_type", "technical"),
            "question_index": session_context["question_index"],
            "time_spent": time_spent,
            "estimated_time": estimated_time,
            "time_status": time_status,
            "cheating_detected": evaluation.get("cheating_detected", False),
            "late_submission": evaluation.get("late_submission", False)
        })
        
        # Step 4: Build response with feedback
        # For late submissions and cheating, the feedback already includes the penalty message
        if evaluation.get("late_submission") or evaluation.get("cheating_detected"):
            # Feedback already formatted with penalty info
            feedback_msg = f"**Score: {evaluation.get('score', 0)}/10**\n\n{evaluation.get('feedback', '')}"
            
            if evaluation.get("improvements"):
                feedback_msg += "\n\n**Areas for Improvement:**\n"
                for imp in evaluation.get("improvements", []):
                    feedback_msg += f"- {imp}\n"
        else:
            # Normal evaluation feedback
            feedback_msg = self._format_evaluation_feedback(evaluation)
            
            # Add time feedback if applicable
            if time_spent is not None and time_status == "normal":
                time_pct = int((time_spent / estimated_time) * 100)
                if time_pct <= 50:
                    feedback_msg += f"\n\n⏱️ *Excellent time management! Answered in {time_spent // 60}:{time_spent % 60:02d} ({time_pct}% of time limit)*"
                elif time_pct <= 80:
                    feedback_msg += f"\n\n⏱️ *Good timing! Used {time_pct}% of available time*"
        
        # Step 5: Check if interview is complete
        session_context["question_index"] += 1
        
        if session_context["question_index"] >= self.max_questions:
            # Generate SWOT analysis
            return await self._complete_interview(session_context, feedback_msg)
        
        # Step 6: Generate next question
        next_q_result = await self._generate_next_question(session_context)
        
        # Combine feedback with next question - no count shown
        combined_message = f"{feedback_msg}\n\n---\n\n{next_q_result['message']}"
        
        return {
            "message": combined_message,
            "spoken_question": next_q_result.get("spoken_question"),
            "written_context": next_q_result.get("written_context"),
            "state": next_q_result["state"],
            "session_context": session_context,
            "evaluation": evaluation,
            "question_number": session_context["question_index"] + 1,
            "total_questions": self.max_questions,
            "question_type": next_q_result.get("question_type"),
            "estimated_time": next_q_result.get("estimated_time"),
            "time_status": time_status
        }
    
    async def _handle_code_submission(
        self,
        code: str,
        session_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle code submission for coding questions."""
        
        current_question = session_context.get("current_question", "")
        question_metadata = session_context.get("current_question_metadata", {})
        
        # Review code using CodingAgent
        code_context = {
            "question": current_question,
            "code": code,
            "language": question_metadata.get("language", "python"),
            "role": session_context["role"],
            "difficulty": question_metadata.get("difficulty", "medium")
        }
        
        review = await self.coding_agent.execute(code_context)
        
        # Store in history
        session_context["answers"].append(code)
        session_context["evaluations"].append(review)
        session_context["interview_history"].append({
            "question": current_question,
            "answer": f"[CODE]\n{code}",
            "score": review.get("score", 5),
            "feedback": review.get("feedback", ""),
            "type": "coding",
            "question_index": session_context["question_index"]
        })
        
        # Format code review feedback
        feedback_msg = self._format_code_review(review)
        
        # Move to next question or complete
        session_context["question_index"] += 1
        session_context["state"] = InterviewState.QUESTIONING.value
        
        if session_context["question_index"] >= self.max_questions:
            return await self._complete_interview(session_context, feedback_msg)
        
        next_q_result = await self._generate_next_question(session_context)
        combined_message = f"{feedback_msg}\n\n---\n\n{next_q_result['message']}"
        
        return {
            "message": combined_message,
            "state": next_q_result["state"],
            "session_context": session_context,
            "code_review": review
        }
    
    async def _generate_next_question(
        self,
        session_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate the next interview question using QuestionAgent."""
        
        question_index = session_context["question_index"]
        
        # Determine question type based on index
        # 0-4: theoretical, 5-8: practical, 9-10: coding
        if question_index < self.theoretical_count:
            question_type = "theoretical"
            is_coding = False
        elif question_index < self.theoretical_count + self.practical_count:
            question_type = "practical"
            is_coding = False
        else:
            question_type = "coding"
            is_coding = True
        
        # Prepare context for question agent
        agent_context = {
            "client_name": session_context["client_name"],
            "role": session_context["role"],
            "skills": session_context["skills"],
            "question_index": question_index,
            "total_questions": self.max_questions,
            "questions_asked": session_context.get("questions_asked", []),
            "experience_level": session_context.get("experience_level", "mid"),
            "is_coding_question": is_coding,
            "question_type": question_type  # theoretical, practical, or coding
        }
        
        # Generate question using RAG
        result = await self.question_agent.execute(agent_context)
        
        # Update session context
        session_context["current_question"] = result["question"]
        session_context["current_question_metadata"] = result.get("metadata", {})
        session_context["current_question_metadata"]["question_type"] = question_type
        session_context["current_question_metadata"]["estimated_time"] = result.get("estimated_time", 180)
        session_context["questions_asked"].append(result["question"])
        
        # Set appropriate state
        if is_coding:
            session_context["state"] = InterviewState.AWAITING_CODE.value
        else:
            session_context["state"] = InterviewState.QUESTIONING.value
        
        # Build message - don't show question count
        spoken_question = result.get("spoken_question", result["question"])
        written_context = result.get("written_context")
        
        # For display, we show full question
        message = result["question"]
        
        if is_coding:
            message += "\n\n*Please provide your code solution in the code editor.*"
        
        return {
            "message": message,
            "spoken_question": spoken_question,
            "written_context": written_context,
            "state": session_context["state"],
            "session_context": session_context,
            "question_metadata": result.get("metadata", {}),
            "question_number": question_index + 1,
            "total_questions": self.max_questions,
            "question_type": question_type,
            "estimated_time": result.get("estimated_time", 180)
        }
    
    async def _complete_interview(
        self,
        session_context: Dict[str, Any],
        final_feedback: str
    ) -> Dict[str, Any]:
        """Complete the interview and generate enhanced SWOT analysis."""
        
        session_context["state"] = InterviewState.COMPLETE.value
        
        # Build enhanced context for SWOT analysis
        # Include client expectations, JD, evaluations for success prediction
        swot_context = {
            "interview_history": session_context["interview_history"],
            "role": session_context["role"],
            "skills": session_context["skills"],
            "client_name": session_context["client_name"],
            "job_description": session_context.get("job_description", ""),
            "experience_level": session_context.get("experience_level", "mid"),
            "evaluations": session_context["evaluations"]  # Full evaluations with strengths/improvements
        }
        
        swot_result = await self.swot_agent.execute(swot_context)
        
        # Format completion message
        completion_msg = self._format_completion_message(swot_result, final_feedback)
        
        return {
            "message": completion_msg,
            "state": InterviewState.COMPLETE.value,
            "is_complete": True,
            "session_context": session_context,
            "swot_analysis": swot_result
        }
    
    def _generate_info_gathering_message(self, name: str) -> str:
        """Generate brief message to gather project information."""
        return f"""Hello {name}! Welcome to your interview prep.

I need some details about your role. Please tell me: the client or company name, your role or position, and key technical skills.

For example: I'm interviewing at Amazon for a Data Engineer role, skills are Python, AWS, and SQL.

What role are you preparing for?"""

    def _generate_welcome_message(
        self,
        name: str,
        role: str,
        client: str,
        skills: List[str]
    ) -> str:
        """Generate brief welcome message for interview."""
        
        skills_str = ", ".join(skills[:3]) if skills else "relevant skills"
        
        return f"""Hello {name}! Ready for your {role} interview at {client}.

Key skills we'll cover: {skills_str}.

I'll ask {self.max_questions} questions. Take your time and be specific with examples.

Ready? Say yes to begin!"""

    def _format_evaluation_feedback(self, evaluation: Dict[str, Any]) -> str:
        """
        Format evaluation into natural, conversational feedback.
        
        Includes score in standardized format for voice processing.
        """
        
        score = evaluation.get("score", 5)
        feedback = evaluation.get("feedback", "")
        strengths = evaluation.get("strengths", [])
        improvements = evaluation.get("improvements", [])
        
        msg_parts = []
        
        # Add score at the top (for voice processing detection)
        msg_parts.append(f"**Score: {score}/10**")
        msg_parts.append(f"**Feedback:** {feedback}" if feedback else "Thanks for your answer.")
        
        # Optionally add specific highlights (but keep it conversational)
        if score >= 7 and strengths:
            # For good answers, briefly highlight what was great
            strength_list = "\n".join([f"- {s}" for s in strengths[:2]])
            msg_parts.append(f"**Strengths:**\n{strength_list}")
        
        if score < 7 and improvements:
            # For weaker answers, give actionable suggestions
            improvement_list = "\n".join([f"- {i}" for i in improvements[:2]])
            msg_parts.append(f"**Areas for Improvement:**\n{improvement_list}")
        
        return "\n\n".join(msg_parts)
    
    def _format_code_review(self, review: Dict[str, Any]) -> str:
        """
        Format code review into natural, conversational feedback.
        
        Includes score in standardized format matching _format_evaluation_feedback.
        """
        
        feedback = review.get("feedback", "")
        issues = review.get("issues", [])
        score = review.get("score", 5)
        strengths = review.get("strengths", [])
        improvements = review.get("improvements", [])
        
        msg_parts = []
        
        # Add score at the top (matching _format_evaluation_feedback format)
        msg_parts.append(f"**Score: {score}/10**")
        
        # Primary feedback from LLM
        msg_parts.append(f"**Feedback:** {feedback}" if feedback else "Thanks for your code submission.")
        
        # Add strengths for good answers
        if score >= 7 and strengths:
            strength_list = "\n".join([f"- {s}" for s in strengths[:2]])
            msg_parts.append(f"**Strengths:**\n{strength_list}")
        
        # Add improvements for weaker answers
        if score < 7 and improvements:
            improvement_list = "\n".join([f"- {i}" for i in improvements[:2]])
            msg_parts.append(f"**Areas for Improvement:**\n{improvement_list}")
        
        # Add specific issues if there are significant ones
        if issues:
            important_issues = [
                issue.get("message", "") 
                for issue in issues[:2] 
                if issue.get("severity") in ["error", "warning"]
            ]
            if important_issues:
                msg_parts.append(f"Something to note: {important_issues[0]}")
        
        # Time/space complexity if provided
        if review.get("time_complexity"):
            msg_parts.append(f"Your solution has {review['time_complexity']} time complexity.")
        
        return "\n\n".join(msg_parts)
    
    def _format_completion_message(
        self,
        swot: Dict[str, Any],
        final_feedback: str
    ) -> str:
        """Format interview completion message with enhanced SWOT and success prediction."""
        
        recommendation = swot.get("recommendation", "NEEDS_MORE_PREP")
        scores = swot.get("scores", {})
        overall_score = scores.get("overall", 50)
        
        # Get success prediction
        prediction = swot.get("interview_success_prediction", {})
        success_probability = prediction.get("probability_percentage", 50)
        success_verdict = prediction.get("verdict", "BORDERLINE")
        success_reasoning = prediction.get("reasoning", "")
        
        # Get performance vs expectations
        perf_vs_exp = swot.get("performance_vs_expectations", {})
        perf_verdict = perf_vs_exp.get("overall_verdict", "MEETS")
        
        # Get client expectations summary
        client_summary = swot.get("client_expectations_summary", {})
        what_client_wants = client_summary.get("what_client_wants", "")
        
        msg = f"""{final_feedback}

---

🎯 Interview Complete!

Thank you for completing the interview session.

═══════════════════════════════════════
📊 OVERALL ASSESSMENT
═══════════════════════════════════════

📈 Score: {overall_score}/100
📋 Recommendation: {recommendation.replace('_', ' ')}
🎯 Performance vs Expectations: {perf_verdict.replace('_', ' ')}

═══════════════════════════════════════
🔮 INTERVIEW SUCCESS PREDICTION
═══════════════════════════════════════

Probability of clearing real interview: {success_probability}%
Verdict: {success_verdict.replace('_', ' ')}

{success_reasoning}

═══════════════════════════════════════
📊 SCORE BREAKDOWN
═══════════════════════════════════════

• Technical Depth: {scores.get('technical_depth', 50)}/100
• Practical Application: {scores.get('practical_application', 50)}/100
• Communication: {scores.get('communication', 50)}/100
• Problem Solving: {scores.get('problem_solving', 50)}/100

"""
        
        # Add what client is looking for
        if what_client_wants:
            msg += f"""═══════════════════════════════════════
🏢 WHAT THE CLIENT EXPECTS
═══════════════════════════════════════

{what_client_wants}

"""
        
        # Add critical gaps if any
        gap_analysis = swot.get("gap_analysis", {})
        skill_gaps = gap_analysis.get("skill_gaps", [])
        if skill_gaps:
            msg += """═══════════════════════════════════════
⚠️ CRITICAL GAPS (Where You Need Work)
═══════════════════════════════════════

"""
            for gap in skill_gaps[:3]:
                severity_emoji = "🔴" if gap.get("severity") == "critical" else "🟡"
                msg += f"{severity_emoji} {gap.get('skill')}: Expected {gap.get('expected')}/10, Your score: {gap.get('actual')}/10\n"
            msg += "\n"
        
        # Add strengths
        strengths = swot.get("strengths", [])
        if strengths:
            msg += """═══════════════════════════════════════
✅ KEY STRENGTHS
═══════════════════════════════════════

"""
            for s in strengths[:3]:
                if isinstance(s, dict):
                    msg += f"• {s.get('area', 'General')}: {s.get('description', '')}\n"
                else:
                    msg += f"• {s}\n"
            msg += "\n"
        
        # Add improvement areas
        weaknesses = swot.get("weaknesses", [])
        if weaknesses:
            msg += """═══════════════════════════════════════
📝 AREAS FOR IMPROVEMENT
═══════════════════════════════════════

"""
            for w in weaknesses[:3]:
                if isinstance(w, dict):
                    severity = w.get('severity', 'minor')
                    severity_emoji = "🔴" if severity == "critical" else "🟡" if severity == "moderate" else "🟢"
                    msg += f"{severity_emoji} {w.get('area', 'General')}: {w.get('description', '')}\n"
                else:
                    msg += f"• {w}\n"
            msg += "\n"
        
        # Add improvement roadmap
        roadmap = swot.get("improvement_roadmap", {})
        immediate_focus = roadmap.get("immediate_focus", [])
        if immediate_focus:
            msg += """═══════════════════════════════════════
🎯 IMPROVEMENT ROADMAP (Before Real Interview)
═══════════════════════════════════════

"""
            for i, focus in enumerate(immediate_focus[:3], 1):
                msg += f"{i}. {focus}\n"
            msg += "\n"
        
        # Add final verdict
        final_verdict = swot.get("final_verdict", "")
        if final_verdict:
            msg += f"""═══════════════════════════════════════
💡 FINAL VERDICT
═══════════════════════════════════════

{final_verdict}

"""
        
        msg += "---\n⚠️ This assessment is AI-generated and should be used as a guide for preparation."
        
        return msg


# Factory function to create orchestrator with all agents
def create_orchestrator(
    question_agent,
    evaluation_agent,
    coding_agent,
    swot_agent,
    llm_service
) -> Orchestrator:
    """Create an orchestrator with all required agents."""
    return Orchestrator(
        question_agent=question_agent,
        evaluation_agent=evaluation_agent,
        coding_agent=coding_agent,
        swot_agent=swot_agent,
        llm_service=llm_service
    )
