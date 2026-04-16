"""
Streamlit Frontend for Student Doubt Clarification System
Production-ready UI with role-based views
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
from typing import Optional, List, Dict
import pandas as pd

# ==================== Configuration ====================
API_BASE_URL = "http://localhost:8000"
REFRESH_INTERVAL = 3  # seconds

# Configure page
st.set_page_config(
    page_title="Doubt Clarification System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .stTabs [role="tab"] {
        font-weight: bold;
    }
    .notification-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid;
    }
    .notification-new {
        background-color: #d4edff;
        border-color: #0066cc;
    }
    .notification-read {
        background-color: #f0f0f0;
        border-color: #666;
    }
    .doubt-card {
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #ddd;
        margin: 1rem 0;
        background-color: #f9f9f9;
    }
    .button-container {
        display: flex;
        gap: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


# ==================== Session State ====================
def init_session_state():
    """Initialize session state variables"""
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "user_name" not in st.session_state:
        st.session_state.user_name = None
    if "user_role" not in st.session_state:
        st.session_state.user_role = None
    if "last_notification_check" not in st.session_state:
        st.session_state.last_notification_check = 0
    if "notifications" not in st.session_state:
        st.session_state.notifications = []


# ==================== API Helper Functions ====================
def api_post(endpoint: str, data: dict = None, json_data: dict = None):
    """Make POST request to API"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        if json_data:
            response = requests.post(url, json=json_data, timeout=10)
        else:
            response = requests.post(url, data=data, timeout=10)
        return response.json() if response.status_code < 400 else None
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        return None


def api_get(endpoint: str, params: dict = None):
    """Make GET request to API"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        response = requests.get(url, params=params, timeout=10)
        return response.json() if response.status_code < 400 else None
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        return None


def api_put(endpoint: str, data: dict = None, json_data: dict = None):
    """Make PUT request to API"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        if json_data:
            response = requests.put(url, json=json_data, timeout=10)
        else:
            response = requests.put(url, data=data, timeout=10)
        return response.json() if response.status_code < 400 else None
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        return None


# ==================== Authentication ====================
def login_user(user_id: str, name: str, role: str) -> bool:
    """Authenticate user"""
    result = api_post("/auth/login", json_data={
        "user_id": user_id,
        "name": name,
        "role": role
    })
    
    if result:
        st.session_state.user_id = result["id"]
        st.session_state.user_name = result["name"]
        st.session_state.user_role = result["role"]
        st.success(f"✅ {result['message']}")
        return True
    else:
        st.error("❌ Login failed. Please try again.")
        return False


def logout_user():
    """Logout user"""
    st.session_state.user_id = None
    st.session_state.user_name = None
    st.session_state.user_role = None
    st.session_state.notifications = []
    st.success("✅ Logged out successfully!")


# ==================== Notification Functions ====================
def fetch_notifications():
    """Fetch unread notifications"""
    if not st.session_state.user_id:
        return []
    
    notifications = api_get(f"/notifications/{st.session_state.user_id}/unread")
    return notifications or []


def update_notifications():
    """Update notifications if needed"""
    current_time = time.time()
    
    if current_time - st.session_state.last_notification_check > REFRESH_INTERVAL:
        st.session_state.notifications = fetch_notifications()
        st.session_state.last_notification_check = current_time


def display_notifications():
    """Display notifications in sidebar"""
    if not st.session_state.user_id:
        return
    
    update_notifications()
    
    notifications = st.session_state.notifications
    
    with st.sidebar:
        st.markdown("---")
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.subheader("🔔 Notifications")
        
        with col2:
            if st.button("🔄", key="refresh_notifications", help="Refresh"):
                st.session_state.notifications = fetch_notifications()
                st.rerun()
        
        if not notifications:
            st.info("ℹ️ No unread notifications")
        else:
            st.warning(f"⚠️ You have {len(notifications)} unread notification(s)")
            
            for notif in notifications:
                with st.container():
                    message = notif.get("message", "")
                    notif_type = notif.get("notification_type", "")
                    
                    # Display notification
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        if notif_type == "doubt_assigned":
                            st.markdown(f"📌 **New Doubt**: {message}")
                        elif notif_type == "doubt_answered":
                            st.markdown(f"✅ **Answered**: {message}")
                        else:
                            st.markdown(f"ℹ️ {message}")
                    
                    with col2:
                        if st.button("✓", key=f"read_{notif['id']}", help="Mark as read"):
                            api_put(f"/notifications/{notif['id']}/read")
                            st.session_state.notifications = fetch_notifications()
                            st.rerun()


