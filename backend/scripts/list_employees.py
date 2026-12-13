"""List all employees in database."""
import sys
sys.path.insert(0, '/home/ohanakhru/ai-interviewer/backend')

from app.config.database import SessionLocal
from app.models.database import Employee, EmployeeProject

db = SessionLocal()

print("=" * 70)
print("EMPLOYEES IN DATABASE")
print("=" * 70)

employees = db.query(Employee).all()
for emp in employees:
    print(f"\nID: {emp.id}")
    print(f"  Name: {emp.name}")
    print(f"  Email: {emp.email}")
    print(f"  Firebase UID: {emp.firebase_uid}")
    print(f"  Project Status: {emp.project_status}")
    
    # Get active project
    project = db.query(EmployeeProject).filter(
        EmployeeProject.employee_id == emp.id,
        EmployeeProject.is_active == True
    ).first()
    
    if project:
        print(f"  Active Project:")
        print(f"    - Client: {project.client_name}")
        print(f"    - Role: {project.role}")
        print(f"    - Skills: {project.skills}")
        print(f"    - Experience Level: {project.experience_level}")
        print(f"    - JD: {project.job_description[:100] if project.job_description else 'N/A'}...")
    else:
        print(f"  Active Project: None")

print("\n" + "=" * 70)
db.close()
