# ⚡ Quick Reference Card

**Student Doubt Clarification & Knowledge Management System**

---

## 🚀 Quick Start (60 seconds)

### Setup (First Time)
- Windows: Double-click `setup.bat`
- macOS/Linux: `chmod +x setup.sh && ./setup.sh`

### Run
**Terminal 1:**
```bash
cd backend
python main.py
```

**Terminal 2:**
```bash
streamlit run app.py
```

**Browser:** http://localhost:8501

---

## 🔑 Test Credentials

### Student
- ID: `STU001`
- Name: `John Doe`
- Role: `Student`

### Teacher
- ID: `TECH001`
- Name: `Dr. Smith`
- Role: `Teacher`

---

## 📍 Key URLs

| Purpose | URL |
|---------|-----|
| Main App | http://localhost:8501 |
| Backend Health | http://localhost:8000/health |
| API Docs | http://localhost:8000/docs |
| API Schema | http://localhost:8000/openapi.json |

---

## 🔌 Most Used API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/auth/login` | Login user |
| POST | `/doubts/submit` | Submit doubt |
| GET | `/doubts/similar` | Find similar Qs |
| GET | `/doubts/pending/list/all` | Get pending |
| POST | `/responses/` | Answer doubt |
| PUT | `/responses/resolve/{id}` | Mark resolved |
| GET | `/notifications/{user_id}` | Get notifications |
| POST | `/notifications/send-bulk` | Send bulk notifications |
| GET | `/analytics` | Get statistics |

**API Documentation:** http://localhost:8000/docs

---

## 📊 Database Tables

```
users → doubts → responses
    ↓
notifications
```

### Quick Query Examples

```sql
-- Count doubts
SELECT COUNT(*) FROM doubts;

-- See pending
SELECT * FROM doubts WHERE status='pending';

-- See user notifications
SELECT * FROM notifications WHERE user_id=1 AND is_read=0;
```

**Access DB:** 
```bash
cd backend
sqlite3 doubt_system.db
```

---

## 🐛 Common Fixes

| Issue | Fix |
|-------|-----|
| "Address already in use" | Change port in `backend/main.py` |
| Backend not connecting | Check http://localhost:8000/health |
| No notifications | Wait 3 seconds (auto-refresh) |
| AI model slow first run | Normal - model downloads once |
| Database error | Delete `backend/doubt_system.db` & restart |

---

## 📁 File Locations

| File | Purpose |
|------|---------|
| `app.py` | Streamlit frontend |
| `backend/main.py` | FastAPI server |
| `backend/models.py` | Database schemas |
| `backend/routes/` | API endpoints |
| `backend/services/` | AI services |
| `backend/doubt_system.db` | SQLite database |

---

## 🎯 Quick Workflows

### Student Workflow
1. **Login** → User ID + Name + Role
2. **Submit Doubt** → Question + Subject + Topic
3. **See AI suggestions** → Similar questions with answers
4. **Wait** → Teachers answer
5. **Get notification** → "Your doubt answered"
6. **View answer** → In "My Doubts"

### Teacher Workflow
1. **Login** → User ID + Name + Role
2. **See pending** → "📌 Pending Doubts"
3. **Get notification** → "New doubt assigned"
4. **Answer doubt** → Click Answer + Type response
5. **Mark resolved** → Click "Mark Resolved"
6. **Student notified** → Auto-notify in system

---

## 🤖 AI Features

- **Similarity:** Compares questions using Sentence Transformers
- **Top Results:** Returns 3 most similar resolved questions
- **Auto-Tagging:** Classifies subject and topic automatically

---

## ✅ Feature Checklist

- ✅ Student login & registration
- ✅ Submit doubts with auto-tagging
- ✅ View similar answered questions (AI)
- ✅ Teacher dashboard
- ✅ Answer doubts
- ✅ Mark resolved
- ✅ 🔔 Notifications (real-time)
- ✅ Search functionality
- ✅ Analytics dashboard
- ✅ Export to CSV (via script)

---

## 🚀 Performance Tips