# ==================== Login Page ====================
def show_login_page():
    """Display login page"""
    st.title("📚 Student Doubt Clarification System")
    st.subheader("Login to Continue")
    
    col1, col2, col3 = st.columns(3)
    
    with col2:
        st.markdown("---")
        
        # Login form
        user_id = st.text_input(
            "User ID",
            placeholder="e.g., STU001 or TECH001",
            key="login_user_id"
        )
        
        name = st.text_input(
            "Full Name",
            placeholder="Enter your name",
            key="login_name"
        )
        
        role = st.selectbox(
            "Select Role",
            ["student", "teacher"],
            format_func=lambda x: "👨‍🎓 Student" if x == "student" else "👨‍🏫 Teacher"
        )
        
        if st.button("🔓 Login", use_container_width=True):
            if user_id and name:
                if login_user(user_id, name, role):
                    time.sleep(1)
                    st.rerun()
            else:
                st.error("❌ Please fill in all fields")
        
        st.markdown("---")
        st.info("💡 First login will create your account automatically")


# ==================== Student Dashboard ====================
def show_student_dashboard():
    """Display student dashboard"""
    st.title(f"👨‍🎓 Student Dashboard - {st.session_state.user_name}")
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("---")
        st.subheader("📋 Navigation")
        page = st.selectbox(
            "Go to:",
            ["📝 Ask Question", "📖 My Doubts", "🔍 Search", "📊 Analytics"]
        )
    
    if page == "📝 Ask Question":
        show_student_submit_doubt()
    elif page == "📖 My Doubts":
        show_student_doubts()
    elif page == "🔍 Search":
        show_search_page()
    elif page == "📊 Analytics":
        show_analytics_page()


def show_student_submit_doubt():
    """Student form to submit doubt"""
    st.subheader("📝 Submit Your Doubt")
    
    col1, col2 = st.columns(2)
    
    with col1:
        subject = st.selectbox(
            "Subject",
            ["Physics", "Mathematics", "Chemistry", "Biology", "English", "History", "Commerce", "Other"]
        )
    
    with col2:
        topic = st.text_input(
            "Topic (Optional)",
            placeholder="e.g., Newton's Laws, Quadratic Equations"
        )
    
    question = st.text_area(
        "Your Question",
        placeholder="Describe your doubt in detail...",
        height=150
    )
    
    if st.button("🔍 Check for Similar Answers First", use_container_width=True):
        if question.strip():
            st.info("⏳ Searching for similar questions...")
            
            similar = api_get(
                "/doubts/similar",
                params={"question": question, "student_id": st.session_state.user_id}
            )
            
            if similar:
                st.success(f"✅ Found {len(similar)} similar question(s)!")
                
                for i, sim_question in enumerate(similar, 1):
                    with st.expander(f"**{i}. {sim_question['question'][:80]}...** (Similarity: {sim_question['similarity_score']:.1%})"):
                        st.markdown(f"**Subject:** {sim_question['subject']}")
                        st.markdown(f"**Topic:** {sim_question['topic']}")
                        if sim_question['answer']:
                            st.markdown("**Answer:**")
                            st.info(sim_question['answer'])
            else:
                st.info("ℹ️ No similar questions found. This will help create new content!")
    
    if st.button("✅ Submit Doubt", use_container_width=True, type="primary"):
        if question.strip() and subject:
            result = api_post(
                f"/doubts/submit?student_id={st.session_state.user_id}",
                json_data={
                    "question": question,
                    "subject": subject,
                    "topic": topic if topic else "General"
                }
            )
            
            if result:
                st.success("✅ Doubt submitted successfully!")
                st.info("🔔 Teachers have been notified about your doubt")
                time.sleep(2)
                st.rerun()
            else:
                st.error("❌ Failed to submit doubt")
        else:
            st.error("❌ Please fill in all required fields")


