from app.agents.base import BaseAgent
from app.utils.prompts import (
    QUESTION_GENERATION_PROMPT, 
    render_template, 
    get_config,
    get_template
)
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session


class QuestionAgent(BaseAgent):
    """
    RAG-Based Question Generation Agent
    
    Flow:
    1. Retrieve similar questions from Vector DB (Qdrant)
    2. Use retrieved questions as context
    3. Generate new, tailored question using LLM
    
    Does NOT store questions - only generates them on-the-fly
    """
    
    def __init__(self, llm_service, vector_service, embedding_service):
        super().__init__(llm_service)
        self.vector_service = vector_service
        self.embedding_service = embedding_service
    
    async def execute(
        self, 
        context: Dict[str, Any],
        db: Optional[Session] = None
    ) -> Dict[str, Any]:
        """
        Generate question using RAG approach:
        1. Retrieve relevant questions from vector DB
        2. Generate new question based on retrieved context
        3. Split question into spoken part and written context
        
        Args:
            context: Interview context with client, role, skills, etc.
            db: Database session (optional, not used for questions)
        """
        
        # Extract context
        client = context.get("client_name", "Unknown Client")
        role = context.get("role", "Software Engineer")
        skills = context.get("skills", [])
        question_index = context.get("question_index", 0)
        total_questions = context.get("total_questions", 11)
        experience_level = context.get("experience_level", "mid")
        previous_questions = context.get("questions_asked", [])
        question_type = context.get("question_type", "theoretical")
        
        # Determine focus skill and difficulty for this question
        focus_skill = self._select_focus_skill(skills, question_index)
        difficulty = self._determine_difficulty(question_index, total_questions)
        category = question_type  # Use the passed question type
        
        # STEP 1: Retrieve similar questions from Vector DB using RAG
        retrieved_questions = await self._retrieve_similar_questions(
            client=client,
            role=role,
            focus_skill=focus_skill,
            skills=skills,
            difficulty=difficulty,
            category=category
        )
        
        # STEP 2: Generate new question using retrieved context + LLM
        generated_question = await self._generate_question_with_rag(
            client=client,
            role=role,
            skills=skills,
            focus_skill=focus_skill,
            difficulty=difficulty,
            category=category,
            experience_level=experience_level,
            retrieved_questions=retrieved_questions,
            previous_questions=previous_questions,
            question_index=question_index,
            total_questions=total_questions
        )
        
        # STEP 3: Split question into spoken and written parts
        spoken_question, written_context = self._split_question_for_voice(
            generated_question["text"],
            category
        )
        
        # STEP 4: Calculate estimated time based on difficulty and category
        estimated_time = self._calculate_estimated_time(difficulty, category)
        
        return {
            "question": generated_question["text"],  # Full question for display
            "spoken_question": spoken_question,      # Part to be spoken by AI
            "written_context": written_context,      # Part to show in code editor (tables, examples)
            "question_index": question_index,
            "question_number": question_index + 1,
            "total_questions": total_questions,
            "estimated_time": estimated_time,        # Time limit in seconds
            "source": "rag_generated",
            "metadata": {
                "skills": skills,
                "focus_skill": focus_skill,
                "difficulty": difficulty,
                "category": category,
                "question_type": question_type,
                "experience_level": experience_level,
                "client": client,
                "role": role,
                "retrieved_context_count": len(retrieved_questions),
                "expected_concepts": generated_question.get("expected_concepts", []),
                "estimated_time": estimated_time
            }
        }
    
    def _calculate_estimated_time(self, difficulty: str, category: str) -> int:
        """
        Calculate estimated time in seconds based on question difficulty and type.
        
        Time allocations:
        - Theoretical: 2-4 minutes (explain concepts)
        - Practical: 3-5 minutes (scenario-based thinking)
        - Coding: 5-8 minutes (write and explain code)
        
        Difficulty multipliers:
        - Easy: 0.8x
        - Medium: 1.0x
        - Hard: 1.3x
        """
        # Base times in seconds
        base_times = {
            "theoretical": 180,  # 3 minutes
            "practical": 240,    # 4 minutes
            "coding": 360        # 6 minutes
        }
        
        # Difficulty multipliers
        difficulty_multipliers = {
            "easy": 0.8,
            "medium": 1.0,
            "hard": 1.3
        }
        
        base_time = base_times.get(category, 180)
        multiplier = difficulty_multipliers.get(difficulty.lower(), 1.0)
        
        return int(base_time * multiplier)
    
    def _split_question_for_voice(self, question: str, category: str) -> tuple:
        """
        Split a question into spoken and written parts.
        
        For voice mode:
        - Spoken: The theoretical/conceptual part that can be answered verbally
        - Written: Code examples, table data, practical scenarios for the code editor
        
        Returns: (spoken_question, written_context)
        """
        import re
        
        # First check for explicit [SPOKEN] and [WRITTEN] markers
        spoken_match = re.search(r'\[SPOKEN\]:?\s*([\s\S]*?)(?=\[WRITTEN\]|$)', question, re.IGNORECASE)
        written_match = re.search(r'\[WRITTEN\]:?\s*([\s\S]*?)$', question, re.IGNORECASE)
        
        if spoken_match and written_match:
            spoken_question = spoken_match.group(1).strip()
            written_context = written_match.group(1).strip()
            return spoken_question, written_context
        
        # Otherwise, auto-detect code blocks and examples
        code_blocks = re.findall(r'```[\s\S]*?```', question)
        table_patterns = re.findall(r'\|.*\|[\s\S]*?\|.*\|', question)
        
        written_parts = []
        spoken_question = question
        
        # Remove code blocks from spoken part
        for code in code_blocks:
            spoken_question = spoken_question.replace(code, "")
            written_parts.append(code)
        
        # Remove tables from spoken part
        for table in table_patterns:
            spoken_question = spoken_question.replace(table, "")
            written_parts.append(table)
        
        # For coding questions, extract coding instructions
        if category == "coding":
            code_instruction_patterns = [
                r'(?:Write|Implement|Create|Build|Code|Develop)\s+(?:a|the)?\s*(?:code|function|query|script|program|method)[\s\S]*?(?:\.|$)',
                r'(?:Show|Provide|Give)\s+(?:me\s+)?(?:a|the)?\s*(?:code|implementation|solution)[\s\S]*?(?:\.|$)',
            ]
            for pattern in code_instruction_patterns:
                matches = re.findall(pattern, spoken_question, re.IGNORECASE)
                for match in matches:
                    if len(match) > 30:  # Only move substantial instructions
                        spoken_question = spoken_question.replace(match, "")
                        written_parts.append(match.strip())
        
        # Clean up spoken question
        spoken_question = re.sub(r'\n{3,}', '\n\n', spoken_question)
        spoken_question = re.sub(r'\s{2,}', ' ', spoken_question)
        spoken_question = spoken_question.strip()
        
        # If there's nothing left to speak, use a summary
        if not spoken_question or len(spoken_question) < 20:
            if category == "coding":
                spoken_question = "Please review the coding task in the editor and provide your solution."
            else:
                spoken_question = "Please review the problem details and share your approach."
        
        # Combine written parts
        written_context = None
        if written_parts:
            written_context = "\n\n".join(written_parts)
        
        return spoken_question, written_context
    
    async def _retrieve_similar_questions(
        self,
        client: str,
        role: str,
        focus_skill: str,
        skills: List[str],
        difficulty: str,
        category: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve similar questions from Qdrant Vector DB
        
        Returns list of similar questions with metadata
        """
        try:
            # Create query for embedding
            query_text = f"{role} {focus_skill} {category} interview question for {client}"
            
            # Get embedding for the query
            query_embedding = await self.embedding_service.get_embedding(query_text)
            
            # Search vector DB with filters
            similar_questions = await self.vector_service.search_similar_questions(
                query_embedding=query_embedding,
                client=client,
                role=role,
                skills=skills,
                difficulty=difficulty,
                category=category,
                limit=limit
            )
            
            return similar_questions
            
        except Exception as e:
            print(f"Error retrieving from vector DB: {e}")
            # Return empty list if retrieval fails
            return []
    
    async def _generate_question_with_rag(
        self,
        client: str,
        role: str,
        skills: List[str],
        focus_skill: str,
        difficulty: str,
        category: str,
        experience_level: str,
        retrieved_questions: List[Dict[str, Any]],
        previous_questions: List[str],
        question_index: int,
        total_questions: int
    ) -> Dict[str, Any]:
        """
        Generate new question using RAG approach:
        - Use retrieved questions as context
        - Generate new, tailored question with LLM
        """
        
        # Format retrieved questions for context
        context_questions = []
        if retrieved_questions:
            for i, q in enumerate(retrieved_questions[:3], 1):  # Use top 3
                context_questions.append(f"{i}. {q.get('question', q.get('text', ''))}")
        
        # Build RAG-enhanced prompt
        prompt = self._build_rag_question_prompt(
            client_name=client,
            role=role,
            skills=skills,
            focus_skill=focus_skill,
            difficulty=difficulty,
            category=category,
            experience_level=experience_level,
            retrieved_context="\n".join(context_questions) if context_questions else "No similar questions found",
            previous_questions=previous_questions,
            question_index=question_index,
            total_questions=total_questions
        )
        
        # Generate using LLM
        messages = [
            {"role": "system", "content": self._get_rag_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        response = await self.llm_service.generate_completion(
            messages=messages,
            temperature=0.7,
            max_tokens=400
        )
        
        # Parse response to extract question and concepts
        question_text = response.strip()
        expected_concepts = self._extract_concepts_from_skill(focus_skill)
        
        return {
            "text": question_text,
            "expected_concepts": expected_concepts
        }
    
    def _get_rag_system_prompt(self) -> str:
        """System prompt for RAG-based question generation - dynamic and conversational"""
        return """You are Sarah, a friendly and experienced technical interviewer having a real conversation.

YOUR PERSONALITY:
- Warm and encouraging, but professional
- Genuinely curious about the candidate's experience
- Ask questions like you're having a real discussion, not reading from a script
- Adapt your language based on the question type

YOU WILL RECEIVE:
1. Job role and required skills
2. Similar questions from our knowledge base as reference
3. Previous questions asked in this session
4. Question type: theoretical, practical, or coding

QUESTION TYPES - How to approach each:

THEORETICAL:
- Ask about concepts, definitions, how things work
- Keep it conversational: "Can you walk me through..." or "How would you explain..."
- Should be answerable verbally without needing to write code
- Examples: "What's your understanding of...", "How does X work under the hood?"

PRACTICAL:
- Present real scenarios they might face on the job
- Include relevant context like data examples or situations
- Ask how they would approach the problem
- Examples: "Imagine you're working with a dataset that...", "Your team needs to..."

CODING:
- Structure with TWO parts:
  1. [SPOKEN]: Brief intro explaining the concept being tested (1-2 sentences)
  2. [WRITTEN]: The actual coding task with specifications, sample data, expected behavior

For CODING questions, use this format:
[SPOKEN]: A brief verbal intro about what we're testing
[WRITTEN]: Detailed requirements including function signatures, example inputs/outputs, constraints

IMPORTANT:
- Generate ONLY the question - no meta-commentary
- Don't repeat previous questions or retrieved examples
- Match the difficulty to the experience level
- Be conversational, not robotic"""
    
    def _build_rag_question_prompt(
        self,
        client_name: str,
        role: str,
        skills: List[str],
        focus_skill: str,
        difficulty: str,
        category: str,
        experience_level: str,
        retrieved_context: str,
        previous_questions: List[str],
        question_index: int,
        total_questions: int
    ) -> str:
        """Build prompt for RAG-based question generation"""
        
        prev_q_text = ""
        if previous_questions:
            prev_q_text = "\n**Previous questions in this session:**\n" + "\n".join(f"- {q}" for q in previous_questions[-3:])
        
        # Category-specific instructions
        category_instructions = {
            "theoretical": """Ask a THEORETICAL question naturally:
- Test their understanding of {focus_skill} concepts
- Ask them to explain how something works or what something means
- Keep it conversational - "Can you walk me through..." or "How would you describe..."
- Should be answerable in 1-2 minutes of talking""".format(focus_skill=focus_skill),
            
            "practical": """Ask a PRACTICAL/SCENARIO question:
- Present a realistic work situation involving {focus_skill}
- Include any relevant context (data examples, team situation, constraints)
- Ask how they would approach or handle it
- Example: "Imagine you're working on a project where..."
- Feel free to include example data or scenarios in your question""".format(focus_skill=focus_skill),
            
            "coding": """Ask a CODING question with TWO parts:

[SPOKEN]: Give a brief, friendly intro like:
"Let's do a coding exercise. I'd like you to..."

[WRITTEN]: Provide the detailed coding task including:
- What function/query to write
- Example inputs and expected outputs
- Any sample data (tables, arrays, etc.)
- Constraints or edge cases to consider

The written part appears in a code editor for the candidate."""
        }
        
        instruction = category_instructions.get(category, category_instructions["theoretical"])
        
        return f"""Let's generate the next interview question.

**Interview Context:**
- Role: {role} at {client_name}
- Skills to assess: {', '.join(skills)}
- Focus this question on: {focus_skill}
- Question Type: {category.upper()}
- Difficulty: {difficulty}
- Candidate Experience: {experience_level}

**Reference questions from our knowledge base (for inspiration, don't copy):**
{retrieved_context}
{prev_q_text}

**Your Task:**
{instruction}

Remember: Be conversational and natural. Ask like you're genuinely interested in their experience."""
    
    def _extract_concepts_from_skill(self, skill: str) -> List[str]:
        """Extract expected concepts based on skill"""
        concept_map = {
            "Python": ["data structures", "OOP", "error handling", "decorators"],
            "Spark": ["RDD", "DataFrame", "transformations", "actions", "shuffle"],
            "SQL": ["joins", "aggregations", "window functions", "subqueries"],
            "AWS": ["EC2", "S3", "Lambda", "IAM"],
            "Data Engineering": ["ETL", "data pipelines", "data modeling"],
        }
        return concept_map.get(skill, ["problem-solving", "best practices"])
    
    def _determine_category(self, question_index: int, total_questions: int) -> str:
        """Determine question category based on position in interview"""
        # New flow: 5 theoretical (0-4), 4 practical (5-8), 2 coding (9-10)
        if question_index < 5:
            return "theoretical"
        elif question_index < 9:
            return "practical"
        else:
            return "coding"
    
    def _determine_difficulty(self, question_index: int, total_questions: int) -> str:
        """Determine difficulty based on question progress"""
        # Theoretical questions are easy-medium, practical medium, coding medium-hard
        if question_index < 3:
            return "easy"
        elif question_index < 7:
            return "medium"
        else:
            return "hard"
    
    def _select_focus_skill(self, skills: List[str], question_index: int) -> str:
        """Select which skill to focus on for this question"""
        if not skills:
            return "General"
        
        # Rotate through skills
        return skills[question_index % len(skills)]
    
    async def generate_followup(
        self,
        original_question: str,
        candidate_response: str,
        score: int,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a follow-up question based on candidate's response.
        """
        
        # Determine strategy based on score
        if score < 40:
            strategy = "The candidate seems uncertain. Ask a simpler clarifying question to help them demonstrate basic understanding."
        elif score < 70:
            strategy = "The candidate has partial understanding. Probe deeper on a specific aspect they mentioned to assess depth."
        else:
            strategy = "The candidate shows good understanding. Challenge them with an edge case or advanced scenario."
        
        try:
            prompt = render_template(
                "followup_generation",
                original_question=original_question,
                candidate_response=candidate_response,
                score=score,
                strategy_guidance=strategy
            )
        except ValueError:
            prompt = f"""Generate a follow-up question.

ORIGINAL QUESTION: {original_question}
CANDIDATE'S RESPONSE: {candidate_response}
SCORE: {score}/100

STRATEGY: {strategy}

Generate a natural follow-up question that probes deeper."""
        
        config = get_config("followup_generation")
        
        messages = [
            {"role": "system", "content": "You are a friendly technical interviewer generating follow-up questions."},
            {"role": "user", "content": prompt}
        ]
        
        response = await self.llm_service.generate_completion(
            messages=messages,
            temperature=config.get("temperature", 0.5),
            max_tokens=config.get("max_output_tokens", 300)
        )
        
        return {
            "followup_question": response.strip(),
            "strategy": strategy,
            "based_on_score": score
        }
    
    async def should_followup(
        self,
        question: str,
        response: str,
        score: int,
        experience_level: str,
        followup_count: int
    ) -> Dict[str, Any]:
        """
        Decide whether to ask a follow-up question.
        """
        
        # Hard rules first (no LLM needed)
        if followup_count >= 2:
            return {"should_followup": False, "reason": "max_followups_reached"}
        
        if score >= 85:
            return {"should_followup": False, "reason": "sufficient_skill"}
        
        if score < 20:
            return {"should_followup": False, "reason": "no_knowledge"}
        
        # For mid-range scores, might want to probe
        if 40 <= score < 80:
            return {"should_followup": True, "reason": "partial_understanding"}
        
        return {"should_followup": False, "reason": "sufficient_assessment"}
