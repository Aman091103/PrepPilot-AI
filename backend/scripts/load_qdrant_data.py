"""
Qdrant Vector DB Setup Script
Loads interview knowledge base with embeddings for RAG-based question generation
"""

import asyncio
import os
import sys
from pathlib import Path

# Add backend to path and load .env
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv
load_dotenv(backend_dir / ".env")

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.services.embedding_service import embedding_service
from app.config.settings import settings
import uuid

# Interview Knowledge Base - Structured dummy data
INTERVIEW_KNOWLEDGE_BASE = [
    {
        "client": "TechCorp",
        "role": "Senior Data Engineer",
        "skills": ["Apache Spark", "Python", "SQL", "AWS"],
        "difficulty": "medium",
        "category": "technical",
        "questions": [
            "Explain the difference between Spark RDD and DataFrame. When would you use each?",
            "How do you optimize Spark jobs that are experiencing shuffle problems?",
            "What are the key considerations when designing partitioning strategies in Spark?",
        ]
    },
    {
        "client": "TechCorp",
        "role": "Senior Data Engineer",
        "skills": ["Apache Spark", "Python"],
        "difficulty": "hard",
        "category": "scenario",
        "questions": [
            "You have a Spark job processing 10TB data with severe data skew. Walk me through your optimization approach.",
            "Describe a time when you debugged a complex Spark performance issue. What tools and techniques did you use?",
            "How would you design a real-time data pipeline that processes streaming data with Spark?",
        ]
    },
    {
        "client": "TechCorp",
        "role": "Senior Data Engineer",
        "skills": ["SQL", "Python"],
        "difficulty": "medium",
        "category": "coding",
        "questions": [
            "Write a SQL query to find the top 3 products by revenue in each category using window functions.",
            "Given a table of user events, write SQL to calculate 7-day rolling average of active users.",
            "Implement a Python function to detect and handle duplicate records in a large dataset efficiently.",
        ]
    },
    {
        "client": "DataFlow Inc",
        "role": "Data Engineer",
        "skills": ["Python", "SQL", "Kafka"],
        "difficulty": "medium",
        "category": "technical",
        "questions": [
            "Explain how Kafka ensures message durability and exactly-once semantics.",
            "What are the differences between Kafka topics and partitions? How do you decide partition count?",
            "How do you handle late-arriving data in a streaming pipeline?",
        ]
    },
    {
        "client": "DataFlow Inc",
        "role": "Data Engineer",
        "skills": ["Kafka", "Python", "AWS"],
        "difficulty": "hard",
        "category": "deep_dive",
        "questions": [
            "Deep dive into Kafka's replication mechanism. How does it handle leader election?",
            "Explain consumer group rebalancing in Kafka. What happens during a rebalance?",
            "How would you design a fault-tolerant streaming architecture using Kafka and Spark?",
        ]
    },
    {
        "client": "AnalyticsPro",
        "role": "Senior Data Engineer",
        "skills": ["Apache Spark", "Scala", "AWS"],
        "difficulty": "hard",
        "category": "scenario",
        "questions": [
            "Your Spark job is running out of memory. Walk through your debugging and optimization process.",
            "Describe how you would migrate a batch ETL pipeline to streaming with minimal downtime.",
            "How do you ensure data quality in a large-scale data lake built on S3?",
        ]
    },
    {
        "client": "CloudData Systems",
        "role": "Data Engineer",
        "skills": ["Python", "SQL", "Airflow"],
        "difficulty": "easy",
        "category": "technical",
        "questions": [
            "What is Airflow and how does it help in orchestrating data pipelines?",
            "Explain DAGs in Airflow. How do you define task dependencies?",
            "How do you handle failure and retry logic in Airflow?",
        ]
    },
    {
        "client": "CloudData Systems",
        "role": "Data Engineer",
        "skills": ["SQL", "Python"],
        "difficulty": "medium",
        "category": "coding",
        "questions": [
            "Write a Python script to read a CSV, perform data validation, and load into PostgreSQL.",
            "Create a SQL query to identify duplicate records based on multiple columns.",
            "Implement error handling in Python for database connection failures and retries.",
        ]
    },
    {
        "client": "BigData Corp",
        "role": "Lead Data Engineer",
        "skills": ["Apache Spark", "Kafka", "Python", "AWS"],
        "difficulty": "hard",
        "category": "deep_dive",
        "questions": [
            "Design a complete real-time analytics platform using Spark Streaming, Kafka, and S3.",
            "How do you handle schema evolution in a data lake environment?",
            "Explain your approach to monitoring and alerting for production data pipelines.",
        ]
    },
    {
        "client": "BigData Corp",
        "role": "Lead Data Engineer",
        "skills": ["Python", "SQL", "AWS"],
        "difficulty": "hard",
        "category": "scenario",
        "questions": [
            "Your data pipeline suddenly has 10x normal volume. How do you handle this?",
            "A critical production job failed at 2 AM. Walk me through your incident response.",
            "How do you balance pipeline performance with cost optimization in AWS?",
        ]
    },
]