def show_student_doubts():
    """Show student's doubt history"""
    st.subheader("📖 My Doubts")
    
    doubts = api_get(f"/doubts/student/{st.session_state.user_id}")
    
    if not doubts:
        st.info("ℹ️ You haven't submitted any doubts yet")
        return
    
    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        status_filter = st.selectbox("Filter by Status:", ["All", "Pending", "Resolved"])
    
    # Filter doubts
    filtered_doubts = doubts
    if status_filter != "All":
        filtered_doubts = [d for d in doubts if d["status"].lower() == status_filter.lower()]
    
    for doubt in filtered_doubts:
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                status_emoji = "⏳" if doubt["status"] == "pending" else "✅"
                st.markdown(f"{status_emoji} **{doubt['question'][:80]}...**")
                st.caption(f"Subject: {doubt['subject']} | Topic: {doubt['topic']} | Posted: {doubt['created_at'][:10]}")
            
            with col2:
                if doubt["status"] == "pending":
                    st.warning("Pending")
                else:
                    st.success("Resolved")
            
            with col3:
                if st.button("View", key=f"view_doubt_{doubt['id']}"):
                    st.session_state.selected_doubt = doubt['id']
                    st.rerun()
            
            # Show responses if expanded
            if st.session_state.get("selected_doubt") == doubt["id"]:
                st.markdown("---")
                st.subheader("Responses")
                
                responses = api_get(f"/responses/{doubt['id']}")
                
                if responses:
                    for response in responses:
                        st.markdown(f"**Teacher:** {response.get('teacher', {}).get('name', 'Unknown')}")
                        st.info(response["answer"])
                        st.caption(f"Answered on: {response['created_at']}")
                else:
                    st.info("No responses yet")
                
                st.markdown("---")


# ==================== Teacher Dashboard ====================
def show_teacher_dashboard():
    """Display teacher dashboard"""
    st.title(f"👨‍🏫 Teacher Dashboard - {st.session_state.user_name}")
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("---")
        st.subheader("📋 Navigation")
        page = st.selectbox(
            "Go to:",
            ["📌 Pending Doubts", "✅ Resolved Doubts", "👥 My Answers", "📊 Analytics"]
        )
    
    if page == "📌 Pending Doubts":
        show_pending_doubts()
    elif page == "✅ Resolved Doubts":
        show_resolved_doubts()
    elif page == "👥 My Answers":
        show_teacher_answers()
    elif page == "📊 Analytics":
        show_analytics_page()


def show_pending_doubts():
    """Show pending doubts for teacher"""
    st.subheader("📌 Pending Doubts")
    
    doubts = api_get("/doubts/pending/list/all")
    
    if not doubts:
        st.success("✅ No pending doubts!")
        return
    
    st.warning(f"⚠️ {len(doubts)} pending doubt(s)")
    
    for doubt in sorted(doubts, key=lambda x: x["created_at"], reverse=True):
        with st.container():
            col1, col2 = st.columns([4, 1])
            
            with col1:
                st.markdown(f"**Q: {doubt['question'][:80]}...**")
                st.caption(f"From: {doubt['student']['name']} | Subject: {doubt['subject']} | Topic: {doubt['topic']}")
                st.caption(f"Posted: {doubt['created_at'][:16]}")
            
            with col2:
                if st.button("Answer", key=f"answer_{doubt['id']}", use_container_width=True):
                    st.session_state.selected_to_answer = doubt['id']
                    st.rerun()
            
            # Show answer form if selected
            if st.session_state.get("selected_to_answer") == doubt["id"]:
                st.markdown("---")
                st.subheader("📝 Provide Answer")
                
                answer = st.text_area(
                    "Your Answer",
                    placeholder="Provide a detailed answer...",
                    height=150,
                    key=f"answer_text_{doubt['id']}"
                )
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("✅ Submit Answer", use_container_width=True, type="primary"):
                        if answer.strip():
                            result = api_post(
                                f"/responses/?teacher_id={st.session_state.user_id}",
                                json_data={
                                    "doubt_id": doubt['id'],
                                    "answer": answer
                                }
                            )
                            
                            if result:
                                st.success("✅ Answer submitted!")
                                st.rerun()
                        else:
                            st.error("❌ Please provide an answer")
                
                with col2:
                    if st.button("Mark Resolved", use_container_width=True):
                        api_put(f"/responses/resolve/{doubt['id']}")
                        st.success("✅ Doubt marked as resolved!")
                        st.rerun()
                
                with col3:
                    if st.button("Cancel", use_container_width=True):
                        st.session_state.selected_to_answer = None
                        st.rerun()
                
                st.markdown("---")


