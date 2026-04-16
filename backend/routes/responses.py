"""
Response routes
Handle teacher responses/answers to student doubts
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from models import Response, Doubt, User, Notification
from schemas import ResponseCreate, ResponseResponse, ResponseWithTeacher
from database import get_db

router = APIRouter(prefix="/responses", tags=["responses"])


@router.post("/", response_model=ResponseResponse)
def create_response(
    teacher_id: int,
    response: ResponseCreate,
    db: Session = Depends(get_db)
):
    """
    Teacher answers a doubt
    
    Args:
        teacher_id: ID of the teacher answering
        response: ResponseCreate with doubt_id and answer
        db: Database session
        
    Returns:
        Created response details
    """
    
    # Verify teacher exists
    teacher = db.query(User).filter(
        User.id == teacher_id,
        User.role == "teacher"
    ).first()
    
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher not found"
        )
    
    # Verify doubt exists
    doubt = db.query(Doubt).filter(Doubt.id == response.doubt_id).first()
    
    if not doubt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doubt not found"
        )
    
    # Create response
    new_response = Response(
        doubt_id=response.doubt_id,
        teacher_id=teacher_id,
        answer=response.answer
    )
    
    db.add(new_response)
    
    # Mark doubt as resolved when answer is submitted
    doubt.status = "resolved"
    doubt.updated_at = datetime.utcnow()
    
    # Get student and create notification
    student = db.query(User).filter(User.id == doubt.student_id).first()
    
    if student:
        notification = Notification(
            user_id=student.id,
            message=f"Your doubt '{doubt.question[:50]}...' has been answered by {teacher.name}",
            notification_type="doubt_answered",
            related_doubt_id=doubt.id
        )
        db.add(notification)
    
    db.commit()
    db.refresh(new_response)
    
    return new_response


@router.post("/resolve/{doubt_id}")
def resolve_doubt(
    doubt_id: int,
    db: Session = Depends(get_db)
):
    """
    Mark a doubt as resolved
    
    Args:
        doubt_id: ID of the doubt to resolve
        db: Database session
        
    Returns:
        Confirmation message
    """
    
    doubt = db.query(Doubt).filter(Doubt.id == doubt_id).first()
    
    if not doubt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doubt not found"
        )
    
    doubt.status = "resolved"
    doubt.updated_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": f"Doubt {doubt_id} marked as resolved"}


@router.put("/resolve/{doubt_id}")
def resolve_doubt_put(doubt_id: int, db: Session = Depends(get_db)):
    """Alternative endpoint to resolve doubt (PUT method)"""
    return resolve_doubt(doubt_id, db)


@router.get("/{doubt_id}", response_model=List[ResponseWithTeacher])
def get_doubt_responses(
    doubt_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all responses/answers for a specific doubt
    
    Args:
        doubt_id: ID of the doubt
        db: Database session
        
    Returns:
        List of responses with teacher details
    """
    
    # Verify doubt exists
    doubt = db.query(Doubt).filter(Doubt.id == doubt_id).first()
    
    if not doubt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doubt not found"
        )
    
    responses = db.query(Response).filter(
        Response.doubt_id == doubt_id
    ).order_by(Response.created_at.asc()).all()
    
    return responses


@router.get("/teacher/{teacher_id}", response_model=List[ResponseWithTeacher])
def get_teacher_responses(
    teacher_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all responses given by a teacher
    
    Args:
        teacher_id: ID of the teacher
        db: Database session
        
    Returns:
        List of responses given by teacher
    """
    
    # Verify teacher exists
    teacher = db.query(User).filter(
        User.id == teacher_id,
        User.role == "teacher"
    ).first()
    
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher not found"
        )
    
    responses = db.query(Response).filter(
        Response.teacher_id == teacher_id
    ).order_by(Response.created_at.desc()).all()
    
    return responses


@router.delete("/{response_id}")
def delete_response(
    response_id: int,
    teacher_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a response (only by the teacher who created it)
    
    Args:
        response_id: ID of the response to delete
        teacher_id: ID of the teacher deleting
        db: Database session
        
    Returns:
        Confirmation message
    """
    
    response = db.query(Response).filter(Response.id == response_id).first()
    
    if not response:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Response not found"
        )
    
    if response.teacher_id != teacher_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own responses"
        )
    
    db.delete(response)
    db.commit()
    
    return {"message": "Response deleted successfully"}