| Tip | Benefit |
|-----|---------|
| Use Chrome/Firefox | Better Streamlit performance |
| Keep backend running | Faster API responses |
| Clear browser cache | Fix UI issues |
| Restart app daily | Memory cleanup |

---

## 📞 Need Help?

1. **Setup Issues:** Read `RUNNING.md`
2. **API Questions:** Visit http://localhost:8000/docs
3. **Code Customization:** Read `ADVANCED_GUIDE.md`
4. **Full Reference:** Read `README.md`
5. **Project Status:** Read `COMPLETE_DELIVERY.md`

---

## 🔧 Configuration

### Change Port

**Backend:** Edit `backend/main.py` line 251
```python
uvicorn.run(..., port=8001)
```

**Frontend:** 
```bash
streamlit run app.py --server.port 8502
```

### Change Database

Edit `backend/database.py`:
```python
DATABASE_URL = "postgresql://user:pass@localhost/db"
```

### Customize Subjects

Edit `backend/services/tagging.py`:
```python
SUBJECT_KEYWORDS = {
    "Your Subject": ["keyword1", "keyword2"],
}
```

---

## 📦 Used Technologies

| Component | Tech |
|-----------|------|
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | SQLite |
| AI Model | Sentence Transformers |
| ORM | SQLAlchemy |
| Validation | Pydantic |

---

## 🎓 Learning Path

1. **Beginner:** Read README.md + Run system
2. **Intermediate:** Customize using ADVANCED_GUIDE.md
3. **Advanced:** Modify backend code
4. **Expert:** Deploy to production

---

## 🔐 Security Notes

- All inputs validated with Pydantic
- SQL injection prevented (ORM)
- CORS configured
- No hardcoded passwords
- Role-based access (student/teacher)

---

## 📈 Analytics Available

- Total doubts count
- Pending vs resolved breakdown
- Most common subject/topic
- Teacher and student counts
- Average response time
- Resolution rate

---

## 🎁 Bonus Features Included

- ✅ Real-time notifications
- ✅ AI similarity matching
- ✅ Auto-subject/topic tagging
- ✅ Search functionality
- ✅ Analytics dashboard
- ✅ Database auto-initialization
- ✅ Modular architecture
- ✅ Production-ready code

---

## 💾 Backup & Restore

**Backup:**
```bash
copy backend\doubt_system.db backup.db  # Windows
```

**Restore:**
```bash
copy backup.db backend\doubt_system.db
```

---

## 🚀 Deployment Options

- **Local:** Windows/Mac/Linux
- **Cloud:** AWS, Heroku, DigitalOcean
- **Docker:** Using Dockerfile
- **VM:** Using setup scripts

---

## 📞 Support Resources

- **FastAPI:** https://fastapi.tiangolo.com
- **Streamlit:** https://docs.streamlit.io
- **SQLAlchemy:** https://docs.sqlalchemy.org
- **Sentence Transformers:** https://www.sbert.net

---

## Version

**Current Version:** 1.0.0  
**Last Updated:** 2024  
**Status:** ✅ Production Ready

---

## Quick Command Reference

```bash
# Initial Setup
setup.bat                          # Windows
./setup.sh                         # Mac/Linux

# Run Application
cd backend && python main.py       # BackendBackend
streamlit run app.py               # Frontend

# Database Access
cd backend && sqlite3 doubt_system.db    # SQLite shell

# Install Package
pip install package_name

# Create Virtual Env
python -m venv venv
venv\Scripts\activate              # Windows
source venv/bin/activate           # Mac/Linux

# Requirements
pip install -r requirements.txt

# Check Health
curl http://localhost:8000/health  # Backend
curl http://localhost:8501         # Frontend
```

---

## ⭐ Star Features

🌟 **Rating System Ready** (for future)  
🌟 **File Upload Ready** (for future)  
🌟 **Email Notifications Ready** (for future)  
🌟 **Threading Ready** (for future)  
🌟 **Mobile Ready** (Streamlit mobile)  

---

**Happy Coding! 🎉**

Keep this card handy for quick reference! 📌
