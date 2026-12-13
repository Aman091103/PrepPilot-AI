"""
Database initialization script.
Creates all tables and optionally seeds with test data.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.database import Base
from app.config.database import engine
from sqlalchemy import inspect

def init_db():
    """Create all database tables."""
    print("Initializing database...")
    
    # Check existing tables
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    print(f"Existing tables: {existing_tables}")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Check tables after creation
    inspector = inspect(engine)
    tables_after = inspector.get_table_names()
    print(f"Tables after creation: {tables_after}")
    
    new_tables = set(tables_after) - set(existing_tables)
    if new_tables:
        print(f"Created new tables: {new_tables}")
    else:
        print("All tables already exist.")
    
    print("Database initialization complete!")

def seed_test_employee():
    """Seed a test employee for development."""
    from app.config.database import SessionLocal
    from app.models.database import Employee, EmployeeProject, ProjectStatus
    
    db = SessionLocal()
    try:
        # Check if test employee exists
        test_email = "test@example.com"
        existing = db.query(Employee).filter(Employee.email == test_email).first()
        
        if existing:
            print(f"Test employee already exists: {existing.name} ({existing.email})")
            return existing
        
        # Create test employee
        employee = Employee(
            email=test_email,
            name="Test User",
            firebase_uid="test_firebase_uid_123"
        )
        db.add(employee)
        db.commit()
        db.refresh(employee)
        print(f"Created test employee: {employee.name} ({employee.email})")
        
        # Create a test project
        project = EmployeeProject(
            employee_id=employee.id,
            status=ProjectStatus.PROPOSED,
            client_name="TechCorp",
            project_name="AI Interview Platform",
            role="Data Engineer",
            level="Senior",
            skills=["Python", "SQL", "Spark", "AWS"]
        )
        db.add(project)
        db.commit()
        print(f"Created test project: {project.project_name} for {project.client_name}")
        
        return employee
    finally:
        db.close()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Initialize database")
    parser.add_argument("--seed", action="store_true", help="Seed test data")
    args = parser.parse_args()
    
    init_db()
    
    if args.seed:
        seed_test_employee()
