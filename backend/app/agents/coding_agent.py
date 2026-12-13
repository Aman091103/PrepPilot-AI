"""
Coding Agent - Handles coding questions and evaluates code submissions

Flow:
1. Receive coding question + code submission
2. Analyze code for correctness, efficiency, style
3. Return detailed code review with score
"""
from app.agents.base import BaseAgent
from typing import Dict, Any, List, Optional
import json
import re


class CodingAgent(BaseAgent):
    """
    Evaluates code submissions for interview coding questions.
    
    Evaluation Criteria:
    - Correctness (40%)
    - Efficiency/Complexity (25%)
    - Code Quality/Style (20%)
    - Edge Cases Handling (15%)
    """
    
    def __init__(self, llm_service):
        super().__init__(llm_service)
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate the candidate's code submission.
        
        Args:
            context: Contains question, code, language, etc.
        
        Returns:
            Code review with score, issues, and suggestions
        """
        question = context.get("question", "")
        code = context.get("code", "")
        language = context.get("language", "python")
        role = context.get("role", "Software Engineer")
        difficulty = context.get("difficulty", "medium")
        
        # If no code provided, generate a coding question
        if not code:
            return await self._generate_coding_question(context)
        
        # Build code review prompt
        prompt = self._build_review_prompt(
            question=question,
            code=code,
            language=language,
            difficulty=difficulty
        )
        
        messages = [
            {
                "role": "system",
                "content": """You are an expert code reviewer evaluating interview coding solutions.

Provide your evaluation in the following JSON format ONLY:
{
    "score": <number 1-10>,
    "correctness": <number 1-10>,
    "efficiency": <number 1-10>,
    "code_quality": <number 1-10>,
    "edge_cases": <number 1-10>,
    "time_complexity": "O(n), O(n^2), etc.",
    "space_complexity": "O(1), O(n), etc.",
    "issues": [
        {"line": <number or null>, "severity": "error|warning|info", "message": "description"}
    ],
    "strengths": ["strength 1", "strength 2"],
    "improvements": ["improvement 1", "improvement 2"],
    "feedback": "Detailed constructive feedback paragraph",
    "would_pass": <true/false>
}

