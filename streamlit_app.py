"""
Streamlit App - Health Companion (AI-Powered Health Recommendations)
Converts Django Health App to Streamlit for cloud deployment
"""

import streamlit as st
import json
import sqlite3
from datetime import datetime, timedelta
import hashlib
from pathlib import Path
import google.generativeai as genai

# Page configuration
st.set_page_config(
    page_title="Health Companion",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
    }
    .card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        border-left: 5px solid #2E86AB;
        margin: 10px 0;
    }
    .success-box {
        background: #d4edda;
        border-left: 5px solid #28a745;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .warning-box {
        background: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize SQLite Database
def init_db():
    conn = sqlite3.connect('health_app.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT UNIQUE, email TEXT UNIQUE, 
                  password TEXT, first_name TEXT, last_name TEXT, created_at TEXT)''')
    
    # Health profiles table
    c.execute('''CREATE TABLE IF NOT EXISTS health_profiles
                 (id INTEGER PRIMARY KEY, user_id INTEGER, condition_type TEXT, 
                  heart_stage TEXT, cancer_type TEXT, cancer_stage TEXT, 
                  current_symptoms TEXT, medication_list TEXT, blood_pressure TEXT, 
                  weight_kg REAL, height_cm REAL, allergies TEXT, created_at TEXT)''')
    
    # Questionnaire responses
    c.execute('''CREATE TABLE IF NOT EXISTS questionnaires
                 (id INTEGER PRIMARY KEY, user_id INTEGER, symptom_frequency TEXT, 
                  pain_location TEXT, pain_severity INTEGER, exercise_frequency TEXT, 
                  diet_adherence INTEGER, stress_level INTEGER, sleep_hours INTEGER, 
                  medication_adherence INTEGER, created_at TEXT)''')
    
    # AI responses
    c.execute('''CREATE TABLE IF NOT EXISTS ai_responses
                 (id INTEGER PRIMARY KEY, user_id INTEGER, recommendations TEXT, 
                  diet_plan TEXT, exercise_plan TEXT, precautions TEXT, created_at TEXT)''')
    
    # Sessions table
    c.execute('''CREATE TABLE IF NOT EXISTS sessions
                 (id INTEGER PRIMARY KEY, user_id INTEGER, session_token TEXT, 
                  expires_at TEXT)''')
    
    conn.commit()
    conn.close()

init_db()

# Utility functions
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_session(user_id):
    token = hashlib.sha256(f"{user_id}{datetime.now()}".encode()).hexdigest()
    conn = sqlite3.connect('health_app.db')
    c = conn.cursor()
    expires_at = (datetime.now() + timedelta(days=7)).isoformat()
    c.execute("INSERT INTO sessions (user_id, session_token, expires_at) VALUES (?, ?, ?)",
              (user_id, token, expires_at))
    conn.commit()
    conn.close()
    return token

def get_user_by_email(email):
    conn = sqlite3.connect('health_app.db')
    c = conn.cursor()
    c.execute("SELECT id, email, first_name, last_name FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()
    return user

def register_user(email, password, first_name, last_name):
    try:
        conn = sqlite3.connect('health_app.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (email, username, password, first_name, last_name, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                  (email, email, hash_password(password), first_name, last_name, datetime.now().isoformat()))
        conn.commit()
        user_id = c.lastrowid
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        return None

def authenticate_user(email, password):
    conn = sqlite3.connect('health_app.db')
    c = conn.cursor()
    c.execute("SELECT id, email, first_name, last_name FROM users WHERE email = ? AND password = ?",
              (email, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user

def get_ai_recommendation(health_profile, questionnaire_data):
    """Get AI recommendations using Google Gemini API"""
    try:
        if "GEMINI_API_KEY" not in st.secrets:
            return "⚠️ Please configure GEMINI_API_KEY in Streamlit Cloud Secrets"
        
        api_key = st.secrets["GEMINI_API_KEY"]
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = f"""
        You are a professional health advisor. Based on the following patient profile and questionnaire responses,
        provide personalized health recommendations:
        
        PATIENT PROFILE:
        - Condition Type: {health_profile.get('condition_type', 'N/A')}
        - Symptoms: {health_profile.get('current_symptoms', 'N/A')}
        - Weight: {health_profile.get('weight_kg', 'N/A')} kg
        - Height: {health_profile.get('height_cm', 'N/A')} cm
        - Blood Pressure: {health_profile.get('blood_pressure', 'N/A')}
        - Medications: {health_profile.get('medication_list', 'N/A')}
        - Allergies: {health_profile.get('allergies', 'N/A')}
        
        QUESTIONNAIRE RESPONSES:
        {json.dumps(questionnaire_data, indent=2)}
        
        Please provide:
        1. Health Assessment
        2. Personalized Diet Plan
        3. Exercise Recommendations
        4. Medical Precautions
        5. Lifestyle Modifications
        
        Format the response in clear sections with bullet points.
        """
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating recommendations: {str(e)}"

# ==================== MAIN APP ====================

# Session state initialization
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = 'home'

# Sidebar navigation
with st.sidebar:
    st.markdown("## 🏥 Health Companion")
    st.markdown("---")
    
    if st.session_state.user:
        st.success(f"Welcome, {st.session_state.user[2]}!")
        st.markdown("---")
        
        page = st.radio("Navigate", 
                       ["📊 Dashboard", "📋 Health Profile", "❓ Questionnaire", "💡 AI Recommendations", "🚪 Logout"],
                       key="nav_radio")
        
        if page == "🚪 Logout":
            st.session_state.user = None
            st.session_state.page = 'home'
            st.rerun()
        else:
            st.session_state.page = page
    else:
        page = st.radio("Navigate", 
                       ["🏠 Home", "🔐 Login", "📝 Register"],
                       key="nav_radio")
        st.session_state.page = page

# ==================== HOME PAGE ====================
if st.session_state.page == '🏠 Home' or st.session_state.page == 'home':
    st.markdown('<h1 class="main-header">🏥 Health Companion</h1>', unsafe_allow_html=True)
    st.markdown("### AI-Powered Health Recommendations for Heart & Cancer Patients")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="card">
        <h4>🤖 AI Analysis</h4>
        <p>Get personalized health recommendations powered by Google Gemini AI</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="card">
        <h4>📊 Health Tracking</h4>
        <p>Monitor your health profile and track your progress over time</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="card">
        <h4>💊 Medication Management</h4>
        <p>Keep track of medications and receive important health precautions</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.info("👈 **Get Started:** Click 'Login' or 'Register' in the sidebar to access your personalized health companion")

# ==================== REGISTRATION PAGE ====================
elif st.session_state.page == '📝 Register':
    st.title("📝 Create Your Account")
    
    with st.form("register_form"):
        first_name = st.text_input("First Name")
        last_name = st.text_input("Last Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        
        submit = st.form_submit_button("Register")
        
        if submit:
            if not all([first_name, last_name, email, password]):
                st.error("❌ Please fill in all fields")
            elif password != confirm_password:
                st.error("❌ Passwords do not match")
            elif len(password) < 6:
                st.error("❌ Password must be at least 6 characters")
            else:
                user_id = register_user(email, password, first_name, last_name)
                if user_id:
                    st.success("✅ Registration successful! Please log in.")
                    st.session_state.page = 'login'
                    st.rerun()
                else:
                    st.error("❌ Email already exists")

# ==================== LOGIN PAGE ====================
elif st.session_state.page == '🔐 Login':
    st.title("🔐 Login to Your Account")
    
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        
        if submit:
            user = authenticate_user(email, password)
            if user:
                st.session_state.user = user
                st.success(f"✅ Welcome back, {user[2]}!")
                st.rerun()
            else:
                st.error("❌ Invalid email or password")

# ==================== DASHBOARD ====================
elif st.session_state.page == '📊 Dashboard':
    st.title("📊 Your Health Dashboard")
    
    conn = sqlite3.connect('health_app.db')
    c = conn.cursor()
    
    # Get health profile
    c.execute("SELECT * FROM health_profiles WHERE user_id = ?", (st.session_state.user[0],))
    profile = c.fetchone()
    
    # Get latest AI response
    c.execute("SELECT recommendations FROM ai_responses WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", 
              (st.session_state.user[0],))
    ai_response = c.fetchone()
    
    conn.close()
    
    if profile:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Condition Type", profile[2].title() if profile[2] else "N/A")
        
        with col2:
            st.metric("BMI", f"{profile[9] / ((profile[10]/100)**2):.1f}" if profile[9] and profile[10] else "N/A")
        
        with col3:
            st.metric("Blood Pressure", profile[8] or "N/A")
        
        st.divider()
        
        if ai_response:
            st.subheader("💡 Latest AI Recommendations")
            st.markdown(ai_response[0])
        else:
            st.info("Complete the questionnaire to get AI recommendations")
    else:
        st.warning("⚠️ Please set up your health profile first")

# ==================== HEALTH PROFILE ====================
elif st.session_state.page == '📋 Health Profile':
    st.title("📋 Your Health Profile")
    
    with st.form("health_profile_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            condition = st.selectbox("Condition Type", ["heart", "cancer"])
        
        with col2:
            if condition == "heart":
                stage = st.selectbox("Heart Stage", 
                    ["Stage 1 - No Symptoms", "Stage 2 - Mild", "Stage 3 - Moderate", "Stage 4 - Severe"])
                subtype = st.text_input("Subtype (e.g., CAD, Heart Failure)")
            else:
                cancer_type = st.text_input("Cancer Type (e.g., Breast, Lung)")
                stage = st.selectbox("Cancer Stage", 
                    ["Stage 0 - In Situ", "Stage 1 - Early", "Stage 2 - Localized", "Stage 3 - Advanced", "Stage 4 - Metastatic"])
        
        symptoms = st.text_area("Current Symptoms")
        medications = st.text_area("Current Medications")
        allergies = st.text_area("Allergies")
        
        col3, col4 = st.columns(2)
        with col3:
            weight = st.number_input("Weight (kg)", min_value=0.0)
            height = st.number_input("Height (cm)", min_value=0.0)
        
        with col4:
            bp = st.text_input("Blood Pressure (e.g., 120/80)")
        
        submit = st.form_submit_button("Save Profile")
        
        if submit:
            conn = sqlite3.connect('health_app.db')
            c = conn.cursor()
            
            c.execute("""INSERT OR REPLACE INTO health_profiles 
                        (user_id, condition_type, heart_stage, cancer_type, cancer_stage, 
                         current_symptoms, medication_list, allergies, weight_kg, height_cm, blood_pressure, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                      (st.session_state.user[0], condition, stage if condition == "heart" else None,
                       cancer_type if condition == "cancer" else None, stage if condition == "cancer" else None,
                       symptoms, medications, allergies, weight, height, bp, datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            st.success("✅ Health profile saved successfully!")

# ==================== QUESTIONNAIRE ====================
elif st.session_state.page == '❓ Questionnaire':
    st.title("❓ Health Assessment Questionnaire")
    
    with st.form("questionnaire_form"):
        st.markdown("### Please answer the following questions about your health:")
        
        symptom_freq = st.select_slider("How frequently do you experience symptoms?", 
                                       ["Never", "Rarely", "Sometimes", "Often", "Very Often"])
        
        col1, col2 = st.columns(2)
        with col1:
            pain_severity = st.slider("Pain Severity (1-10)", 1, 10, 5)
        with col2:
            sleep_hours = st.slider("Average Sleep Hours per Night", 0, 12, 7)
        
        exercise_freq = st.select_slider("Exercise Frequency", 
                                        ["Never", "1-2 times/week", "3-4 times/week", "5-6 times/week", "Daily"])
        
        col3, col4 = st.columns(2)
        with col3:
            diet_adherence = st.slider("Diet Plan Adherence (%)", 0, 100, 50)
        with col4:
            stress_level = st.slider("Stress Level (1-10)", 1, 10, 5)
        
        medication_adherence = st.slider("Medication Adherence (%)", 0, 100, 90)
        
        additional_notes = st.text_area("Any additional health concerns?")
        
        submit = st.form_submit_button("Submit Questionnaire")
        
        if submit:
            conn = sqlite3.connect('health_app.db')
            c = conn.cursor()
            
            # Get health profile for AI recommendations
            c.execute("SELECT * FROM health_profiles WHERE user_id = ?", (st.session_state.user[0],))
            profile = c.fetchone()
            
            if profile:
                # Save questionnaire
                c.execute("""INSERT INTO questionnaires 
                            (user_id, symptom_frequency, pain_severity, exercise_frequency, 
                             diet_adherence, stress_level, sleep_hours, medication_adherence, created_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                          (st.session_state.user[0], symptom_freq, pain_severity, exercise_freq,
                           diet_adherence, stress_level, sleep_hours, medication_adherence, 
                           datetime.now().isoformat()))
                
                conn.commit()
                
                # Get AI recommendations
                health_profile = {
                    'condition_type': profile[2],
                    'current_symptoms': profile[6],
                    'weight_kg': profile[9],
                    'height_cm': profile[10],
                    'blood_pressure': profile[8],
                    'medication_list': profile[7],
                    'allergies': profile[11]
                }
                
                questionnaire_data = {
                    'symptom_frequency': symptom_freq,
                    'pain_severity': pain_severity,
                    'exercise_frequency': exercise_freq,
                    'diet_adherence': diet_adherence,
                    'stress_level': stress_level,
                    'sleep_hours': sleep_hours,
                    'medication_adherence': medication_adherence,
                    'additional_notes': additional_notes
                }
                
                with st.spinner("Analyzing your health data with AI..."):
                    recommendations = get_ai_recommendation(health_profile, questionnaire_data)
                
                # Save AI response
                c.execute("""INSERT INTO ai_responses (user_id, recommendations, created_at)
                            VALUES (?, ?, ?)""",
                          (st.session_state.user[0], recommendations, datetime.now().isoformat()))
                
                conn.commit()
                conn.close()
                
                st.success("✅ Questionnaire submitted successfully!")
                st.divider()
                st.subheader("💡 AI-Generated Health Recommendations:")
                st.markdown(recommendations)
            else:
                st.error("❌ Please complete your health profile first")
                conn.close()

# ==================== AI RECOMMENDATIONS ====================
elif st.session_state.page == '💡 AI Recommendations':
    st.title("💡 Your AI-Generated Recommendations")
    
    conn = sqlite3.connect('health_app.db')
    c = conn.cursor()
    
    c.execute("SELECT recommendations, created_at FROM ai_responses WHERE user_id = ? ORDER BY created_at DESC", 
              (st.session_state.user[0],))
    responses = c.fetchall()
    conn.close()
    
    if responses:
        for idx, (recommendation, created_at) in enumerate(responses, 1):
            with st.expander(f"📋 Report #{idx} - {created_at}"):
                st.markdown(recommendation)
    else:
        st.info("No recommendations yet. Please complete the questionnaire to get personalized AI recommendations.")
