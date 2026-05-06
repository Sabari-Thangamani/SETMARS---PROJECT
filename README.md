# 🚑 Smart Emergency Traffic Management and Ambulance Priority System

## 📋 Project Overview
A beginner-friendly Flask-based web application that uses Machine Learning to optimize traffic signals for ambulance priority during emergencies.

## 🎯 Features (Upcoming Modules)
- ✅ User Authentication with Password Hashing
- ✅ Traffic Data Submission Dashboard
- ✅ Machine Learning Predictions (Decision Tree)
- ✅ Database Storage (SQLite)
- ✅ API for Hardware Integration

## 📁 Project Structure
```
SetMars Final/
│
├── app.py                 # Main Flask application
├── models.py              # Database models (SQLAlchemy)
├── ml_model.py            # ML model training and prediction
├── requirements.txt       # Python dependencies
├── database.db            # SQLite database (auto-generated)
├── model.pkl              # Trained ML model (will be generated)
│
├── templates/             # HTML templates
│   ├── login.html         # Login page
│   └── dashboard.html     # Main dashboard
│
└── static/                # Static files (CSS, JS, images)
    └── style.css          # Main stylesheet
```

## 🚀 Module 1 - COMPLETED ✅
- [x] Project structure created
- [x] Flask app initialized with SQLAlchemy
- [x] Database models defined (User, TripData)
- [x] Basic routes set up
- [x] HTML templates created
- [x] Professional CSS styling

## 📦 Installation (Next Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

### Step 3: Access the Application
Open browser and go to: `http://127.0.0.1:5000`

## 🔧 Technology Stack
- **Backend**: Python 3.x, Flask
- **Database**: SQLite with SQLAlchemy ORM
- **Machine Learning**: scikit-learn (Decision Tree)
- **Frontend**: HTML5, CSS3
- **Auth**: Werkzeug password hashing

## 📊 Database Schema

### User Table
- id (Primary Key)
- username (Unique)
- email (Unique)
- password_hash
- created_at

### TripData Table
- id (Primary Key)
- user_id (Foreign Key)
- traffic_density (1-10)
- distance_km
- time_of_day
- weather_condition
- emergency_level
- predicted_green_time
- created_at

## 🎓 Academic Use
This project is designed for academic demonstration purposes - beginner-friendly, well-commented, and easy to understand.

## 📝 Next Modules
- **Module 2**: User Authentication & Registration
- **Module 3**: Machine Learning Model Training
- **Module 4**: Dashboard Functionality & Data Storage
- **Module 5**: API Integration for Hardware

## 👨‍💻 Developer Notes
- Keep code simple and well-commented
- No external APIs used (fully local)
- No JWT or complex authentication
- Suitable for student-level projects

---
**Project Status**: Module 1 Complete ✅ | Ready for Module 2
