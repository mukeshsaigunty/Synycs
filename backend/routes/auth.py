"""
Authentication routes
Handles user login (creates user if first time)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from models import User
from schemas import LoginRequest, LoginResponse, UserResponse
from database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Handle user login
    - If user exists, return user details
    - If user is new (first login), create user in database
    
    Args:
        request: LoginRequest with user_id, name, and role
        db: Database session
        
    Returns:
        LoginResponse with user details
    """
    
    # Check if user already exists
    user = db.query(User).filter(
        User.user_id == request.user_id,
        User.role == request.role
    ).first()
    
    if user:
        # User exists - return login successful
        return LoginResponse(
            id=user.id,
            user_id=user.user_id,
            name=user.name,
            role=user.role,
            message=f"Welcome back, {user.name}!"
        )
    
    else:
        # New user - create account
        if request.role not in ["student", "teacher"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role must be 'student' or 'teacher'"
            )
        
        new_user = User(
            user_id=request.user_id,
            name=request.name,
            role=request.role
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return LoginResponse(
            id=new_user.id,
            user_id=new_user.user_id,
            name=new_user.name,
            role=new_user.role,
            message=f"Welcome, {new_user.name}! Account created successfully."
        )


@router.get("/users", response_model=list[UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    """Get all users (for development/admin purposes)"""
    users = db.query(User).all()
    return users


@router.get("/users/{role}", response_model=list[UserResponse])
def get_users_by_role(role: str, db: Session = Depends(get_db)):
    """Get all users by role (students or teachers)"""
    if role not in ["student", "teacher"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be 'student' or 'teacher'"
        )
    
    users = db.query(User).filter(User.role == role).all()
    return users


@router.get("/user/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user