async def load_interview_knowledge():
    """
    Load interview knowledge base into Qdrant vector database
    """
    print("🚀 Starting Qdrant Vector DB setup...")
    
    # Initialize Qdrant client
    client = QdrantClient(
        host=settings.QDRANT_HOST,
        port=settings.QDRANT_PORT
    )
    
    collection_name = settings.QDRANT_COLLECTION
    
    # Check if collection exists, recreate it
    try:
        client.delete_collection(collection_name=collection_name)
        print(f"✅ Deleted existing collection: {collection_name}")
    except Exception:
        print(f"ℹ️  Collection {collection_name} does not exist, will create new one")
    
    # Create collection with sentence-transformers embedding dimensions (384 for all-MiniLM-L6-v2)
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(
            size=384,  # sentence-transformers all-MiniLM-L6-v2 dimension
            distance=Distance.COSINE
        )
    )
    print(f"✅ Created collection: {collection_name}")
    
    # Process each knowledge entry
    points = []
    total_questions = 0
    
    for entry in INTERVIEW_KNOWLEDGE_BASE:
        client_name = entry["client"]
        role = entry["role"]
        skills = entry["skills"]
        difficulty = entry["difficulty"]
        category = entry["category"]
        questions = entry["questions"]
        
        for question in questions:
            # Create embedding text with context
            embedding_text = f"""
            Role: {role}
            Skills: {', '.join(skills)}
            Category: {category}
            Question: {question}
            """
            
            # Generate embedding using OpenAI
            print(f"📝 Processing: {question[:60]}...")
            embedding = await embedding_service.get_embedding(embedding_text.strip())
            
            # Create point with metadata
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "question": question,
                    "text": question,  # Alias for compatibility
                    "client": client_name.lower(),
                    "role": role.lower(),
                    "skills": skills,
                    "primary_skill": skills[0] if skills else "general",
                    "difficulty": difficulty.lower(),
                    "category": category.lower(),
                    "context": {
                        "client": client_name,
                        "role": role,
                        "skills": skills
                    }
                }
            )
            
            points.append(point)
            total_questions += 1
    
    # Batch upsert to Qdrant
    client.upsert(
        collection_name=collection_name,
        points=points
    )
    
    print(f"\n✅ Successfully loaded {total_questions} questions into Qdrant!")
    print(f"📊 Collection: {collection_name}")
    print(f"🏢 Clients: {len(set(e['client'] for e in INTERVIEW_KNOWLEDGE_BASE))}")
    print(f"💼 Roles: {len(set(e['role'] for e in INTERVIEW_KNOWLEDGE_BASE))}")
    print(f"🎯 Categories: technical, scenario, coding, deep_dive")
    print(f"📈 Difficulty levels: easy, medium, hard")
    
    # Verify collection
    collection_info = client.get_collection(collection_name=collection_name)
    print(f"\n✅ Verification: {collection_info.points_count} points in collection")
    
    return {
        "status": "success",
        "questions_loaded": total_questions,
        "collection": collection_name
    }


async def test_rag_retrieval():
    """
    Test RAG retrieval with a sample query
    """
    print("\n\n🧪 Testing RAG Retrieval...")
    print("="*70)
    
    # Initialize client
    client = QdrantClient(
        host=settings.QDRANT_HOST,
        port=settings.QDRANT_PORT
    )
    
    # Test query
    test_query = "Senior Data Engineer Spark Python interview question"
    print(f"Query: {test_query}")
    
    # Get embedding
    query_embedding = await embedding_service.get_embedding(test_query)
    
    # Search
    results = client.search(
        collection_name=settings.QDRANT_COLLECTION,
        query_vector=query_embedding,
        limit=3,
        with_payload=True
    )
    
    print(f"\n✅ Found {len(results)} similar questions:\n")
    
    for i, result in enumerate(results, 1):
        print(f"{i}. Score: {result.score:.4f}")
        print(f"   Question: {result.payload['question']}")
        print(f"   Client: {result.payload['client']}")
        print(f"   Role: {result.payload['role']}")
        print(f"   Skills: {result.payload['skills']}")
        print(f"   Difficulty: {result.payload['difficulty']}")
        print(f"   Category: {result.payload['category']}")
        print()


async def main():
    """Main execution"""
    try:
        # Load knowledge base
        result = await load_interview_knowledge()
        
        # Test retrieval
        await test_rag_retrieval()
        
        print("\n" + "="*70)
        print("✅ Qdrant setup complete!")
        print("Your Question Agent can now retrieve from vector DB!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
