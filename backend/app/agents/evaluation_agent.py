"""
Evaluation Agent - Evaluates candidate answers

Flow:
1. Receive question + answer (may include code)
2. Analyze answer quality dynamically
3. Return score (1-10) + constructive feedback
"""
from app.agents.base import BaseAgent
from typing import Dict, Any, List, Optional
import json
import re


class EvaluationAgent(BaseAgent):
    """
    Evaluates candidate answers and provides structured feedback.
    
    Scoring Criteria:
    - Technical Accuracy (40%)
    - Completeness (25%)
    - Communication Clarity (20%)
    - Real-world Application (15%)
    """
    
    def __init__(self, llm_service):
        super().__init__(llm_service)
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate the candidate's answer.
        
        Args:
            context: Contains question, answer, role, skills, etc.
        
        Returns:
            Evaluation with score, feedback, and follow-up suggestion
        """
        question = context.get("question", "")
        answer = context.get("answer", "")
        role = context.get("role", "Software Engineer")
        skills = context.get("skills", [])
        difficulty = context.get("difficulty", "medium")
        expected_concepts = context.get("expected_concepts", [])
        question_type = context.get("question_type", "theoretical")
        has_code = context.get("has_code", False) or "```" in answer
        
        # Extract code from answer if present
        code_content = self._extract_code(answer) if has_code else None
        text_content = self._extract_text(answer) if has_code else answer
        
        # Build evaluation prompt
        prompt = self._build_evaluation_prompt(
            question=question,
            answer=text_content,
            code=code_content,
            role=role,
            skills=skills,
            difficulty=difficulty,
            expected_concepts=expected_concepts,
            question_type=question_type
        )
        
        # Call LLM for evaluation - using dynamic, interactive approach
        messages = [
            {
                "role": "system",
                "content": self._get_dynamic_evaluation_system_prompt()
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        try:
            response = await self.llm_service.generate_completion(
                messages=messages,
                temperature=0.3,  # Lower temperature for consistent evaluation
                max_tokens=800
            )
            
            # Parse JSON response
            evaluation = self._parse_evaluation(response)
            
            return {
                "type": "evaluation",
                "score": evaluation.get("score", 5),
                "technical_accuracy": evaluation.get("technical_accuracy", 5),
                "completeness": evaluation.get("completeness", 5),
                "communication": evaluation.get("communication", 5),
                "strengths": evaluation.get("strengths", []),
                "improvements": evaluation.get("improvements", []),
                "feedback": evaluation.get("feedback", "Thank you for your answer."),
                "follow_up_needed": evaluation.get("follow_up_needed", False),
                "follow_up_question": evaluation.get("follow_up_question", None),
                "metadata": {
                    "question": question,
                    "answer_length": len(answer),
                    "difficulty": difficulty,
                    "has_code": has_code,
                    "question_type": question_type
                }
            }
            
        except Exception as e:
            print(f"Error in evaluation: {e}")
            return self._default_evaluation(question, answer)
    
    def _get_dynamic_evaluation_system_prompt(self) -> str:
        """Dynamic system prompt that handles all situations naturally"""
        return """You are an experienced, friendly technical interviewer conducting a real interview.

YOUR APPROACH:
- Be natural and conversational - respond like a real person, not a script
- Adapt your feedback based on what the candidate actually said
- Be encouraging but honest
- If the answer is great, celebrate it genuinely
- If the answer needs work, guide them constructively
- Never use canned responses - every evaluation should feel personalized

SCORING (0-10):
- 0-2: No meaningful attempt or completely off-topic
- 3-4: Shows some understanding but significant gaps
- 5-6: Partial understanding, covers basics
- 7-8: Good answer, demonstrates solid knowledge
- 9-10: Excellent, exceeds expectations

IMPORTANT:
- Judge the CONTENT, not just the length
- A short, precise answer can score higher than a long, rambling one
- Give credit for practical examples and real-world insights
- For code questions, evaluate correctness, efficiency, and style

