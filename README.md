# 📚 Student Doubt Clarification & Knowledge Management System

A production-ready web application that helps students ask questions and get answers from teachers, with AI-powered semantic similarity matching for finding relevant solutions to existing doubts.

## 🌟 Features

### Core Features
- **Student Features**
  - Login with ID and Name
  - Submit doubts with subject and topic
  - View AI-suggested similar questions before submitting
  - Maintain personal doubt history
  - View answers from teachers
  - Real-time notifications when doubt is answered

- **Teacher Features**
  - Login system
  - View all pending doubts on dashboard
  - Answer student doubts with detailed explanations
  - Mark doubts as resolved
  - View all resolved doubts
  - Real-time notifications when new doubt is assigned

- **AI Features**
  - Semantic similarity matching using Sentence Transformers
  - Auto-tagging of questions with subject and topic
  - Find top 3 similar resolved questions for new doubts

- **Notification System** ⭐ **MUST-HAVE**
  - Real-time notifications for both students and teachers
  - Teachers notified when student submits doubt
  - Students notified when teacher answers their doubt
  - Mark notifications as read/unread
  - Persistent notification storage in database

- **Analytics**
  - Dashboard with key metrics
  - Pending vs resolved doubts count
  - Most common subjects and topics
  - Average response time tracking
  - Resolution rate calculation

## 📋 Tech Stack

| Component | Technology |
|-----------|-----------|
| **Frontend** | Streamlit |
| **Backend** | FastAPI |
| **Database** | SQLite |
| **AI/ML** | Sentence Transformers (all-MiniLM-L6-v2) |
| **ORM** | SQLAlchemy |
| **Validation** | Pydantic |

## 📁 Project Structure

```
SYNYCS/
├── backend/                           # FastAPI Backend
│   ├── main.py                       # Main FastAPI application
│   ├── models.py                     # SQLAlchemy ORM models
│   ├── schemas.py                    # Pydantic request/response schemas
│   ├── database.py                   # Database configuration
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py                   # Authentication endpoints
│   │   ├── doubts.py                 # Doubt management endpoints
│   │   ├── responses.py              # Answer management endpoints
│   │   └── notifications.py          # Notification endpoints
│   └── services/
│       ├── __init__.py
│       ├── similarity.py             # Semantic similarity using sentence-transformers
│       └── tagging.py                # Auto-tagging service
├── app.py                            # Streamlit Frontend Application
├── requirements.txt                  # Python dependencies
├── doubt_system.db                   # SQLite database (auto-created)
└── README.md                         # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

#### 1. Clone/Setup the Project
```bash
cd SYNYCS
```

#### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- FastAPI & Uvicorn for backend
- Streamlit for frontend
- SQLAlchemy for database ORM
- Sentence Transformers for AI similarity
- PyTorch (required by sentence-transformers)

#### 4. Start the Backend Server

Open a terminal and run:
```bash
cd backend
python main.py
```

You should see:
```
📊 Initializing database...
✅ Database initialized!
🚀 Starting Student Doubt Clarification System Backend...
📚 FastAPI documentation will be available at: http://localhost:8000/docs
🔗 Backend running on: http://localhost:8000
```

The backend will:
- Create SQLite database automatically
- Be available at `http://localhost:8000`
- OpenAPI docs available at `http://localhost:8000/docs`

#### 5. Start the Frontend Application

Open another terminal and run:
```bash
streamlit run app.py
```

You should see:
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
```

Open your browser and navigate to `http://localhost:8501`

## 📖 How to Use

### Student Workflow

1. **Login**
   - Enter Student ID (e.g., STU001)
   - Enter your name
   - Select "Student" role
   - Click "Login"

2. **Ask a Doubt**
   - Go to "📝 Ask Question" tab
   - Select Subject (Physics, Mathematics, etc.)
   - Enter Topic (optional)
   - Type your question in detail
   - Click "Check for Similar Answers First"
   - Review suggested similar questions with answers
   - Click "Submit Doubt" to post

3. **Track Your Doubts**
   - Go to "📖 My Doubts"
   - View all your submitted doubts
   - Filter by "Pending" or "Resolved"
   - Click "View" to see teacher's answer

4. **Notifications**
   - Check sidebar for "🔔 Notifications"
   - See when teacher answers your doubt
   - Mark notifications as read

### Teacher Workflow

1. **Login**
   - Enter Teacher ID (e.g., TECH001)
   - Enter your name
   - Select "Teacher" role
   - Click "Login"