def show_resolved_doubts():
    """Show resolved doubts"""
    st.subheader("✅ Resolved Doubts")
    
    doubts = api_get("/doubts/resolved/list/all")
    
    if not doubts:
        st.info("ℹ️ No resolved doubts yet")
        return
    
    st.success(f"✅ {len(doubts)} resolved doubt(s)")
    
    for doubt in sorted(doubts, key=lambda x: x["updated_at"], reverse=True):
        with st.container():
            col1, col2 = st.columns([4, 1])
            
            with col1:
                st.markdown(f"**Q: {doubt['question'][:80]}...**")
                st.caption(f"From: {doubt['student']['name']} | Subject: {doubt['subject']}")
                st.caption(f"Resolved: {doubt['updated_at'][:16]}")
            
            with col2:
                if st.button("View", key=f"view_resolved_{doubt['id']}"):
                    st.session_state.view_resolved = doubt['id']
                    st.rerun()
            
            # Show responses
            if st.session_state.get("view_resolved") == doubt["id"]:
                st.markdown("---")
                
                responses = api_get(f"/responses/{doubt['id']}")
                
                if responses:
                    for response in responses:
                        st.success(f"**Teacher:** {response.get('teacher', {}).get('name', 'Unknown')}")
                        st.info(response["answer"])
                
                st.markdown("---")


def show_teacher_answers():
    """Show teacher's answers"""
    st.subheader("👥 My Answers")
    
    responses = api_get(f"/responses/teacher/{st.session_state.user_id}")
    
    if not responses:
        st.info("ℹ️ You haven't answered any doubts yet")
        return
    
    st.info(f"ℹ️ You have answered {len(responses)} doubt(s)")
    
    for response in responses:
        with st.container():
            st.markdown(f"**Your Answer:** {response['answer'][:100]}...")
            st.caption(f"Answered on: {response['created_at']}")


# ==================== Search Page ====================
def show_search_page():
    """Global search page"""
    st.subheader("🔍 Search Doubts")
    
    search_query = st.text_input(
        "Search for questions, subjects, or topics",
        placeholder="e.g., Newton, Integration, Biology"
    )
    
    if search_query:
        results = api_get("/search", params={"q": search_query})
        
        if results and results.get("results"):
            st.success(f"Found {results['total_results']} result(s)")
            
            for doubt in results["results"]:
                with st.container():
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        status_emoji = "⏳" if doubt["status"] == "pending" else "✅"
                        st.markdown(f"{status_emoji} {doubt['question'][:80]}...")
                        st.caption(f"Subject: {doubt['subject']} | Topic: {doubt['topic']}")
                    
                    with col2:
                        if doubt["status"] == "pending":
                            st.warning("Pending")
                        else:
                            st.success("Resolved")
        else:
            st.info("ℹ️ No results found")


# ==================== Analytics Page ====================
def show_analytics_page():
    """Show analytics and statistics"""
    st.subheader("📊 System Analytics")
    
    try:
        analytics = api_get("/analytics/dashboard")
        
        if not analytics:
            st.error("❌ Failed to fetch analytics - Backend may not be responding")
            st.info("💡 Make sure backend is running: http://localhost:8000/health")
            return
        
        # Display metric cards
        st.markdown("### 📈 Key Metrics")
        
        cards = analytics.get("cards", [])
        
        if not cards:
            st.warning("⚠️ No metric cards available")
            return
        
        cols = st.columns(len(cards))
        for i, card in enumerate(cards):
            with cols[i]:
                st.metric(
                    card.get("title", "N/A"),
                    card.get("value", 0),
                    delta=None
                )
        
        # Additional metrics
        st.markdown("### 📊 Additional Statistics")
        
        meta = analytics.get("meta", {})
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"📌 Most Common Subject: **{meta.get('most_common_subject', 'N/A')}**")
            st.info(f"📚 Most Common Topic: **{meta.get('most_common_topic', 'N/A')}**")
        
        with col2:
            st.success(f"⏱️ Avg Response Time: **{meta.get('avg_response_time', 'N/A')} hours**")
            st.success(f"✅ Resolution Rate: **{meta.get('resolution_rate', 'N/A')}**")
    
    except Exception as e:
        st.error(f"❌ Error loading analytics: {str(e)}")
        st.info("💡 Try refreshing the page or check that backend is running")


# ==================== Main App ====================
def main():
    """Main app logic"""
    init_session_state()
    
    # Display notifications for logged-in users
    display_notifications()
    
    # Check if user is logged in
    if not st.session_state.user_id:
        show_login_page()
    else:
        # Show logout button in sidebar
        with st.sidebar:
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Role:** {st.session_state.user_role}")
            with col2:
                if st.button("🚪 Logout", use_container_width=True):
                    logout_user()
                    time.sleep(1)
                    st.rerun()
        
        # Show appropriate dashboard based on role
        if st.session_state.user_role == "student":
            show_student_dashboard()
        elif st.session_state.user_role == "teacher":
            show_teacher_dashboard()


if __name__ == "__main__":
    main()
