"""
Doubt routes
Handle submission, retrieval, and searching of doubts
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional

from models import Doubt, User, Response, Notification
from schemas import DoubtCreate, DoubtResponse, DoubtWithDetails, SimilarQuestionResponse, SearchResponse
from database import get_db
from services.similarity import SimilarityService
from services.tagging import TaggingService

router = APIRouter(prefix="/doubts", tags=["doubts"])


@router.post("/submit", response_model=DoubtResponse)
def submit_doubt(
    student_id: int,
    doubt: DoubtCreate,
    db: Session = Depends(get_db)
):
    """
    Submit a new doubt
    
    Args:
        student_id: ID of the student submitting doubt
        doubt: DoubtCreate with question, subject, topic
        db: Database session
        
    Returns:
        Created doubt details
    """
    
    # Verify student exists
    student = db.query(User).filter(
        User.id == student_id,
        User.role == "student"
    ).first()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    # Create new doubt
    new_doubt = Doubt(
        student_id=student_id,
        question=doubt.question,
        subject=doubt.subject,
        topic=doubt.topic,
        status="pending"
    )
    
    db.add(new_doubt)
    db.commit()
    db.refresh(new_doubt)
    
    # Create notifications for all teachers
    teachers = db.query(User).filter(User.role == "teacher").all()
    for teacher in teachers:
        notification = Notification(
            user_id=teacher.id,
            message=f"New doubt from {student.name}: {doubt.question[:50]}...",
            notification_type="doubt_assigned",
            related_doubt_id=new_doubt.id
        )
        db.add(notification)
    
    db.commit()
    
    return new_doubt


@router.get("/similar", response_model=List[SimilarQuestionResponse])
def get_similar_questions(
    question: str,
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Find similar resolved questions for a given question
    Uses semantic similarity via Sentence Transformers
    
    Args:
        question: The question to find similar matches for
        student_id: ID of the student (not used for filtering results)
        db: Database session
        
    Returns:
        List of similar resolved questions with answers
    """
    
    # Get all resolved doubts with responses
    resolved_doubts = db.query(Doubt).filter(
        Doubt.status == "resolved"
    ).all()
    
    if not resolved_doubts:
        return []
    
    # Prepare resolved doubts data
    doubts_data = []
    for doubt in resolved_doubts:
        # Get first response as answer
        response = db.query(Response).filter(
            Response.doubt_id == doubt.id
        ).first()
        
        doubts_data.append({
            'id': doubt.id,
            'question': doubt.question,
            'subject': doubt.subject,
            'topic': doubt.topic,
            'answer': response.answer if response else None
        })
    
    # Find similar questions
    similar = SimilarityService.find_similar_questions(
        new_question=question,
        resolved_doubts=doubts_data,
        top_k=3,
        threshold=0.3
    )
    
    return similar


@router.post("/", response_model=DoubtResponse)
def create_doubt(
    student_id: int,
    doubt: DoubtCreate,
    db: Session = Depends(get_db)
):
    """Create a new doubt (alternative endpoint)"""
    return submit_doubt(student_id, doubt, db)


@router.get("/", response_model=List[DoubtResponse])
def list_doubts(
    status_filter: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    List all doubts with optional filtering
    
    Args:
        status_filter: Filter by 'pending' or 'resolved'
        subject: Filter by subject
        db: Database session
        
    Returns:
        List of doubts
    """
    
    query = db.query(Doubt)
    
    if status_filter:
        query = query.filter(Doubt.status == status_filter)
    
    if subject:
        query = query.filter(Doubt.subject == subject)
    
    doubts = query.order_by(Doubt.created_at.desc()).all()
    return doubts


@router.get("/student/{student_id}", response_model=List[DoubtWithDetails])
def get_student_doubts(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all doubts submitted by a specific student
    
    Args:
        student_id: ID of the student
        db: Database session
        
    Returns:
        List of student's doubts with details
    """
    
    # Verify student exists
    student = db.query(User).filter(
        User.id == student_id,
        User.role == "student"
    ).first()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    doubts = db.query(Doubt).filter(
        Doubt.student_id == student_id
    ).order_by(Doubt.created_at.desc()).all()
    
    return doubts


@router.get("/{doubt_id}", response_model=DoubtWithDetails)
def get_doubt(doubt_id: int, db: Session = Depends(get_db)):
    """
    Get details of a specific doubt
    
    Args:
        doubt_id: ID of the doubt
        db: Database session
        
    Returns:
        Doubt details with student and responses
    """
    
    doubt = db.query(Doubt).filter(Doubt.id == doubt_id).first()
    
    if not doubt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doubt not found"
        )
    
    return doubt


@router.get("/pending/list/all", response_model=List[DoubtWithDetails])
def get_pending_doubts(db: Session = Depends(get_db)):
    """
    Get all pending doubts (for teachers)
    
    Args:
        db: Database session
        
    Returns:
        List of pending doubts with details
    """
    
    doubts = db.query(Doubt).filter(
        Doubt.status == "pending"
    ).order_by(Doubt.created_at.desc()).all()
    
    return doubts


@router.get("/resolved/list/all", response_model=List[DoubtWithDetails])
def get_resolved_doubts(db: Session = Depends(get_db)):
    """
    Get all resolved doubts
    
    Args:
        db: Database session
        
    Returns:
        List of resolved doubts with details
    """
    
    doubts = db.query(Doubt).filter(
        Doubt.status == "resolved"
    ).order_by(Doubt.updated_at.desc()).all()
    
    return doubts


@router.delete("/{doubt_id}")
def delete_doubt(doubt_id: int, db: Session = Depends(get_db)):
    """
    Delete a doubt (admin/teacher only)
    
    Args:
        doubt_id: ID of the doubt to delete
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
    
    db.delete(doubt)
    db.commit()
    
    return {"message": "Doubt deleted successfully"}
