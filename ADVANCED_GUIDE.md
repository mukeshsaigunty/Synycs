# 🔧 Advanced Guide - Student Doubt Clarification System

Comprehensive guide for advanced usage, customization, and extending the system.

---

## 📚 Table of Contents

1. [Customization Guide](#customization-guide)
2. [Database Management](#database-management)
3. [Performance Optimization](#performance-optimization)
4. [Security Hardening](#security-hardening)
5. [Monitoring & Logging](#monitoring--logging)
6. [Extension Ideas](#extension-ideas)
7. [Troubleshooting Deep Dive](#troubleshooting-deep-dive)

---

## Customization Guide

### Change System Name/Branding

In `app.py`:
```python
st.set_page_config(
    page_title="Your System Name",  # Change this
    page_icon="📚",                  # Change this emoji
    layout="wide",
    initial_sidebar_state="expanded"
)
```

In `backend/main.py`:
```python
app = FastAPI(
    title="Your Custom Title",  # Change this
    description="Your description",
    version="1.0.0"
)
```

### Customize Subjects/Topics

Edit `backend/services/tagging.py`:

```python
SUBJECT_KEYWORDS = {
    "Your Subject": [
        "keyword1", "keyword2", "keyword3",
        # Add more keywords related to your subject
    ],
    # Add more subjects
}

TOPIC_KEYWORDS_YOUR_SUBJECT = {
    "Your Topic 1": ["keyword1", "keyword2"],
    "Your Topic 2": ["keyword3", "keyword4"],
}
```

### Customize Color Scheme

In `app.py`, modify the CSS:

```python
st.markdown("""
<style>
    .notification-new {
        background-color: #d4edff;    /* Change color */
        border-color: #0066cc;         /* Change color */
    }
    .doubt-card {
        background-color: #f9f9f9;     /* Change color */
    }
</style>
""", unsafe_allow_html=True)
```

### Customize Notification Message Template

In `backend/routes/doubts.py`:
```python
notification = Notification(
    user_id=teacher.id,
    message=f"🆕 New Doubt: {doubt.question[:50]}...",  # Customize
    notification_type="doubt_assigned",
    related_doubt_id=new_doubt.id
)
```

### Add New Roles (Beyond Student/Teacher)

Example: Add "Admin" role

1. Update schemas in `backend/schemas.py`
2. Add role check in routes
3. Update frontend in `app.py` to handle new role

```python
role = st.selectbox(
    "Select Role",
    ["student", "teacher", "admin"],  # Add admin
)
```

---

## Database Management

### Backup Database

```bash
# Windows
copy backend\doubt_system.db backup_doubt_system.db

# macOS/Linux
cp backend/doubt_system.db backup_doubt_system.db
```

### Restore Database

```bash
# Before restoring, stop the app
# Then restore the file
copy backup_doubt_system.db backend\doubt_system.db  # Windows
cp backup_doubt_system.db backend/doubt_system.db    # macOS/Linux

# Restart backend
cd backend
python main.py
```

### Export Data to CSV

Create `export_data.py`:

```python
import sqlite3
import pandas as pd

conn = sqlite3.connect('backend/doubt_system.db')

# Export users
users = pd.read_sql_query("SELECT * FROM users", conn)
users.to_csv('users.csv', index=False)

# Export doubts
doubts = pd.read_sql_query("SELECT * FROM doubts", conn)
doubts.to_csv('doubts.csv', index=False)

# Export responses
responses = pd.read_sql_query("SELECT * FROM responses", conn)
responses.to_csv('responses.csv', index=False)

# Export notifications
notifications = pd.read_sql_query("SELECT * FROM notifications", conn)
notifications.to_csv('notifications.csv', index=False)

conn.close()
print("Data exported successfully!")
```

Run with:
```bash
python export_data.py
```

### Migrate to PostgreSQL

1. Install PostgreSQL and create database
2. Install psycopg2: `pip install psycopg2-binary`
3. Update `backend/database.py`:

```python
DATABASE_URL = "postgresql://user:password@localhost:5432/doubt_db"
```

4. Run migration script (can use Alembic for schema migration)

---

## Performance Optimization

### Increase AI Similarity Batch Size

In `backend/services/similarity.py`:

```python
def find_similar_questions(
    new_question: str,
    resolved_doubts: List[dict],
    top_k: int = 5,           # Change from 3 to more
    threshold: float = 0.25   # Lower threshold = more results
):
    ...
```

### Add Caching for Embeddings

Create `backend/services/cache.py`:

```python
from functools import lru_cache
from services.similarity import SimilarityService

@lru_cache(maxsize=1000)
def get_cached_embedding(text: str):
    return SimilarityService.get_question_embedding(text)
```

### Add Database Indexing

In `backend/models.py`, add indexes:

```python
class Doubt(Base):
    __tablename__ = "doubts"
    # ... other fields ...
    
    __table_args__ = (
        Index('idx_status', 'status'),
        Index('idx_student_id', 'student_id'),
        Index('idx_subject', 'subject'),
        Index('idx_created_at', 'created_at'),
    )
```

### Connection Pooling for Database

In `backend/database.py`:

```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40,
)
```

---

## Security Hardening

### Add Authentication Tokens (JWT)

Install: `pip install python-jose cryptography`

Create `backend/auth.py`:

```python
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional

SECRET_KEY = "your-secret-key-here-change-this"
ALGORITHM = "HS256"

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=24)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

### Enable HTTPS

For production, use HTTPS. Update frontend in `app.py`:

```python
API_BASE_URL = "https://api.yourdomain.com"  # Change to HTTPS
```

### Input Sanitization

All endpoints already use Pydantic validation. Add more strictness:

```python
from pydantic import Field

class DoubtCreate(BaseModel):
    question: str = Field(..., min_length=10, max_length=5000)
    subject: str = Field(..., max_length=50)
    topic: str = Field(..., max_length=100)
```

### Rate Limiting

Install: `pip install slowapi`

Create `backend/middleware.py`:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# In main.py
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Use in routes
@app.get("/doubts")
@limiter.limit("100/minute")
def list_doubts(request: Request, ...):
    ...
```

---

## Monitoring & Logging

### Enable Detailed Logging

In `backend/main.py`:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# In routes
@app.post("/doubts/submit")
def submit_doubt(...):
    logger.info(f"Student {student_id} submitted new doubt")
    ...
    logger.error(f"Error submitting doubt: {str(e)}")
```

### Add Monitoring Endpoints

In `backend/main.py`:

```python
@app.get("/metrics")
def get_metrics():
    """System metrics for monitoring"""
    uptime = datetime.utcnow() - app.start_time
    
    return {
        "uptime_seconds": uptime.total_seconds(),
        "total_requests": request_count,
        "db_status": "healthy" if db_connected else "error",
    }

@app.get("/stats")
def get_stats():
    """Live statistics"""
    return {
        "users": db.query(User).count(),
        "doubts": db.query(Doubt).count(),
        "responses": db.query(Response).count(),
        "models_loaded": True,
    }
```

---

## Extension Ideas

### 1. File Upload Support

Add to `backend/routes/doubts.py`:

```python
from fastapi import File, UploadFile
import shutil

@router.post("/doubts/with-file")
async def submit_doubt_with_file(
    student_id: int,
    question: str,
    file: UploadFile = File(...),
):
    # Save file
    with open(f"uploads/{file.filename}", "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Create doubt with file reference
    ...
```

### 2. Email Notifications

Install: `pip install email-validator python-dotenv`

Create `backend/services/email.py`:

```python
import smtplib
from email.mime.text import MIMEText

def send_email(to_email: str, subject: str, body: str):
    sender = "your-email@gmail.com"
    password = os.getenv("EMAIL_PASSWORD")
    
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = to_email
    
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(sender, password)
        server.sendmail(sender, to_email, msg.as_string())
```

### 3. Discussion/Threading

Add `discussions` table with parent_id field to enable threaded conversations.

### 4. Voting/Rating System

Add `doubt_votes` and `response_ratings` tables:

```python
class DoubtVote(Base):
    __tablename__ = "doubt_votes"
    id = Column(Integer, primary_key=True)
    doubt_id = Column(Integer, ForeignKey("doubts.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    value = Column(Integer)  # +1 or -1
    created_at = Column(DateTime, default=datetime.utcnow)
```

### 5. Export to PDF

Install: `pip install reportlab`

```python
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def export_doubt_to_pdf(doubt_id: int):
    doubt = db.query(Doubt).filter(Doubt.id == doubt_id).first()
    
    pdf = canvas.Canvas(f"doubt_{doubt_id}.pdf", pagesize=letter)
    pdf.drawString(100, 750, f"Q: {doubt.question}")
    
    for response in doubt.responses:
        pdf.drawString(100, 700, f"A: {response.answer}")
    
    pdf.save()
```

### 6. Advanced Search with Filters

Add to frontend:

```python
col1, col2, col3 = st.columns(3)
with col1:
    subject_filter = st.selectbox("Subject", ["All", "Physics", ...])
with col2:
    status_filter = st.selectbox("Status", ["All", "Pending", "Resolved"])
with col3:
    date_from = st.date_input("From Date")

# Use filters in API call
results = api_get(
    "/search",
    params={
        "q": query,
        "subject": subject_filter if subject_filter != "All" else None,
        "status": status_filter if status_filter != "All" else None,
    }
)
```

### 7. Mobile App (using Streamlit Mobile or React Native)

Streamlit has built-in mobile support. Just open in mobile browser!

Or create React Native app that calls same FastAPI backend.

### 8. Real-time Collaboration

Add WebSocket to FastAPI:

```python
from fastapi import WebSocket

@app.websocket("/ws/notifications/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Broadcast to user
            await websocket.send_text(f"Notification: {data}")
    except WebSocketDisconnect:
        pass
```

---

## Troubleshooting Deep Dive

### Issue: Slow Similarity Search

**Causes:**
- Large number of resolved doubts
- Model loading time
- Database queries

**Solutions:**
```python
# Implement caching
SIMILARITY_CACHE = {}

def find_similar_cached(question, limit=10):
    if question in SIMILARITY_CACHE:
        return SIMILARITY_CACHE[question]
    
    results = find_similar_questions(question)
    SIMILARITY_CACHE[question] = results
    
    # Limit cache size
    if len(SIMILARITY_CACHE) > 1000:
        SIMILARITY_CACHE.pop(next(iter(SIMILARITY_CACHE)))
    
    return results

# Batch embeddings
resolved_questions = [d['question'] for d in resolved_doubts]
all_embeddings = model.encode(resolved_questions)
```

### Issue: Memory Usage High

**Cause:** Model loaded in memory for every request

**Solution:** Load model once at startup:

```python
# backend/main.py
from sentence_transformers import SentenceTransformer

# Global model instance
model = None

@app.on_event("startup")
async def startup():
    global model
    model = SentenceTransformer("all-MiniLM-L6-v2")
    print("✅ Model loaded")
```

### Issue: Database Locked

**Cause:** Multiple writes simultaneously on SQLite

**Solution:** Use PostgreSQL or add retry logic:

```python
import time

def execute_with_retry(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return func()
        except OperationalError as e:
            if attempt < max_retries - 1:
                time.sleep(1)
            else:
                raise
```

### Issue: Streamlit App Refreshes Continuously

**Cause:** State not properly managed

**Solution:** Use session state effectively:

```python
# Instead of rerun() at every step
if st.button("Submit"):
    result = api_call()
    st.session_state.last_result = result
    st.success("Done!")

# Display last result
if "last_result" in st.session_state:
    st.info(st.session_state.last_result)
```

---

## Production Deployment

### Docker Setup

Create `Dockerfile` in project root:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ backend/
COPY app.py .

EXPOSE 8000 8501

CMD ["sh", "-c", "cd backend && python main.py & streamlit run ../app.py"]
```

Build and run:
```bash
docker build -t synycs .
docker run -p 8000:8000 -p 8501:8501 synycs
```

### Environment Variables

Create `.env`:

```
DATABASE_URL=postgresql://user:pass@db:5432/synycs
API_BASE_URL=https://api.yourdomain.com
SECRET_KEY=your-secret-key
LOG_LEVEL=INFO
```

Load in `backend/main.py`:

```python
from dotenv import load_dotenv
import os

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
```

### Using Gunicorn

```bash
pip install gunicorn
gunicorn backend.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## Monitoring Tools

### Recommended Tools

1. **Database:** pgAdmin (for PostgreSQL)
2. **Logs:** ELK Stack (Elasticsearch, Logstash, Kibana)
3. **Monitoring:** Prometheus + Grafana
4. **APM:** New Relic or DataDog
5. **Error Tracking:** Sentry

### Basic Sentry Integration

```bash
pip install sentry-sdk
```

In `backend/main.py`:

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0
)
```

---

## Performance Benchmarks (Expected)

- Login: < 100ms
- Submit doubt: 200ms (150ms API + 50ms UI rendering)
- Find similar: 500ms-2s (first query loads model)
- Get notifications: 50ms
- List doubts: 100ms

---

Good luck with your advanced customization! 🚀

For more help, refer to:
- FastAPI docs: https://fastapi.tiangolo.com
- Streamlit docs: https://docs.streamlit.io
- SQLAlchemy docs: https://docs.sqlalchemy.org
- PyTorch docs: https://pytorch.org
