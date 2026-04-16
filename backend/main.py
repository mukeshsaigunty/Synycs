"""
Main FastAPI application
Entry point for the Student Doubt Clarification & Knowledge Management System
"""

from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from contextlib import asynccontextmanager

# Import database and models
from database import init_database, get_db
from models import User, Doubt, Response, Notification

# Import routes
from routes import auth, doubts, responses, notifications

# Import services
from services.similarity import SimilarityService
from services.tagging import TaggingService

# ==================== Lifespan ====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown"""
    # Startup
    print("📊 Initializing database...")
    init_database()
    print("✅ Database initialized!")
    yield
    # Shutdown (if needed)
    pass


# Initialize FastAPI app
app = FastAPI(
    title="Student Doubt Clarification System",
    description="A production-ready system for managing student doubts with AI similarity matching",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware to allow Streamlit frontend to call API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Health Check ====================
@app.get("/health", tags=["health"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Student Doubt Clarification System",
        "timestamp": datetime.utcnow()
    }


# ==================== Include Routers ====================
app.include_router(auth.router)
app.include_router(doubts.router)
app.include_router(responses.router)
app.include_router(notifications.router)


# ==================== Search Endpoint ====================
@app.get("/search", tags=["search"])
def search_doubts(
    q: str,
    db: Session = Depends(get_db)
):
    """
    Search doubts by keyword
    
    Args:
        q: Search query
        db: Database session
        
    Returns:
        List of matching doubts
    """
    
    # Search in question, subject, and topic
    query = db.query(Doubt).filter(
        (Doubt.question.ilike(f"%{q}%")) |
        (Doubt.subject.ilike(f"%{q}%")) |
        (Doubt.topic.ilike(f"%{q}%"))
    ).all()
    
    return {
        "query": q,
        "total_results": len(query),
        "results": query
    }


# ==================== Analytics Endpoints ====================
@app.get("/analytics", tags=["analytics"])
def get_analytics(db: Session = Depends(get_db)):
    """
    Get system analytics and statistics
    
    Args:
        db: Database session
        
    Returns:
        Analytics data
    """
    
    try:
        # Count queries
        total_doubts = db.query(func.count(Doubt.id)).scalar() or 0
        pending_doubts = db.query(func.count(Doubt.id)).filter(
            Doubt.status == "pending"
        ).scalar() or 0
        resolved_doubts = db.query(func.count(Doubt.id)).filter(
            Doubt.status == "resolved"
        ).scalar() or 0
        total_teachers = db.query(func.count(User.id)).filter(
            User.role == "teacher"
        ).scalar() or 0
        total_students = db.query(func.count(User.id)).filter(
            User.role == "student"
        ).scalar() or 0
        total_responses = db.query(func.count(Response.id)).scalar() or 0
        
        # Find most common subject and topic
        most_common_subject_result = db.query(
            Doubt.subject,
            func.count(Doubt.id).label('count')
        ).group_by(Doubt.subject).order_by(
            func.count(Doubt.id).desc()
        ).first()
        
        most_common_subject = most_common_subject_result[0] if most_common_subject_result else None
        
        most_common_topic_result = db.query(
            Doubt.topic,
            func.count(Doubt.id).label('count')
        ).group_by(Doubt.topic).order_by(
            func.count(Doubt.id).desc()
        ).first()
        
        most_common_topic = most_common_topic_result[0] if most_common_topic_result else None
        
        # Average response time (in hours)
        avg_response_hours = None
        try:
            response_times = db.query(
                (Response.created_at - Doubt.created_at).label('response_time')
            ).join(
                Doubt, Response.doubt_id == Doubt.id
            ).all()
            
            if response_times:
                valid_times = [rt[0].total_seconds() for rt in response_times if rt[0]]
                if valid_times:
                    avg_seconds = sum(valid_times) / len(valid_times)
                    avg_response_hours = round(avg_seconds / 3600, 2)
        except Exception as e:
            print(f"Error calculating response time: {str(e)}")
            avg_response_hours = None
        
        # Calculate resolution rate
        resolution_rate = "0%"
        if total_doubts > 0:
            resolution_rate = f"{(resolved_doubts / total_doubts * 100):.1f}%"
        
        return {
            "total_doubts": total_doubts,
            "pending_doubts": pending_doubts,
            "resolved_doubts": resolved_doubts,
            "total_teachers": total_teachers,
            "total_students": total_students,
            "total_responses": total_responses,
            "most_common_subject": most_common_subject,
            "most_common_topic": most_common_topic,
            "avg_response_time_hours": avg_response_hours,
            "resolution_rate": resolution_rate
        }
    except Exception as e:
        print(f"Error in get_analytics: {str(e)}")
        # Return default empty analytics
        return {
            "total_doubts": 0,
            "pending_doubts": 0,
            "resolved_doubts": 0,
            "total_teachers": 0,
            "total_students": 0,
            "total_responses": 0,
            "most_common_subject": None,
            "most_common_topic": None,
            "avg_response_time_hours": None,
            "resolution_rate": "0%"
        }


@app.get("/analytics/dashboard", tags=["analytics"])
def get_dashboard_analytics(db: Session = Depends(get_db)):
    """
    Get dashboard-friendly analytics
    
    Args:
        db: Database session
        
    Returns:
        Dashboard analytics
    """
    
    try:
        analytics = get_analytics(db)
        
        return {
            "cards": [
                {
                    "title": "Total Doubts",
                    "value": analytics.get("total_doubts", 0),
                    "color": "blue"
                },
                {
                    "title": "Pending",
                    "value": analytics.get("pending_doubts", 0),
                    "color": "orange"
                },
                {
                    "title": "Resolved",
                    "value": analytics.get("resolved_doubts", 0),
                    "color": "green"
                },
                {
                    "title": "Teachers",
                    "value": analytics.get("total_teachers", 0),
                    "color": "purple"
                },
                {
                    "title": "Students",
                    "value": analytics.get("total_students", 0),
                    "color": "blue"
                },
            ],
            "meta": {
                "most_common_subject": analytics.get("most_common_subject", "N/A"),
                "most_common_topic": analytics.get("most_common_topic", "N/A"),
                "avg_response_time": analytics.get("avg_response_time_hours", "N/A"),
                "resolution_rate": analytics.get("resolution_rate", "0%")
            }
        }
    except Exception as e:
        print(f"Error in dashboard analytics: {str(e)}")
        # Return default dashboard structure
        return {
            "cards": [
                {"title": "Total Doubts", "value": 0, "color": "blue"},
                {"title": "Pending", "value": 0, "color": "orange"},
                {"title": "Resolved", "value": 0, "color": "green"},
                {"title": "Teachers", "value": 0, "color": "purple"},
                {"title": "Students", "value": 0, "color": "blue"},
            ],
            "meta": {
                "most_common_subject": "N/A",
                "most_common_topic": "N/A",
                "avg_response_time": "N/A",
                "resolution_rate": "0%"
            }
        }


# ==================== Root Endpoint ====================
@app.get("/", tags=["root"])
def root():
    """Root endpoint with API documentation"""
    return {
        "message": "Welcome to Student Doubt Clarification System",
        "documentation": "/docs",
        "openapi_schema": "/openapi.json",
        "health_check": "/health",
        "api_version": "1.0.0"
    }


# ==================== Main ====================
if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Student Doubt Clarification System Backend...")
    print("📚 FastAPI documentation will be available at: http://localhost:8000/docs")
    print("🔗 Backend running on: http://localhost:8000")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False,  # Set to True for development
        log_level="info"
    )