2. **View Pending Doubts**
   - Go to "📌 Pending Doubts"
   - See list of all student doubts
   - See real-time count of pending doubts

3. **Answer a Doubt**
   - Click "Answer" on any doubt
   - Type your detailed answer
   - Click "Submit Answer"
   - Click "Mark Resolved" to mark as complete

4. **Track Your Work**
   - Go to "✅ Resolved Doubts" to see your answered doubts
   - Go to "👥 My Answers" to see all your responses

5. **Notifications**
   - Check sidebar for "🔔 Notifications"
   - See when new doubts are assigned
   - See notification count updates

## 🔌 API Endpoints

### Authentication
- `POST /auth/login` - User login/registration
- `GET /auth/users` - Get all users
- `GET /auth/users/{role}` - Get users by role

### Doubts
- `POST /doubts/submit` - Submit a new doubt
- `GET /doubts` - List all doubts
- `GET /doubts/{doubt_id}` - Get specific doubt
- `GET /doubts/student/{student_id}` - Get student's doubts
- `GET /doubts/similar?question=...` - Find similar doubts
- `GET /doubts/pending/list/all` - Get all pending doubts
- `GET /doubts/resolved/list/all` - Get all resolved doubts

### Responses
- `POST /responses` - Add answer to doubt
- `PUT /responses/resolve/{doubt_id}` - Mark doubt as resolved
- `GET /responses/{doubt_id}` - Get all answers for a doubt
- `GET /responses/teacher/{teacher_id}` - Get teacher's answers

### Notifications ⭐
- `GET /notifications/{user_id}` - Get user notifications
- `GET /notifications/{user_id}/unread` - Get unread notifications
- `POST /notifications/send` - Send notification
- `POST /notifications/send-bulk` - Send bulk notifications
- `PUT /notifications/{notification_id}/read` - Mark as read
- `PUT /notifications/{user_id}/read-all` - Mark all as read
- `GET /notifications/{user_id}/count` - Get unread count

### Analytics
- `GET /analytics` - Get system analytics
- `GET /analytics/dashboard` - Get dashboard analytics

### Search
- `GET /search?q=...` - Search doubts

## 🗂️ Database Schema

### Users Table
```
id (Integer, Primary Key)
user_id (String, Unique)          - Custom ID like STU001 or TECH001
name (String)                     - User's full name
role (String)                     - 'student' or 'teacher'
created_at (DateTime)             - Account creation time
```

### Doubts Table
```
id (Integer, Primary Key)
student_id (Integer, Foreign Key) - Reference to Users table
question (Text)                   - The question text
subject (String)                  - Subject category
topic (String)                    - Specific topic
status (String)                   - 'pending' or 'resolved'
created_at (DateTime)             - When doubt was posted
updated_at (DateTime)             - When doubt was last updated
```

### Responses Table
```
id (Integer, Primary Key)
doubt_id (Integer, Foreign Key)   - Reference to Doubts table
teacher_id (Integer, Foreign Key) - Reference to Users table (teacher)
answer (Text)                     - The answer text
created_at (DateTime)             - When answer was given
```

### Notifications Table
```
id (Integer, Primary Key)
user_id (Integer, Foreign Key)    - Reference to Users table
message (String)                  - Notification message
notification_type (String)        - Type of notification
related_doubt_id (Integer, FK)    - Reference to related doubt
is_read (Boolean)                 - Read status
created_at (DateTime)             - When notification was created
```

## 🤖 AI Features Explained

### Semantic Similarity Matching
- Uses `sentence-transformers` library with `all-MiniLM-L6-v2` model
- Converts questions to embeddings (384-dimensional vectors)
- Compares new question with all resolved doubts
- Returns top 3 most similar questions with similarity scores
- Only shows answers if similarity > 0.3 (configurable)

### Auto Tagging
- Keyword-based approach for auto-tagging subjects
- Subject keywords mapping for: Physics, Mathematics, Chemistry, Biology, History, English, Commerce
- Topic prediction based on subject-specific keywords
- Helps categorize questions automatically

## 🔧 Configuration

### Modify API URL
Edit the `API_BASE_URL` in `app.py`:
```python
API_BASE_URL = "http://localhost:8000"  # Change if backend is on different host/port
```

### Modify Similarity Threshold
In `backend/routes/doubts.py`, modify the `threshold` parameter:
```python
similar = SimilarityService.find_similar_questions(
    new_question=question,
    resolved_doubts=doubts_data,
    top_k=3,
    threshold=0.3  # Change this value (0.0 to 1.0)
)
```

