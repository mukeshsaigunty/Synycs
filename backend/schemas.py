"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ==================== User Schemas ====================
class UserBase(BaseModel):
    user_id: str
    name: str
    role: str  # 'student' or 'teacher'


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Doubt Schemas ====================
class DoubtBase(BaseModel):
    question: str
    subject: str
    topic: str


class DoubtCreate(DoubtBase):
    pass


class DoubtResponse(DoubtBase):
    id: int
    student_id: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DoubtWithDetails(DoubtResponse):
    """Doubt with student and response details"""
    student: UserResponse
    responses: List['ResponseResponse'] = []

    class Config:
        from_attributes = True


# ==================== Response Schemas ====================
class ResponseBase(BaseModel):
    answer: str


class ResponseCreate(ResponseBase):
    doubt_id: int


class ResponseResponse(ResponseBase):
    id: int
    doubt_id: int
    teacher_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ResponseWithTeacher(ResponseResponse):
    """Response with teacher details"""
    teacher: UserResponse

    class Config:
        from_attributes = True


# ==================== Notification Schemas ====================
class NotificationBase(BaseModel):
    message: str
    notification_type: str
    related_doubt_id: Optional[int] = None


class NotificationCreate(NotificationBase):
    user_id: int


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    message: str
    notification_type: str
    related_doubt_id: Optional[int]
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class BulkNotificationRequest(BaseModel):
    """Request to send bulk notifications"""
    user_ids: List[int]
    message: str
    notification_type: str
    related_doubt_id: Optional[int] = None


# ==================== Search/Similarity Schemas ====================
class SimilarQuestionResponse(BaseModel):
    """Similar question with answer"""
    doubt_id: int
    question: str
    subject: str
    topic: str
    answer: Optional[str] = None
    similarity_score: float


class SearchResponse(BaseModel):
    """Search results"""
    total_results: int
    results: List[DoubtWithDetails]


# ==================== Login Schema ====================
class LoginRequest(BaseModel):
    user_id: str
    name: str
    role: str  # 'student' or 'teacher'


class LoginResponse(BaseModel):
    id: int
    user_id: str
    name: str
    role: str
    message: str


# ==================== Analytics Schema ====================
class AnalyticsResponse(BaseModel):
    total_doubts: int
    pending_doubts: int
    resolved_doubts: int
    total_teachers: int
    total_students: int
    most_common_subject: Optional[str] = None
    most_common_topic: Optional[str] = None
