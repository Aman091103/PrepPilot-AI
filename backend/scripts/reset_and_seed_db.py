"""
Reset and Seed Database Script
Clears all tables and adds test data for the AI Interviewer application
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add backend to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv
load_dotenv(backend_dir / ".env")

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config.settings import settings
from app.models.database import (
    Base,
    Employee,
    EmployeeProject,
    InterviewSession,
    ChatMessage,
    InterviewResponse,
    QuestionBank,
    ProjectStatus,
    ExperienceLevel,
    QuestionCategory,
    DifficultyLevel
)


def reset_database(engine):
    """Drop all tables and recreate them"""
    print("🗑️  Dropping all tables...")
    
    # Use raw SQL to drop all tables with CASCADE
    with engine.connect() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
        conn.execute(text("GRANT ALL ON SCHEMA public TO public"))
        conn.commit()
    
    print("✅ All tables dropped")
    
    print("🔨 Creating all tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ All tables created")


def seed_employees(session):
    """Add test employees"""
    print("\n👤 Adding employees...")
    
    # Employee 1: Rohan - Has a BOOKED project (TechCorp from Qdrant)
    rohan = Employee(
        email="rohan.bakhru21@gmail.com",
        name="Rohan Bakhru",
        firebase_uid="rohan_firebase_uid_placeholder",  # Will be updated on first login
        project_status=ProjectStatus.BOOKED
    )
    session.add(rohan)
    session.flush()  # Get ID
    
    # Rohan's booked project - matches Qdrant data
    rohan_project = EmployeeProject(
        employee_id=rohan.id,
        status=ProjectStatus.BOOKED,
        client_name="TechCorp",
        project_name="Data Platform Modernization",
        role="Senior Data Engineer",
        experience_level=ExperienceLevel.SENIOR,
        skills=["Apache Spark", "Python", "SQL", "AWS"],
        job_description="""
We are looking for a Senior Data Engineer to join our Data Platform team.

Responsibilities:
- Design and build scalable data pipelines using Apache Spark
- Optimize ETL processes for large-scale data processing
- Work with AWS services (S3, EMR, Glue, Redshift)
- Collaborate with data scientists and analysts

Requirements:
- 5+ years experience with data engineering
- Strong expertise in Apache Spark and Python
- Experience with SQL and data modeling
- AWS certification preferred
        """.strip(),
        is_active=True
    )
    session.add(rohan_project)
    print(f"  ✅ Added: {rohan.name} ({rohan.email}) - BOOKED project: TechCorp")
    
    # Employee 2: Yothere - No project (status=NONE)
    yothere = Employee(
        email="yothere58@gmail.com",
        name="Yothere User",
        firebase_uid="yothere_firebase_uid_placeholder",  # Will be updated on first login
        project_status=ProjectStatus.NONE
    )
    session.add(yothere)
    print(f"  ✅ Added: {yothere.name} ({yothere.email}) - NO project (needs setup)")
    
    # Employee 3: Demo user with PROPOSED project
    demo = Employee(
        email="demo@example.com",
        name="Demo Engineer",
        firebase_uid="demo_firebase_uid",
        project_status=ProjectStatus.PROPOSED
    )
    session.add(demo)
    session.flush()
    
    # Demo's proposed project - DataFlow Inc from Qdrant
    demo_project = EmployeeProject(
        employee_id=demo.id,
        status=ProjectStatus.PROPOSED,
        client_name="DataFlow Inc",
        project_name="Real-time Streaming Pipeline",
        role="Data Engineer",
        experience_level=ExperienceLevel.MID,
        skills=["Python", "SQL", "Kafka", "AWS"],
        job_description="Building real-time data pipelines using Kafka and Python.",
        is_active=True
    )
    session.add(demo_project)
    print(f"  ✅ Added: {demo.name} ({demo.email}) - PROPOSED project: DataFlow Inc")
    
    return rohan, yothere, demo


def seed_sample_session(session, employee, project):
    """Add a sample completed interview session with responses"""
    print(f"\n📝 Adding sample interview session for {employee.name}...")
    
    import uuid
    session_id = str(uuid.uuid4())
    
    # Create interview session
    interview = InterviewSession(
        id=session_id,
        employee_id=employee.id,
        project_id=project.id,
        session_type="chat",
        client_name=project.client_name,
        role=project.role,
        skills=project.skills,
        experience_level=project.experience_level,
        state={
            "state": "complete",
            "question_index": 3,
            "employee_name": employee.name
        },
        questions_asked=[
            "Explain the difference between Spark RDD and DataFrame.",
            "How do you optimize Spark jobs with shuffle problems?",
            "Write SQL to find top 3 products by revenue per category."
        ],
        overall_score=7.5,
        swot_analysis={
            "strengths": ["Strong Spark knowledge", "Good SQL skills", "Clear communication"],
            "weaknesses": ["Could improve on optimization details"],
            "opportunities": ["Learn more about Kafka integration"],
            "threats": ["Fast-paced project timeline"]
        },
        is_active=False,
        created_at=datetime.utcnow() - timedelta(days=2),
        completed_at=datetime.utcnow() - timedelta(days=2, hours=-1)
    )
    session.add(interview)
    
    # Add sample responses
    responses = [
        {
            "question_index": 0,
            "question_text": "Explain the difference between Spark RDD and DataFrame. When would you use each?",
            "question_type": QuestionCategory.THEORETICAL,
            "answer_text": "RDDs are the fundamental data structure in Spark, providing low-level control and type safety. DataFrames are built on top of RDDs and provide a higher-level abstraction with schema and optimization through Catalyst. I would use RDDs when I need fine-grained control or working with unstructured data, and DataFrames for structured data processing where I can benefit from SQL-like operations and automatic optimization.",
            "score": 8.0,
            "technical_accuracy": 8.5,
            "completeness": 7.5,
            "communication": 8.0,
            "strengths": ["Clear explanation of differences", "Good practical examples"],
            "improvements": ["Could mention Dataset API"],
            "feedback": "Great explanation of the core differences!"
        },
        {
            "question_index": 1,
            "question_text": "How do you optimize Spark jobs that are experiencing shuffle problems?",
            "question_type": QuestionCategory.PRACTICAL,
            "answer_text": "For shuffle optimization, I would: 1) Increase spark.sql.shuffle.partitions based on data size, 2) Use broadcast joins for small tables, 3) Consider salting for skewed keys, 4) Avoid unnecessary shuffles by using coalesce instead of repartition when reducing partitions, 5) Cache intermediate results if they're reused.",
            "score": 7.5,
            "technical_accuracy": 7.5,
            "completeness": 7.0,
            "communication": 8.0,
            "strengths": ["Good list of techniques", "Practical approach"],
            "improvements": ["Could elaborate on salting technique"],
            "feedback": "Solid answer with actionable techniques."
        },
        {
            "question_index": 2,
            "question_text": "Write SQL to find top 3 products by revenue per category.",
            "question_type": QuestionCategory.CODING,
            "answer_text": "I'll use a window function with ROW_NUMBER to rank products within each category.",
            "answer_code": """SELECT category, product_name, revenue