Respond ONLY with valid JSON in this format:
{
    "score": <number 0-10>,
    "technical_accuracy": <number 0-10>,
    "completeness": <number 0-10>,
    "communication": <number 0-10>,
    "strengths": ["specific strength 1", "specific strength 2"],
    "improvements": ["specific area 1", "specific area 2"],
    "feedback": "Natural, conversational feedback that feels like a real interviewer talking",
    "follow_up_needed": <true/false>,
    "follow_up_question": "Optional clarifying question if needed"
}"""
    
    def _extract_code(self, answer: str) -> Optional[str]:
        """Extract code blocks from answer"""
        code_match = re.search(r'```(?:code|python|sql|java|scala|javascript)?\n?([\s\S]*?)```', answer)
        if code_match:
            return code_match.group(1).strip()
        return None
    
    def _extract_text(self, answer: str) -> str:
        """Extract text content, removing code blocks"""
        text = re.sub(r'```[\s\S]*?```', '', answer)
        return text.strip()
    
    def _build_evaluation_prompt(
        self,
        question: str,
        answer: str,
        role: str,
        skills: List[str],
        difficulty: str,
        expected_concepts: List[str],
        code: Optional[str] = None,
        question_type: str = "theoretical"
    ) -> str:
        """Build the evaluation prompt - dynamic and adaptive."""
        
        concepts_text = ""
        if expected_concepts:
            concepts_text = f"\n\nKey concepts that might be relevant: {', '.join(expected_concepts)}"
        
        # Build code section if present
        code_section = ""
        if code:
            code_section = f"""
**Code Submitted:**
```
{code}
```

For the code, evaluate:
- Correctness: Does it solve the problem?
- Efficiency: Is the approach reasonable?
- Code quality: Readable, well-structured?
- Edge cases: Considered potential issues?
"""
        
        # Determine question type context
        type_context = ""
        if question_type == "coding":
            type_context = "\nThis is a CODING question - weight the code implementation heavily in your evaluation."
        elif question_type == "practical":
            type_context = "\nThis is a PRACTICAL question - look for real-world understanding and applied knowledge."
        else:
            type_context = "\nThis is a THEORETICAL question - focus on conceptual understanding and clarity of explanation."
        
        return f"""Evaluate this interview response naturally and fairly:

**Context:**
- Role: {role}
- Skills being assessed: {', '.join(skills)}
- Difficulty: {difficulty}
- Question Type: {question_type}
{type_context}

**Question Asked:**
{question}

**Candidate's Response:**
{answer if answer else "[No verbal/text response]"}
{code_section}
{concepts_text}

**Your Task:**
Evaluate this response as if you were the interviewer having a real conversation. Consider:

1. Did they actually attempt to answer? (An honest "I'm not sure, but here's what I think..." is better than silence)
2. Is their understanding on the right track, even if not perfect?
3. For code: Does it work or show good problem-solving approach?
4. Did they communicate their thought process clearly?

Be fair - not everyone knows everything, and showing how you think is valuable. But also be honest if the response misses the mark entirely.

Provide your evaluation in JSON format."""

    def _parse_evaluation(self, response: str) -> Dict[str, Any]:
        """Parse LLM response to extract evaluation JSON."""
        try:
            # Try to find JSON in response
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                return json.loads(json_match.group())
            return {}
        except json.JSONDecodeError:
            return {}
    
    def _default_evaluation(self, question: str, answer: str) -> Dict[str, Any]:
        """Return default evaluation if parsing fails."""
        # Be more conservative in default scoring
        answer_length = len(answer.strip())
        
        # Adjust default score based on answer length and content
        if answer_length < 20:
            default_score = 1
        elif answer_length < 50:
            default_score = 3
        else:
            default_score = 5
            
        return {
            "type": "evaluation",
            "score": default_score,
            "technical_accuracy": default_score,
            "completeness": default_score,
            "communication": default_score,
            "strengths": ["Provided a response"],
            "improvements": [
                "Provide more detailed explanations",
                "Include specific examples or use cases",
                "Demonstrate deeper technical understanding"
            ],
            "feedback": "Thank you for your response. To improve your score, provide more comprehensive answers with specific technical details and real-world examples.",
            "follow_up_needed": False,
            "follow_up_question": None,
            "metadata": {
                "question": question,
                "answer_length": len(answer),
                "difficulty": "medium"
            }
        }


# Singleton instance
evaluation_agent = None

def get_evaluation_agent(llm_service):
    global evaluation_agent
    if evaluation_agent is None:
        evaluation_agent = EvaluationAgent(llm_service)
    return evaluation_agent
