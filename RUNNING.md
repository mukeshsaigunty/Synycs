# 🚀 How to Run the Student Doubt Clarification System

Complete guide to get the system running on your machine.

## Quick Start (Manual Setup)

### Step 1: Open Two Terminals

You'll need two terminal windows - one for backend and one for frontend.

### Step 2: Terminal 1 - Start the Backend

```bash
cd backend
python main.py
```

**Expected Output:**
```
📊 Initializing database...
✅ Database initialized!
🚀 Starting Student Doubt Clarification System Backend...
📚 FastAPI documentation will be available at: http://localhost:8000/docs
🔗 Backend running on: http://localhost:8000
INFO:     Uvicorn running on http://0.0.0.0:8000
```

✅ Backend is now running. Keep this terminal open.

### Step 3: Terminal 2 - Start the Frontend

In your main project directory (not backend):

```bash
streamlit run app.py
```

**Expected Output:**
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501

If you'd like to report a bug or share feedback, please visit https://discuss.streamlit.io
```

### Step 4: Open Browser

Go to: **http://localhost:8501**

You should see the login page of the Student Doubt Clarification System!

---

## Using Setup Scripts (Automatic)

### Windows Users

1. **First Time Only:**
   Double-click `setup.bat` to install all dependencies and create virtual environment.

2. **After Setup:**
   - Open Terminal 1: `venv\Scripts\activate` then `cd backend && python main.py`
   - Open Terminal 2: `streamlit run app.py`

### macOS/Linux Users

1. **First Time Only:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

2. **After Setup:**
   - Open Terminal 1: `source venv/bin/activate && cd backend && python main.py`
   - Open Terminal 2: `streamlit run app.py`

---

## Testing the System

### Test Scenario 1: Basic Workflow

#### Teacher Login & Answer Doubt

1. **Open App** → http://localhost:8501
2. **Login as Teacher:**
   - User ID: `TECH001`
   - Name: `Dr. Smith`
   - Role: `Teacher` → Login

3. **Create & Submit a Test Doubt (as Student first):**
   - Open new browser tab
   - Login as Student:
     - User ID: `STU001`
     - Name: `John Doe`
     - Role: `Student` → Login
   - Go to "📝 Ask Question"
   - Subject: "Physics"
   - Topic: "Newton's Laws"
   - Question: "What is Newton's First Law of Motion?"
   - Click "Check for Similar Answers First" (should find nothing)
   - Click "Submit Doubt"
   - ✅ See notification created

4. **Teacher Answers the Doubt:**
   - Switch to teacher tab
   - Refresh page (or wait for auto-refresh)
   - 🔔 See notification for new doubt
   - Go to "📌 Pending Doubts"
   - Click "Answer" on the doubt
   - Type answer: "Newton's First Law states that an object at rest stays at rest, and an object in motion stays in motion unless acted upon by a force."
   - Click "Submit Answer"
   - ✅ Doubt answered successfully

5. **Student Receives Notification:**
   - Switch to student tab
   - Refresh page
   - 🔔 See notification "Your doubt has been answered"
   - Go to "📖 My Doubts"
   - Click "View" to see the answer

---

### Test Scenario 2: AI Similarity Matching

1. **Login as Student:**
   - User ID: `STU002`
   - Name: `Jane Smith`
   - Role: `Student`

2. **Ask a Question:**
   - Go to "📝 Ask Question"
   - Subject: "Physics"
   - Topic: "Newton's Laws"
   - Question: "Explain the concept of inertia and Newton's First Law"
   - Click "Check for Similar Answers First"
   - ✅ Should find the previous question from STU001 with similarity score
   - Review the similar answer
   - Click "Submit Doubt" (or cancel to avoid duplicate)

---

### Test Scenario 3: Searching Doubts

1. **Go to "🔍 Search"**
2. **Search for:** "Newton" or "Physics" or "motion"
3. **Expected:** See all doubts containing those keywords

---

### Test Scenario 4: Analytics Dashboard

1. **Any user role** → Go to "📊 Analytics"
2. **See:**
   - Total doubts count
   - Pending vs resolved count
   - Number of teachers and students
   - Most common subject
   - Most common topic
   - Average response time

---

## Database Inspection

### View SQLite Database

#### Using SQLite3 (Command Line)

```bash
# Navigate to project root
cd backend
sqlite3 doubt_system.db