FROM (
    SELECT 
        category,
        product_name,
        revenue,
        ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) as rn
    FROM products
) ranked
WHERE rn <= 3
ORDER BY category, revenue DESC;""",
            "score": 7.0,
            "technical_accuracy": 7.5,
            "completeness": 6.5,
            "communication": 7.0,
            "strengths": ["Correct use of window function", "Clean SQL"],
            "improvements": ["Could handle ties with RANK instead of ROW_NUMBER"],
            "feedback": "Good solution! Consider using RANK() if you want to include ties."
        }
    ]
    
    for resp_data in responses:
        response = InterviewResponse(
            session_id=session_id,
            question_index=resp_data["question_index"],
            question_text=resp_data["question_text"],
            question_type=resp_data["question_type"],
            difficulty=DifficultyLevel.MEDIUM,
            focus_skill="Apache Spark" if resp_data["question_index"] < 2 else "SQL",
            answer_text=resp_data["answer_text"],
            answer_code=resp_data.get("answer_code"),
            answered_at=datetime.utcnow() - timedelta(days=2),
            score=resp_data["score"],
            technical_accuracy=resp_data["technical_accuracy"],
            completeness=resp_data["completeness"],
            communication=resp_data["communication"],
            strengths=resp_data["strengths"],
            improvements=resp_data["improvements"],
            feedback=resp_data["feedback"]
        )
        session.add(response)
    
    # Add chat messages
    messages = [
        ("assistant", "Hello Rohan! 👋 I'm Sarah, your AI Interview Assistant. I'll be conducting your interview today for the Senior Data Engineer position at TechCorp. Are you ready to begin?"),
        ("user", "Yes, I'm ready!"),
        ("assistant", "Great! Let's start. Can you explain the difference between Spark RDD and DataFrame? When would you use each?"),
        ("user", "RDDs are the fundamental data structure in Spark..."),
        ("assistant", "Great explanation! Next question: How do you optimize Spark jobs that are experiencing shuffle problems?"),
        ("user", "For shuffle optimization, I would: 1) Increase spark.sql.shuffle.partitions..."),
        ("assistant", "Solid answer! Now let's do a coding question. Write SQL to find top 3 products by revenue per category."),
        ("user", "SELECT category, product_name, revenue FROM (SELECT category, product_name, revenue, ROW_NUMBER() OVER..."),
        ("assistant", "Good solution! That concludes our interview. Your overall score is 7.5/10. Great job!")
    ]
    
    for role, content in messages:
        msg = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            timestamp=datetime.utcnow() - timedelta(days=2)
        )
        session.add(msg)
    
    print(f"  ✅ Added completed session with 3 questions and responses")


def main():
    """Main function to reset and seed the database"""
    print("=" * 60)
    print("🔄 AI Interviewer Database Reset & Seed Script")
    print("=" * 60)
    
    # Create engine
    database_url = settings.DATABASE_URL
    print(f"\n📦 Database: {database_url.split('@')[-1] if '@' in database_url else database_url}")
    
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(bind=engine)
    
    # Reset database
    reset_database(engine)
    
    # Seed data
    with SessionLocal() as session:
        try:
            # Add employees
            rohan, yothere, demo = seed_employees(session)
            
            # Add sample session for Rohan (who has the booked project)
            rohan_project = session.query(EmployeeProject).filter(
                EmployeeProject.employee_id == rohan.id
            ).first()
            seed_sample_session(session, rohan, rohan_project)
            
            # Commit all changes
            session.commit()
            print("\n" + "=" * 60)
            print("✅ Database seeded successfully!")
            print("=" * 60)
            
            # Summary
            print("\n📊 Summary:")
            print("-" * 40)
            print(f"  Employees: 3")
            print(f"    • rohan.bakhru21@gmail.com (BOOKED - TechCorp)")
            print(f"    • yothere58@gmail.com (NONE - needs setup)")
            print(f"    • demo@example.com (PROPOSED - DataFlow Inc)")
            print(f"  Projects: 2 (Rohan + Demo)")
            print(f"  Interview Sessions: 1 (completed)")
            print(f"  Interview Responses: 3")
            print(f"  Chat Messages: 9")
            print("-" * 40)
            
        except Exception as e:
            session.rollback()
            print(f"\n❌ Error: {e}")
            raise


if __name__ == "__main__":
    main()
