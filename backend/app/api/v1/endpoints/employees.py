from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.models.schemas import (
    EmployeeCreate, 
    EmployeeResponse, 
    EmployeeWithProject,
    ProjectInfo, 
    ProjectResponse,
    ProjectSetup,
    ProjectStatus
)
from app.models.database import Employee, EmployeeProject, ProjectStatus as DBProjectStatus
from typing import List, Optional

router = APIRouter()


@router.post("/", response_model=EmployeeWithProject)
async def create_or_get_employee(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db)
):
    """Create new employee or return existing one with their active project"""
    
    # Check if employee already exists by firebase_uid or email
    existing_employee = db.query(Employee).filter(
        (Employee.firebase_uid == employee_data.firebase_uid) | 
        (Employee.email == employee_data.email)
    ).first()
    
    if existing_employee:
        # Update firebase_uid if it changed (user might have logged in with different auth)
        if existing_employee.firebase_uid != employee_data.firebase_uid:
            existing_employee.firebase_uid = employee_data.firebase_uid
            db.commit()
            db.refresh(existing_employee)
        
        # Get active project if any
        active_project = db.query(EmployeeProject).filter(
            EmployeeProject.employee_id == existing_employee.id,
            EmployeeProject.is_active == True
        ).first()
        
        return {
            **existing_employee.__dict__,
            "active_project": active_project
        }
    
    # Create new employee with default 'none' project status
    new_employee = Employee(
        firebase_uid=employee_data.firebase_uid,
        email=employee_data.email,
        name=employee_data.name,
        project_status=DBProjectStatus.NONE
    )
    
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    
    return {
        **new_employee.__dict__,
        "active_project": None
    }


@router.get("/{employee_id}", response_model=EmployeeWithProject)
async def get_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    """Get employee by ID with active project"""
    
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    active_project = db.query(EmployeeProject).filter(
        EmployeeProject.employee_id == employee_id,
        EmployeeProject.is_active == True
    ).first()
    
    return {
        **employee.__dict__,
        "active_project": active_project
    }


@router.get("/firebase/{firebase_uid}", response_model=EmployeeWithProject)
async def get_employee_by_firebase_uid(
    firebase_uid: str,
    db: Session = Depends(get_db)
):
    """Get employee by Firebase UID with active project"""
    
    employee = db.query(Employee).filter(Employee.firebase_uid == firebase_uid).first()
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    active_project = db.query(EmployeeProject).filter(
        EmployeeProject.employee_id == employee.id,
        EmployeeProject.is_active == True
    ).first()
    
    return {
        **employee.__dict__,
        "active_project": active_project
    }


@router.post("/{employee_id}/setup-project", response_model=ProjectResponse)
async def setup_manual_project(
    employee_id: int,
    project_data: ProjectSetup,
    db: Session = Depends(get_db)
):
    """
    Setup a project manually when employee has no assigned project.
    This is used when project_status is 'none' and user fills in details.
    """
    
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Deactivate any existing active projects
    db.query(EmployeeProject).filter(
        EmployeeProject.employee_id == employee_id,
        EmployeeProject.is_active == True
    ).update({"is_active": False})
    
    # Create new manual project
    new_project = EmployeeProject(
        employee_id=employee_id,
        status=DBProjectStatus.NONE,  # Manual setup
        client_name=project_data.client_name,
        project_name=project_data.project_name,
        role=project_data.role,
        experience_level=project_data.experience_level,
        skills=project_data.skills,
        job_description=project_data.job_description,
        is_active=True
    )
    
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    
    return new_project


@router.post("/{employee_id}/projects", response_model=ProjectResponse)
async def add_employee_project(
    employee_id: int,
    project_data: ProjectInfo,
    db: Session = Depends(get_db)
):
    """Add a project to an employee (for proposed/booked projects)"""
    
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Deactivate any existing active projects
    db.query(EmployeeProject).filter(
        EmployeeProject.employee_id == employee_id,
        EmployeeProject.is_active == True
    ).update({"is_active": False})
    
    # Update employee project status
    employee.project_status = project_data.status
    
    # Create new project
    new_project = EmployeeProject(
        employee_id=employee_id,
        status=project_data.status,
        client_name=project_data.client_name,
        project_name=project_data.project_name,
        role=project_data.role,
        experience_level=project_data.experience_level,
        skills=project_data.skills,
        job_description=project_data.job_description,
        is_active=True
    )
    
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    
    return new_project


@router.get("/{employee_id}/projects", response_model=List[ProjectResponse])
async def get_employee_projects(
    employee_id: int,
    db: Session = Depends(get_db)
):
    """Get all projects for an employee"""
    
    projects = db.query(EmployeeProject).filter(EmployeeProject.employee_id == employee_id).all()
    
    return projects


@router.get("/{employee_id}/assigned-project")
async def get_assigned_project(
    employee_id: int,
    db: Session = Depends(get_db)
):
    """
    Get the original BOOKED or PROPOSED project for an employee.
    This is the project assigned by admin, not any manually created practice projects.
    """
    
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Find the BOOKED or PROPOSED project
    assigned_project = db.query(EmployeeProject).filter(
        EmployeeProject.employee_id == employee_id,
        EmployeeProject.status.in_([DBProjectStatus.BOOKED, DBProjectStatus.PROPOSED])
    ).first()
    
    if not assigned_project:
        return {"assigned_project": None, "message": "No assigned project found"}
    
    return {
        "assigned_project": {
            "id": assigned_project.id,
            "client_name": assigned_project.client_name,
            "role": assigned_project.role,
            "skills": assigned_project.skills,
            "experience_level": assigned_project.experience_level.value if assigned_project.experience_level else "mid",
            "job_description": assigned_project.job_description,
            "status": assigned_project.status.value,
            "project_name": assigned_project.project_name
        }
    }