# Inside SQLite prompt:
.tables                    # Show all tables
SELECT * FROM users;       # View all users
SELECT * FROM doubts;      # View all doubts
SELECT * FROM responses;   # View all responses
SELECT * FROM notifications;  # View all notifications
.quit                      # Exit
```

#### Using DB Browser for SQLite (GUI)

1. Download: https://sqlitebrowser.org/
2. File → Open Database
3. Navigate to `backend/doubt_system.db`
4. Explore tables visually

---

## API Testing

### Using FastAPI Swagger UI

1. Go to: **http://localhost:8000/docs**
2. **Try out any endpoint:**
   - POST /auth/login - Test login
   - GET /doubts - Get all doubts
   - GET /notifications/{user_id} - Get notifications
   - POST /responses - Submit answer

### Using cURL (Command Line)

```bash
# Login a student
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"STU001","name":"John","role":"student"}'

# Get all doubts
curl "http://localhost:8000/doubts"

# Get notifications for user ID 1
curl "http://localhost:8000/notifications/1"
```

### Using Python Requests

```python
import requests

# Login
response = requests.post(
    "http://localhost:8000/auth/login",
    json={"user_id": "STU001", "name": "John", "role": "student"}
)
print(response.json())

# Get all doubts
response = requests.get("http://localhost:8000/doubts")
print(response.json())
```

---

## Common Issues & Solutions

### Issue 1: Backend fails to start
```
ERROR: Address already in use
```
**Solution:** Port 8000 is already in use. Either:
- Kill the process using port 8000
- Or change port in `backend/main.py` line 251: `port=8001`

### Issue 2: Frontend can't connect to backend
```
❌ API Error: Connection refused
```
**Solution:**
1. Make sure backend is running on port 8000
2. Check API_BASE_URL in `app.py` is correct
3. Try accessing http://localhost:8000/health in browser

### Issue 3: Sentence Transformers model is downloading
```
This may take 1-2 minutes on first run
```
**Solution:** This is normal. The ~27MB AI model downloads only once. Subsequent runs are fast.

### Issue 4: Database error
```
sqlalchemy.exc.OperationalError
```
**Solution:** Delete the database and restart:
```bash
# Delete database file
del backend\doubt_system.db  # Windows
# or
rm backend/doubt_system.db   # macOS/Linux

# Restart backend
cd backend
python main.py
```

### Issue 5: Notifications not showing in real-time
**Solution:** Streamlit auto-refreshes every 3 seconds. You can:
- Manually refresh browser
- Go to another tab and back
- Wait 3 seconds

---

## Performance Tips

1. **For AI Similarity:**
   - First query takes 1-2 seconds (loading model)
   - Subsequent queries are faster
   - Adjust batch size in `services/similarity.py` if needed

2. **For Many Users:**
   - SQLite can handle ~100 concurrent users
   - For production, switch to PostgreSQL/MySQL

3. **Browser Performance:**
   - Clear browser cache if UI feels slow
   - Use Chrome/Firefox (better than Safari for Streamlit)

---

## Database Reset

To start fresh with empty database:

```bash
# Stop backend and frontend
# Delete the database
del backend\doubt_system.db  # Windows
# or
rm backend/doubt_system.db   # macOS/Linux

# Restart backend - new database will be created
cd backend
python main.py
```

---

## Running on Different Port

### Backend (FastAPI)
Edit `backend/main.py`:
```python
uvicorn.run(
    app,
    host="0.0.0.0",
    port=8001,  # Change to desired port
    ...
)
```

### Frontend (Streamlit)
```bash
streamlit run app.py --server.port 8502
```

### Update Frontend Config
In `app.py`:
```python
API_BASE_URL = "http://localhost:8001"  # Match backend port
```

---

## Monitoring

### Check Backend Health
```bash
curl http://localhost:8000/health
```

Should return:
```json
{
  "status": "healthy",
  "service": "Student Doubt Clarification System",
  "timestamp": "2024-01-15T12:00:00"
}
```

### View System Logs

**Backend logs:** Displayed in terminal running FastAPI

**Frontend logs:** Displayed in terminal running Streamlit

---

## Next Steps After Setup

1. ✅ Verify both backend and frontend are running
2. ✅ Create test accounts (student and teacher)
3. ✅ Submit a test doubt
4. ✅ Get answer from teacher
5. ✅ Check notifications working
6. ✅ View analytics dashboard
7. ✅ Read [README.md](README.md) for detailed documentation

---

## Production Checklist

Before deploying to production:

- [ ] Change database from SQLite to PostgreSQL/MySQL
- [ ] Set CORS properly (restrict origins)
- [ ] Enable HTTPS/SSL
- [ ] Set up environment variables (.env file)
- [ ] Add authentication tokens (JWT)
- [ ] Set up logging and monitoring
- [ ] Add rate limiting
- [ ] Test with multiple concurrent users
- [ ] Review security settings
- [ ] Set up backup strategy
- [ ] Document deployment procedure

---

Good luck! 🚀 Enjoy using the Student Doubt Clarification System!
