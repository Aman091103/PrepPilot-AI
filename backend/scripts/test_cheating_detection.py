"""
Test script to verify cheating detection is working correctly.

This simulates different scenarios:
1. Normal typing speed (should pass)
2. Fast but acceptable typing (should warn)
3. Impossibly fast typing (should flag as cheating)
4. Short legitimate answers like "I don't know" (should pass)
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv
load_dotenv(backend_dir / ".env")

from app.agents.cheating_agent import CheatingDetectionAgent
from app.services.llm_service import LLMService


async def test_cheating_scenarios():
    """Test various cheating detection scenarios."""
    
    # Initialize services
    llm_service = LLMService()
    cheating_agent = CheatingDetectionAgent(llm_service)
    
    # Test scenarios
    scenarios = [
        {
            "name": "Normal typing - Short answer in 30 seconds",
            "answer": "Python is a high-level programming language known for its simplicity and readability.",
            "time_spent": 30,
            "expected": "PASS (normal speed)"
        },
        {
            "name": "Legitimate short answer - 'I don't know' in 3 seconds",
            "answer": "I don't know",
            "time_spent": 3,
            "expected": "PASS (legitimate short answer)"
        },
        {
            "name": "Fast typing - 100 chars in 10 seconds (10 chars/sec)",
            "answer": "Python uses dynamic typing and garbage collection. It supports multiple programming paradigms including procedural and OOP.",
            "time_spent": 10,
            "expected": "FLAG (>10 chars/sec)"
        },
        {
            "name": "Copy-paste detected - Long answer in 5 seconds",
            "answer": """Python is a versatile programming language that supports multiple paradigms including 
            object-oriented, functional, and procedural programming. It has a large standard library and 
            is widely used in web development, data science, machine learning, and automation. Python's 
            syntax emphasizes readability and simplicity, making it an excellent choice for beginners.""",
            "time_spent": 5,
            "expected": "FLAG (impossible speed)"
        },
        {
            "name": "Borderline fast - 200 chars in 30 seconds (6.7 chars/sec)",
            "answer": "SQL stands for Structured Query Language. It's used to communicate with databases. You can use SELECT to retrieve data, INSERT to add data, UPDATE to modify data, and DELETE to remove data from tables.",
            "time_spent": 30,
            "expected": "WARN (fast but possible)"
        },
        {
            "name": "Very fast substantial content - 50 words in 5 seconds",
            "answer": "Apache Spark is a distributed computing framework designed for big data processing. It provides APIs in Java, Scala, Python, and R. Spark uses in-memory computing which makes it much faster than traditional MapReduce. It supports batch processing, streaming, machine learning, and graph processing through its unified engine.",
            "time_spent": 5,
            "expected": "FLAG (too fast for 50+ words)"
        },
        {
            "name": "Normal answer - 150 chars in 60 seconds",
            "answer": "I would approach this by first understanding the requirements, then designing a solution, implementing it step by step, and finally testing thoroughly.",
            "time_spent": 60,
            "expected": "PASS (2.5 chars/sec is normal)"
        }
    ]
    
    print("=" * 80)
    print("CHEATING DETECTION TEST SCENARIOS")
    print("=" * 80)
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{'='*80}")
        print(f"SCENARIO {i}: {scenario['name']}")
        print(f"Expected: {scenario['expected']}")
        print("-" * 40)
        
        answer = scenario["answer"]
        time_spent = scenario["time_spent"]
        
        # Calculate metrics
        answer_length = len(answer.strip())
        word_count = len(answer.split())
        chars_per_second = answer_length / max(time_spent, 1)
        
        print(f"Answer length: {answer_length} chars, {word_count} words")
        print(f"Time spent: {time_spent} seconds")
        print(f"Typing speed: {chars_per_second:.1f} chars/sec")
        print("-" * 40)
        
        # Run cheating detection
        result = await cheating_agent.execute({
            "question": "What is Python?",
            "answer": answer,
            "time_spent": time_spent,
            "estimated_time": 180,
            "question_type": "theoretical"
        })
        
        print(f"\nRESULT:")
        print(f"  Is Cheating: {result['is_cheating']}")
        print(f"  Confidence: {result['confidence']}")
        print(f"  Recommendation: {result['recommendation']}")
        print(f"  Reason: {result['reason']}")
        print(f"  Time Status: {result['time_status']}")
        
        # Verify against expected
        if result['recommendation'] == 'reject_and_reask':
            status = "🚨 FLAGGED"
        elif result['recommendation'] == 'warn':
            status = "⚠️ WARNING"
        else:
            status = "✅ PASSED"
        
        print(f"\n  Status: {status}")

    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_cheating_scenarios())
