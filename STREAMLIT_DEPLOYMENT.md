# Streamlit Cloud Deployment Guide

## 🚀 Quick Start for Streamlit Cloud

This application has been converted from Django to Streamlit for easy deployment on **Streamlit Cloud**.

### Main File Path
```
streamlit_app.py
```

## 📋 Prerequisites

Before deploying, you need:

1. **GitHub Account** - To host your code
2. **Streamlit Cloud Account** - Free at https://streamlit.io/cloud
3. **Google Gemini API Key** - From https://makersuite.google.com/app/apikey

## 📝 Deployment Steps

### Step 1: Prepare Your Repository
```bash
# Make sure you have Git installed
git init
git add .
git commit -m "Convert Django app to Streamlit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/apphospital.git
git push -u origin main
```

### Step 2: Set Up Google Gemini API
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy your API key
4. You'll add this to Streamlit Cloud secrets in next step

### Step 3: Deploy to Streamlit Cloud
1. Go to https://streamlit.io/cloud
2. Click "New app"
3. Connect your GitHub repository
4. Select the branch: `main`
5. Set main file path: `streamlit_app.py`
6. Click "Deploy"

### Step 4: Add Secrets (API Key)
After deployment:
1. Click on your app's menu (top right)
2. Go to "Settings" → "Secrets"
3. Add your Google Gemini API key:
   ```
   GEMINI_API_KEY = "your-api-key-from-step-2"
   ```
4. Save - your app will automatically redeploy

## ✅ Features

- ✅ User Registration & Login
- ✅ Health Profile Management
- ✅ Interactive Questionnaire
- ✅ AI-Powered Recommendations (Google Gemini)
- ✅ Health Dashboard
- ✅ Responsive Design
- ✅ SQLite Database (auto-created)

## 🔄 Local Testing (Before Deployment)

To test locally:

```bash
# Install dependencies
pip install -r requirements_streamlit.txt

# Create .streamlit/secrets.toml with your API key
# [Windows]
mkdir .streamlit
# Add GEMINI_API_KEY to .streamlit/secrets.toml

# Run the app
streamlit run streamlit_app.py
```

Your app will open at: `http://localhost:8501`

## 📊 Database

The app uses SQLite which automatically creates `health_app.db` on first run:
- **Users**: Registration and login
- **Health Profiles**: Patient health information
- **Questionnaires**: Health assessment responses
- **AI Responses**: Generated recommendations
- **Sessions**: User session management

## 🔐 Security Notes

- Passwords are hashed before storage
- Secrets are managed securely by Streamlit Cloud
- Never commit `.streamlit/secrets.toml` to GitHub
- Add to `.gitignore`: `health_app.db`, `.streamlit/secrets.toml`

## 📞 Troubleshooting

### "ModuleNotFoundError: No module named 'google'"
- Ensure `requirements_streamlit.txt` is in root directory
- Streamlit Cloud automatically installs packages listed there

### "GEMINI_API_KEY not found"
- Go to your app Settings → Secrets
- Add the API key exactly as shown above
- Save and wait for redeploy (1-2 minutes)

### App crashes on questionnaire
- Check your Gemini API quota at https://makersuite.google.com
- Ensure API key is valid and enabled
- Check app logs in Streamlit Cloud dashboard

## 📈 Scaling

For production:
- Use PostgreSQL instead of SQLite
- Add environment-specific configurations
- Implement rate limiting for API calls
- Add monitoring and logging

## 🎯 Next Steps

1. Deploy to Streamlit Cloud
2. Test all features
3. Share your app URL with users
4. Monitor usage in Streamlit Cloud dashboard
5. Iterate based on user feedback

## 📚 Resources

- Streamlit Docs: https://docs.streamlit.io
- Google Gemini API: https://ai.google.dev
- Streamlit Cloud: https://streamlit.io/cloud
