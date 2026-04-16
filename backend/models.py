"""
Database models for Student Doubt Clarification System
SQLAlchemy ORM models for all entities
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import os

# Database setup
DATABASE_URL = "sqlite:///./doubt_system.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
Base = declarative_base()


class User(Base):
    """User model for Students and Teachers"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True)  # Custom user ID (like student/teacher ID)
    name = Column(String, index=True)
    role = Column(String)  # 'student' or 'teacher'
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    doubts = relationship("Doubt", back_populates="student", foreign_keys="Doubt.student_id")
    responses = relationship("Response", back_populates="teacher", foreign_keys="Response.teacher_id")
    notifications = relationship("Notification", back_populates="user")


class Doubt(Base):
    """Doubt/Question model"""
    __tablename__ = "doubts"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), index=True)
    question = Column(Text)
    subject = Column(String, index=True)  # e.g., "Physics", "Mathematics"
    topic = Column(String, index=True)    # e.g., "Newton's Laws", "Quadratic Equations"
    status = Column(String, default="pending")  # 'pending' or 'resolved'
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = relationship("User", back_populates="doubts", foreign_keys=[student_id])
    responses = relationship("Response", back_populates="doubt", cascade="all, delete-orphan")


class Response(Base):
    """Answer/Response to a doubt"""
    __tablename__ = "responses"

    id = Column(Integer, primary_key=True, index=True)
    doubt_id = Column(Integer, ForeignKey("doubts.id"), index=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), index=True)
    answer = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    doubt = relationship("Doubt", back_populates="responses")
    teacher = relationship("User", back_populates="responses", foreign_keys=[teacher_id])


class Notification(Base):
    """Notification model for real-time updates"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    message = Column(String)
    notification_type = Column(String)  # 'doubt_assigned', 'doubt_answered', etc.
    related_doubt_id = Column(Integer, ForeignKey("doubts.id"), nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="notifications")


# Create all tables
def init_db():
    """Initialize database - create all tables"""
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")
