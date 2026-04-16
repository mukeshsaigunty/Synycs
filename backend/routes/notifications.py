"""
Notification routes
Handle fetching and managing notifications
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from models import Notification, User
from schemas import NotificationResponse, NotificationCreate, BulkNotificationRequest
from database import get_db

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/{user_id}", response_model=List[NotificationResponse])
def get_user_notifications(
    user_id: int,
    unread_only: bool = False,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get notifications for a user
    
    Args:
        user_id: ID of the user
        unread_only: If True, return only unread notifications
        limit: Maximum number of notifications to return
        db: Database session
        
    Returns:
        List of notifications
    """
    
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    query = db.query(Notification).filter(Notification.user_id == user_id)
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    notifications = query.order_by(
        Notification.created_at.desc()
    ).limit(limit).all()
    
    return notifications


@router.get("/{user_id}/unread", response_model=List[NotificationResponse])
def get_unread_notifications(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Get unread notifications for a user
    
    Args:
        user_id: ID of the user
        db: Database session
        
    Returns:
        List of unread notifications
    """
    
    return get_user_notifications(user_id, unread_only=True, db=db)


@router.post("/send", response_model=NotificationResponse)
def send_notification(
    notification: NotificationCreate,
    db: Session = Depends(get_db)
):
    """
    Send a notification to a user
    
    Args:
        notification: NotificationCreate with user_id, message, notification_type
        db: Database session
        
    Returns:
        Created notification
    """
    
    # Verify user exists
    user = db.query(User).filter(User.id == notification.user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    new_notification = Notification(
        user_id=notification.user_id,
        message=notification.message,
        notification_type=notification.notification_type,
        related_doubt_id=notification.related_doubt_id
    )
    
    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)
    
    return new_notification


@router.post("/send-bulk")
def send_bulk_notifications(
    request: BulkNotificationRequest,
    db: Session = Depends(get_db)
):
    """
    Send notifications to multiple users
    
    Args:
        request: BulkNotificationRequest with user_ids list
        db: Database session
        
    Returns:
        Count of notifications sent
    """
    
    count = 0
    
    for user_id in request.user_ids:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        
        if user:
            notification = Notification(
                user_id=user_id,
                message=request.message,
                notification_type=request.notification_type,
                related_doubt_id=request.related_doubt_id
            )
            db.add(notification)
            count += 1
    
    db.commit()
    
    return {
        "message": f"Sent {count} notifications",
        "count": count
    }


@router.put("/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """
    Mark a notification as read
    
    Args:
        notification_id: ID of the notification
        db: Database session
        
    Returns:
        Updated notification
    """
    
    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    notification.is_read = True
    db.commit()
    
    return {"message": "Notification marked as read"}


@router.put("/{user_id}/read-all")
def mark_all_as_read(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Mark all notifications as read for a user
    
    Args:
        user_id: ID of the user
        db: Database session
        
    Returns:
        Count of marked notifications
    """
    
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    notifications = db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False
    ).all()
    
    count = len(notifications)
    
    for notification in notifications:
        notification.is_read = True
    
    db.commit()
    
    return {
        "message": f"Marked {count} notifications as read",
        "count": count
    }


@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a notification
    
    Args:
        notification_id: ID of the notification to delete
        db: Database session
        
    Returns:
        Confirmation message
    """
    
    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()
    
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    db.delete(notification)
    db.commit()
    
    return {"message": "Notification deleted successfully"}


@router.get("/{user_id}/count")
def get_unread_count(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Get count of unread notifications for a user
    
    Args:
        user_id: ID of the user
        db: Database session
        
    Returns:
        Count of unread notifications
    """
    
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    count = db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False
    ).count()
    
    return {"unread_count": count}
