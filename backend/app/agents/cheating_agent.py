"""
Cheating Detection Agent - AI-powered analysis of suspicious submissions

Detects:
1. Impossibly fast typing speeds (copy-paste detection)
2. Suspicious typing speeds for substantial content
3. Distinguishes legitimate short responses ("I don't know", "skip")
"""
from app.agents.base import BaseAgent
from typing import Dict, Any


class CheatingDetectionAgent(BaseAgent):
    """
    Intelligent agent to detect potential cheating during interviews.
    
    Uses typing speed analysis:
    - Average person: 40 WPM = 3.3 chars/sec
    - Fast typist: 60-80 WPM = 5-6.5 chars/sec
    - Professional: 80-100 WPM = 6.5-8 chars/sec
    - IMPOSSIBLE: > 10 chars/sec sustained (copy-paste)
    """
    
    def __init__(self, llm_service):
        super().__init__(llm_service)
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a submission for potential cheating based on typing speed.
        
        Args:
            context: {
                "question": str,
                "answer": str,
                "time_spent": int (seconds),
                "estimated_time": int (seconds),
                "question_type": str
            }
        
        Returns:
            {
                "is_cheating": bool,
                "confidence": float (0.0-1.0),
                "reason": str,
                "recommendation": "proceed" | "warn" | "reject_and_reask",
                "time_status": "normal" | "insufficient_answer" | "flagged_cheating"
            }
        """
        question = context.get("question", "")
        answer = context.get("answer", "")
        time_spent = context.get("time_spent", 0)
        estimated_time = context.get("estimated_time", 300)
        question_type = context.get("question_type", "theoretical")
        
        # Calculate typing metrics
        answer_length = len(answer.strip())
        word_count = len(answer.split())
        chars_per_second = answer_length / max(time_spent, 1)
        words_per_minute = (word_count / max(time_spent, 1)) * 60
        
        # Log for debugging
        print(f"\n[CheatingAgent] Analyzing submission:")
        print(f"  - Time spent: {time_spent}s")
        print(f"  - Answer: {word_count} words, {answer_length} chars")
        print(f"  - Typing speed: {chars_per_second:.1f} chars/sec, {words_per_minute:.0f} WPM")
        
        # Pre-check for obviously legitimate short responses
        answer_lower = answer.strip().lower()
        legitimate_short = [
            "i don't know", "i do not know", "skip", "no idea", "pass",
            "not sure", "idk", "can't answer", "cannot answer", "i'm not sure",
            "unsure", "no clue", "don't remember", "i don't remember",
            "no", "yes", "maybe", "i think so", "probably", "sorry"
        ]
        
        # If it's a very short answer OR matches legitimate phrases, it's likely not cheating
        if answer_length < 30 or any(phrase in answer_lower for phrase in legitimate_short):
            print(f"  - Result: LEGITIMATE (short/uncertain response)")
            return {
                "is_cheating": False,
                "confidence": 0.95,
                "reason": "Short or uncertain response - legitimate",
                "recommendation": "proceed",
                "time_status": "insufficient_answer" if answer_length < 50 else "normal"
            }
        
        # RULE 1: Impossible typing speed (> 10 chars/sec = 120+ WPM sustained)
        # This is physically impossible for typing original content
        if chars_per_second > 10:
            print(f"  - Result: CHEATING (impossible typing speed: {chars_per_second:.1f} chars/sec)")
            return {
                "is_cheating": True,
                "confidence": 0.98,
                "reason": f"Impossible typing speed: {words_per_minute:.0f} WPM ({chars_per_second:.1f} chars/sec). Normal is 40-60 WPM.",
                "recommendation": "reject_and_reask",
                "time_status": "flagged_cheating"
            }
        
        # RULE 2: Very suspicious speed (> 7 chars/sec = 85+ WPM) with substantial content
        if chars_per_second > 7 and word_count > 30:
            print(f"  - Result: CHEATING (very fast typing with substantial content)")
            return {
                "is_cheating": True,
                "confidence": 0.90,
                "reason": f"Suspiciously fast: {words_per_minute:.0f} WPM for {word_count} words. This exceeds professional typist speeds.",
                "recommendation": "reject_and_reask",
                "time_status": "flagged_cheating"
            }
        
        # RULE 3: Fast speed (> 5 chars/sec = 60+ WPM) with substantial content - warning
        if chars_per_second > 5 and word_count > 20:
            print(f"  - Result: WARNING (fast typing: {chars_per_second:.1f} chars/sec)")
            return {
                "is_cheating": False,
                "confidence": 0.7,
                "reason": f"Fast typing: {words_per_minute:.0f} WPM noted for review",
                "recommendation": "warn",
                "time_status": "normal"
            }
        
        # Normal typing speed - proceed
        print(f"  - Result: LEGITIMATE (normal typing speed)")
        return {
            "is_cheating": False,
            "confidence": 0.95,
            "reason": "Typing speed within normal range",
            "recommendation": "proceed",
            "time_status": "normal"
        }