### Modify Notification Refresh Interval
In `app.py`, modify `REFRESH_INTERVAL`:
```python
REFRESH_INTERVAL = 3  # seconds between notification checks
```

## 🐛 Troubleshooting

### Issue: "Connection refused" when starting Streamlit
**Solution:** Make sure backend is running first. Start backend in separate terminal before starting Streamlit.

### Issue: "ModuleNotFoundError" when running backend
**Solution:** Ensure you're in the correct directory and virtual environment is activated. Try reinstalling requirements:
```bash
pip install -r requirements.txt --force-reinstall
```

### Issue: AI model takes time to load first time
**Solution:** Normal behavior. Sentence Transformers downloads the model (~27MB) on first use. Subsequent runs will be faster.

### Issue: Database errors
**Solution:** Delete `doubt_system.db` and restart backend to reinitialize database:
```bash
del doubt_system.db  # Windows
# or
rm doubt_system.db   # macOS/Linux
```

### Issue: Port already in use
**Solution:** Change port and update config:
```bash
# For backend
python main.py  # Edit main.py to change from port 8000

# For Streamlit
streamlit run app.py --server.port 8502
```

## 📊 Sample Data

To test the system, create sample data:

### 1. Login as teacher multiple times
- ID: TECH001, Name: Dr. Smith, Role: Teacher
- ID: TECH002, Name: Prof. Johnson, Role: Teacher

### 2. Login as students
- ID: STU001, Name: John Doe, Role: Student
- ID: STU002, Name: Jane Smith, Role: Student

### 3. Students submit doubts
- Ask questions like "What is Newton's First Law?" (Physics)
- Ask questions like "How to solve quadratic equations?" (Mathematics)

### 4. Teachers answer doubts
- Go to pending doubts
- Provide detailed answers
- Mark as resolved

### 5. View in Analytics
- See pending/resolved counts
- See most common subjects
- See response time metrics

## 🚀 Production Deployment

### For Production:
1. Use a real database (PostgreSQL, MySQL) instead of SQLite
2. Set proper CORS origins in FastAPI
3. Add authentication tokens (JWT)
4. Enable HTTPS/SSL
5. Use environment variables for secrets
6. Deploy FastAPI on Heroku/AWS/DigitalOcean
7. Deploy Streamlit on Streamlit Cloud or similar

### Example .env file (to be created):
```
DATABASE_URL=postgresql://user:password@localhost/doubt_db
API_BASE_URL=https://api.yourdomain.com
SECRET_KEY=your_secret_key_here
```

## 📝 Code Quality

- **Modular Design:** Separate routes, services, models
- **Type Hints:** Full Pydantic validation
- **Error Handling:** Proper HTTP status codes
- **Documentation:** Comprehensive docstrings
- **Clean Code:** Clear variable names and comments

## 🔐 Security Considerations

- Input validation with Pydantic
- SQL injection prevention (using ORM)
- CORS protection configured
- Error messages don't expose system details
- Rate limiting (can be added)

## 📚 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [SQLAlchemy Tutorial](https://docs.sqlalchemy.org/)
- [Sentence Transformers](https://www.sbert.net/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## 🤝 Contributing

Feel free to enhance this system with:
- File upload support for code snippets/images
- Email notifications
- Advanced search filters
- Discussion/threading on doubts
- Voting/rating system
- Export doubt history as PDF
- Mobile app
- WebSocket for real-time notifications

## 📄 License

This project is open source and available for educational and production use.

## ✅ Checklist - All Features Implemented

- ✅ Student login with database storage
- ✅ Doubt submission with auto-tagging
- ✅ AI semantic similarity matching
- ✅ Teacher login
- ✅ Pending and resolved doubt views
- ✅ Teacher answer submission
- ✅ Resolve doubt functionality
- ✅ **Notification system (CRITICAL)**
  - ✅ Notify teachers when student submits doubt
  - ✅ Notify student when teacher answers
  - ✅ Real-time UI notifications
  - ✅ Mark as read/unread
  - ✅ Persistent storage in database
- ✅ Analytics dashboard
- ✅ Search functionality
- ✅ Production-ready modular code structure
- ✅ Complete FastAPI backend
- ✅ Complete Streamlit frontend
- ✅ SQLite database with auto-initialization
- ✅ Requirements.txt with all dependencies

## 🎉 Ready to Use!

The system is complete and production-ready. All components work together seamlessly with proper error handling, validation, and user experience.

---

**Happy Coding! 🚀**