Be thorough but fair. Consider the difficulty level in your evaluation."""
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        try:
            response = await self.llm_service.generate_completion(
                messages=messages,
                temperature=0.2,  # Low temperature for consistent code review
                max_tokens=1000
            )
            
            review = self._parse_review(response)
            
            return {
                "type": "code_review",
                "score": review.get("score", 5),
                "correctness": review.get("correctness", 5),
                "efficiency": review.get("efficiency", 5),
                "code_quality": review.get("code_quality", 5),
                "edge_cases": review.get("edge_cases", 5),
                "time_complexity": review.get("time_complexity", "Unknown"),
                "space_complexity": review.get("space_complexity", "Unknown"),
                "issues": review.get("issues", []),
                "strengths": review.get("strengths", []),
                "improvements": review.get("improvements", []),
                "feedback": review.get("feedback", "Code submitted for review."),
                "would_pass": review.get("would_pass", True),
                "metadata": {
                    "question": question,
                    "language": language,
                    "code_length": len(code),
                    "difficulty": difficulty
                }
            }
            
        except Exception as e:
            print(f"Error in code review: {e}")
            return self._default_review(question, code, language)
    
    async def _generate_coding_question(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a coding question based on context."""
        
        role = context.get("role", "Software Engineer")
        skills = context.get("skills", ["Python"])
        difficulty = context.get("difficulty", "medium")
        focus_skill = context.get("focus_skill", skills[0] if skills else "Python")
        
        messages = [
            {
                "role": "system",
                "content": """You are a technical interviewer creating coding challenges.

Generate a coding question in the following JSON format ONLY:
{
    "question": "Clear problem statement",
    "examples": [
        {"input": "example input", "output": "expected output", "explanation": "why"}
    ],
    "constraints": ["constraint 1", "constraint 2"],
    "hints": ["hint 1", "hint 2"],
    "expected_approach": "Brief description of optimal approach",
    "time_limit_minutes": <number>,
    "starter_code": "Optional starter code template"
}

Create practical, real-world problems appropriate for the role and difficulty."""
            },
            {
                "role": "user", 
                "content": f"""Create a {difficulty} coding question for a {role} position.

Focus Area: {focus_skill}
Skills to test: {', '.join(skills)}

The question should:
- Be solvable in 10-20 minutes
- Test practical coding ability
- Have clear input/output examples
- Be relevant to the role"""
            }
        ]
        
        try:
            response = await self.llm_service.generate_completion(
                messages=messages,
                temperature=0.7,
                max_tokens=800
            )
            
            question_data = self._parse_review(response)
            
            return {
                "type": "coding_question",
                "question": question_data.get("question", "Write a function to solve the problem."),
                "examples": question_data.get("examples", []),
                "constraints": question_data.get("constraints", []),
                "hints": question_data.get("hints", []),
                "expected_approach": question_data.get("expected_approach", ""),
                "time_limit_minutes": question_data.get("time_limit_minutes", 15),
                "starter_code": question_data.get("starter_code", ""),
                "metadata": {
                    "focus_skill": focus_skill,
                    "difficulty": difficulty,
                    "role": role
                }
            }
            
        except Exception as e:
            print(f"Error generating coding question: {e}")
            return self._default_coding_question(focus_skill, difficulty)
    
    def _build_review_prompt(
        self,
        question: str,
        code: str,
        language: str,
        difficulty: str
    ) -> str:
        """Build the code review prompt."""
        
        return f"""Review this code submission:

**Coding Question:**
{question}

**Language:** {language}
**Difficulty:** {difficulty}

**Submitted Code:**
```{language}
{code}
```

Evaluate the code for:
1. Correctness - Does it solve the problem correctly?
2. Efficiency - Time and space complexity
3. Code Quality - Clean, readable, well-structured?
4. Edge Cases - Does it handle edge cases?

Provide your evaluation in JSON format."""

    def _parse_review(self, response: str) -> Dict[str, Any]:
        """Parse LLM response to extract review JSON."""
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                return json.loads(json_match.group())
            return {}
        except json.JSONDecodeError:
            return {}
    
    def _default_review(self, question: str, code: str, language: str) -> Dict[str, Any]:
        """Return default review if parsing fails."""
        return {
            "type": "code_review",
            "score": 5,
            "correctness": 5,
            "efficiency": 5,
            "code_quality": 5,
            "edge_cases": 5,
            "time_complexity": "Unknown",
            "space_complexity": "Unknown",
            "issues": [],
            "strengths": ["Code was submitted"],
            "improvements": ["Consider adding more comments"],
            "feedback": "Thank you for your code submission. It has been received for review.",
            "would_pass": True,
            "metadata": {
                "question": question,
                "language": language,
                "code_length": len(code)
            }
        }
    
    def _default_coding_question(self, focus_skill: str, difficulty: str) -> Dict[str, Any]:
        """Return default coding question if generation fails."""
        return {
            "type": "coding_question",
            "question": f"Write a function in {focus_skill} that reverses a string without using built-in reverse methods.",
            "examples": [
                {"input": "hello", "output": "olleh", "explanation": "Characters reversed"}
            ],
            "constraints": ["Do not use built-in reverse functions"],
            "hints": ["Consider using two pointers"],
            "expected_approach": "Two-pointer technique or stack",
            "time_limit_minutes": 10,
            "starter_code": "",
            "metadata": {
                "focus_skill": focus_skill,
                "difficulty": difficulty
            }
        }


# Singleton instance
coding_agent = None

def get_coding_agent(llm_service):
    global coding_agent
    if coding_agent is None:
        coding_agent = CodingAgent(llm_service)
    return coding_agent
