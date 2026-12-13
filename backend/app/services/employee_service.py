from sqlalchemy.orm import Session
from app.models.database import Employee, EmployeeProject, ProjectStatus
from typing import Optional, List

class EmployeeService:
    
    @staticmethod
    def get_employee_by_id(db: Session, employee_id: int) -> Optional[Employee]:
        return db.query(Employee).filter(Employee.id == employee_id).first()
    
    @staticmethod
    def get_employee_by_email(db: Session, email: str) -> Optional[Employee]:
        return db.query(Employee).filter(Employee.email == email).first()
    
    @staticmethod
    def get_active_project(db: Session, employee_id: int) -> Optional[EmployeeProject]:
        """Get proposed or booked project for employee"""
        return db.query(EmployeeProject).filter(
            EmployeeProject.employee_id == employee_id,
            EmployeeProject.status.in_([ProjectStatus.PROPOSED, ProjectStatus.BOOKED])
        ).first()
    
    @staticmethod
    def create_employee(db: Session, email: str, name: str, firebase_uid: str) -> Employee:
        employee = Employee(email=email, name=name, firebase_uid=firebase_uid)
        db.add(employee)
        db.commit()
        db.refresh(employee)
        return employee

employee_service = EmployeeService()