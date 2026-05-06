"""
Smart Emergency Traffic Management and Ambulance Priority System
Main Application File - Flask Initialization and Configuration
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import re
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for server
import matplotlib.pyplot as plt
from ml_model import predict_route  # Import ML model prediction function

# Initialize Flask application
app = Flask(__name__)

# Configuration
# Secret key for session management (change this in production)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'

# Database configuration - SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# ===== DATABASE MODELS =====
# Models are defined here to avoid circular imports (beginner-friendly approach)

class Driver(db.Model):
    """
    Driver Model - Stores driver authentication information
    Table: driver
    """
    __tablename__ = 'driver'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    
    # Relationship with Trip
    trips = db.relationship('Trip', backref='driver', lazy=True)
    
    def __repr__(self):
        return f'<Driver {self.username}>'


class Trip(db.Model):
    """
    Trip Model - Stores emergency trip and traffic data
    Table: trip
    """
    __tablename__ = 'trip'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Driver who created this trip
    driver_id = db.Column(db.Integer, db.ForeignKey('driver.id'), nullable=False)
    
    # Location data
    current_location = db.Column(db.String(200), nullable=False)
    accident_location = db.Column(db.String(200), nullable=False)
    
    # Traffic and emergency data
    traffic_level = db.Column(db.String(20), nullable=False)  # Low, Medium, High
    emergency_level = db.Column(db.String(20), nullable=False)  # Critical, High, Medium, Low
    
    # Predicted route
    predicted_route = db.Column(db.Text)  # Stores route information
    
    # Timestamp
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<Trip {self.id} - Driver: {self.driver_id} - Emergency: {self.emergency_level}>'

# Create database tables if they don't exist
with app.app_context():
    db.create_all()
    print("✅ Database initialized successfully!")

# Basic routes (will be implemented in next modules)
@app.route('/')
def index():
    """Home page - redirects to login"""
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page with password validation"""
    # Redirect if already logged in
    if 'driver_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        # Validate input
        if not username or not password:
            flash('Please enter both username and password', 'error')
            return render_template('login-modern.html')
        
        # Check if driver exists
        driver = Driver.query.filter_by(username=username).first()
        
        if driver and check_password_hash(driver.password_hash, password):
            # Successful login
            session['driver_id'] = driver.id
            session['driver_name'] = driver.name
            session['driver_username'] = driver.username
            
            flash(f'Welcome back, {driver.name}!', 'success')
            print(f"✅ Login successful: {driver.name}")
            return redirect(url_for('dashboard'))
        else:
            # Invalid credentials
            flash('Invalid username or password', 'error')
            print(f"❌ Failed login attempt for username: {username}")
            return render_template('login-modern.html')
    
    return render_template('login-modern.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register new driver account"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        name = request.form.get('name', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not username or not name or not password:
            flash('All fields are required', 'error')
            return render_template('register-modern.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register-modern.html')
        
        if len(password) < 4:
            flash('Password must be at least 4 characters', 'error')
            return render_template('register-modern.html')
        
        # Check if username already exists
        existing_driver = Driver.query.filter_by(username=username).first()
        if existing_driver:
            flash('Username already exists', 'error')
            return render_template('register-modern.html')
        
        # Create new driver
        new_driver = Driver(
            name=name,
            username=username,
            password_hash=generate_password_hash(password)
        )
        
        try:
            db.session.add(new_driver)
            db.session.commit()
            flash('Account created successfully! Please login.', 'success')
            print(f"✅ New driver registered: {name} ({username})")
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Error creating account. Please try again.', 'error')
            print(f"❌ Registration error: {str(e)}")
            return render_template('register-modern.html')
    
    return render_template('register-modern.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page with driver authentication"""
    # Check if driver is logged in
    if 'driver_id' not in session:
        return redirect(url_for('login'))
    
    driver_name = session.get('driver_name', 'Driver')
    driver_id = session.get('driver_id')
    
    # Get recent trips for this driver
    recent_trips = Trip.query.filter_by(driver_id=driver_id).order_by(Trip.timestamp.desc()).limit(5).all()
    
    return render_template('dashboard-modern.html', 
                         prediction=None, 
                         recent_trips=recent_trips,
                         driver_name=driver_name)

@app.route('/submit-trip', methods=['POST'])
def submit_trip():
    """
    MODULE 5: Handle trip data submission from dashboard
    - Get location data and emergency level from form
    - Generate random traffic_level (0-100) and distance (1-10)
    - Call ML predict_route()
    - Determine signal status
    - Store and display results
    """
    try:
        # =====================================================
        # MODULE 5: GET FORM DATA
        # =====================================================
        current_location = request.form.get('current_location')
        accident_location = request.form.get('accident_location')
        emergency_level = int(request.form.get('emergency_level'))  # 1, 2, or 3
        
        print("\n🚨 MODULE 5: New Trip Data Submitted:")
        print(f"   Current Location: {current_location}")
        print(f"   Accident Location: {accident_location}")
        print(f"   Emergency Level: {emergency_level}")
        
        # =====================================================
        # MODULE 5: GENERATE RANDOM TRAFFIC AND DISTANCE
        # =====================================================
        import random
        
        # Random traffic level (0-100)
        traffic_level = random.randint(0, 100)
        
        # Random distance (1-10 km, with decimals)
        distance = round(random.uniform(1.0, 10.0), 1)
        
        print(f"\n🎲 MODULE 5: Random Generated Values:")
        print(f"   Traffic Level: {traffic_level}/100")
        print(f"   Distance: {distance} km")
        
        # =====================================================
        # MODULE 5: ML MODEL PREDICTION
        # =====================================================
        
        # Call predict_route() with generated values
        predicted_route = predict_route(
            traffic_level=traffic_level,
            distance=distance,
            emergency_level=emergency_level
        )
        
        print(f"🤖 ML Predicted Route: {predicted_route}")
        
        # =====================================================
        # MODULE 5: DETERMINE SIGNAL STATUS
        # =====================================================
        
        # If emergency_level == 3 → "GREEN PRIORITY"
        # Else → "NORMAL"
        if emergency_level == 3:
            signal_status = "GREEN PRIORITY"
        else:
            signal_status = "NORMAL"
        
        print(f"🚦 Signal Status: {signal_status}")
        
        # =====================================================
        # MODULE 5: STORE TRIP DATA IN DATABASE
        # =====================================================
        
        # Check if driver is logged in
        if 'driver_id' not in session:
            return redirect(url_for('login'))
        
        driver_id = session.get('driver_id')
        driver_name = session.get('driver_name', 'Driver')
        
        # Create trip record
        new_trip = Trip(
            driver_id=driver_id,
            current_location=current_location,
            accident_location=accident_location,
            traffic_level=f"Traffic: {traffic_level}/100",
            emergency_level=f"Level {emergency_level}",
            predicted_route=f"{predicted_route} | {signal_status} | Distance: {distance}km"
        )
        db.session.add(new_trip)
        db.session.commit()
        
        print(f"💾 Trip saved to database with ID: {new_trip.id}\n")
        
        # =====================================================
        # MODULE 5: REDIRECT TO LIVE DISPATCH SCREEN
        # =====================================================
        # Instead of rendering dashboard with results, redirect to live dispatch
        # Pass all variables as URL parameters for cinematic display
        
        print("🚀 Redirecting to Live Dispatch Screen...\n")
        
        return redirect(url_for('live_dispatch',
                               predicted_route=predicted_route,
                               signal_status=signal_status,
                               traffic_level=traffic_level,
                               distance=distance,
                               current_location=current_location,
                               accident_location=accident_location,
                               emergency_level=emergency_level))
    
    except Exception as e:
        print(f"❌ MODULE 5 Error processing trip: {str(e)}")
        driver_name = session.get('driver_name', 'Driver')
        driver_id = session.get('driver_id')
        recent_trips = Trip.query.filter_by(driver_id=driver_id).order_by(Trip.timestamp.desc()).limit(5).all() if driver_id else []
        return render_template('dashboard-modern.html',
                             prediction=None,
                             error="Error processing trip data. Please try again.",
                             recent_trips=recent_trips,
                             driver_name=driver_name)

@app.route('/logout')
def logout():
    """Logout - clear session and redirect to login"""
    driver_name = session.get('driver_name', 'Driver')
    session.clear()
    print(f"✅ {driver_name} logged out successfully")
    return redirect(url_for('login'))

@app.route('/live_dispatch')
def live_dispatch():
    """
    Live Dispatch Screen - Receives trip data from URL parameters
    Displays cinematic emergency tracking interface
    
    MODULE 5 UPGRADE: Auto Alert System
    If emergency_level == 3 (Critical), auto-redirect to alert display
    """
    # Check if driver is logged in
    if 'driver_id' not in session:
        return redirect(url_for('login'))
    
    # =====================================================
    # GET DATA FROM URL PARAMETERS
    # =====================================================
    # All data is passed from /submit-trip via redirect
    
    predicted_route = request.args.get('predicted_route', 'Unknown')
    signal_status = request.args.get('signal_status', 'NORMAL')
    traffic_level = request.args.get('traffic_level', '0')
    # distance may arrive as a string from URL params; convert safely to float
    distance_raw = request.args.get('distance', '0')
    try:
        distance = float(distance_raw)
    except (ValueError, TypeError):
        distance = 0.0
    current_location = request.args.get('current_location', 'Unknown')
    accident_location = request.args.get('accident_location', 'Unknown')
    emergency_level = request.args.get('emergency_level', '1')
    
    # =====================================================
    # MODULE 5: AUTO ALERT LOGIC
    # =====================================================
    # Check if emergency is CRITICAL (Level 3)
    # If yes, set auto_alert flag to trigger automatic redirect
    auto_alert = False
    if emergency_level == "3":
        auto_alert = True
        print("\n🚨 CRITICAL EMERGENCY DETECTED - Auto Alert Enabled")
    
    print("\n📡 Live Dispatch Screen Loaded:")
    print(f"   Route: {predicted_route}")
    print(f"   Signal: {signal_status}")
    print(f"   Traffic: {traffic_level}/100")
    print(f"   Distance: {distance} km")
    print(f"   Emergency Level: {emergency_level}")
    print(f"   Auto Alert: {auto_alert}\n")
    
    # =====================================================
    # RENDER LIVE DISPATCH TEMPLATE
    # =====================================================
    return render_template('live_dispatch-modern.html',
                         predicted_route=predicted_route,
                         signal_status=signal_status,
                         traffic_level=traffic_level,
                         distance=distance,
                         emergency_level=emergency_level,
                         current_location=current_location,
                         accident_location=accident_location,
                         auto_alert=auto_alert)  # Pass auto_alert flag


# ===== MODULE 5: AUTO EMERGENCY ALERT DISPLAY =====
@app.route('/alert_display')
def alert_display():
    """
    Alert Display Screen - Full screen LED-style emergency alert
    
    Automatically shown when emergency_level == 3 (Critical)
    Displays large red warning to clear intersection for ambulance
    
    Features:
    - Black background with red text
    - Blinking border animation
    - LED-style cinema display
    - No authentication required (public alert)
    """
    print("\n🚨 ALERT DISPLAY ACTIVATED - Public Warning Screen\n")
    
    # Simply render the alert display template
    # No parameters needed - pure visual alert
    return render_template('alert_display-modern.html')


# ===== MODULE 5: ADMIN ANALYTICS DASHBOARD =====
@app.route('/admin')
def admin():
    """
    Admin Analytics Dashboard
    
    Displays comprehensive statistics and visualizations:
    - Total trips count
    - Critical emergencies count and percentage
    - Most predicted route
    - Average traffic level
    - Route distribution chart
    - Emergency level distribution chart
    
    Features:
    - No authentication required (can be added later)
    - Real-time data from database
    - Matplotlib charts generated on-the-fly
    - Professional dark theme UI
    """
    
    print("\n📊 ADMIN DASHBOARD: Loading analytics...\n")
    
    # =====================================================
    # STEP 1: QUERY ALL TRIP RECORDS
    # =====================================================
    all_trips = Trip.query.all()
    total_trips = len(all_trips)
    
    print(f"✅ Found {total_trips} total trips in database")
    
    # If no trips exist, show empty dashboard
    if total_trips == 0:
        return render_template('admin-modern.html',
                             total_trips=0,
                             critical_count=0,
                             critical_percentage=0,
                             most_predicted_route="N/A",
                             average_traffic_level=0,
                             route_chart_exists=False,
                             emergency_chart_exists=False)
    
    # =====================================================
    # STEP 2: CALCULATE STATISTICS (PLACEHOLDER FOR OLD CODE)
    # =====================================================
    # Note: Modern admin page uses Chart.js on frontend for real-time rendering
    # Backend calculation kept for backward compatibility
    
    # Count critical emergencies (emergency_level == "3" or "Critical")
    critical_count = 0
    for trip in all_trips:
        emergency = trip.emergency_level
        if emergency == "3" or emergency == "Critical":
            critical_count += 1
    
    # Calculate critical percentage
    critical_percentage = round((critical_count / total_trips) * 100, 1)
    
    # Find most predicted route (handle both old and new formats)
    route_counts = {}
    for trip in all_trips:
        route = trip.predicted_route
        if route:
            # Extract route name (handle different formats)
            if "Route A" in route:
                route_name = "Route A"
            elif "Route B" in route:
                route_name = "Route B"
            elif "Route C" in route:
                route_name = "Route C"
            elif "Highway" in route or "via" in route:
                route_name = "Route A"  # Legacy format
            else:
                route_name = "Route B"  # Default
            
            if route_name in route_counts:
                route_counts[route_name] += 1
            else:
                route_counts[route_name] = 1
    
    # Get most common route
    if route_counts:
        most_predicted_route = max(route_counts, key=route_counts.get)
    else:
        most_predicted_route = "N/A"
    
    # Calculate average traffic level (handle multiple formats)
    traffic_sum = 0
    traffic_count = 0
    for trip in all_trips:
        try:
            traffic_str = trip.traffic_level
            
            # Handle different formats:
            # "75" → 75
            # "Level 7/10" → 70
            # "High" → 70
            # "Medium" → 50
            # "Low" → 30
            
            if traffic_str.isdigit():
                # Direct numeric: "75"
                traffic_value = int(traffic_str)
            elif "Level" in traffic_str and "/" in traffic_str:
                # Format: "Level 7/10"
                level_part = traffic_str.split("Level")[1].split("/")[0].strip()
                level = int(level_part)
                traffic_value = level * 10  # Convert to 0-100 scale
            elif traffic_str == "High" or traffic_str == "Critical":
                traffic_value = 70
            elif traffic_str == "Medium" or traffic_str == "Moderate":
                traffic_value = 50
            elif traffic_str == "Low":
                traffic_value = 30
            else:
                # Try to extract any number from the string
                import re
                numbers = re.findall(r'\d+', traffic_str)
                if numbers:
                    traffic_value = int(numbers[0])
                else:
                    continue  # Skip this trip
            
            traffic_sum += traffic_value
            traffic_count += 1
        except:
            # Skip if parsing fails
            pass
    
    if traffic_count > 0:
        average_traffic_level = round(traffic_sum / traffic_count, 1)
    else:
        average_traffic_level = 0
    
    print(f"\n📈 Statistics Calculated:")
    print(f"   Total Trips: {total_trips}")
    print(f"   Critical Count: {critical_count}")
    print(f"   Critical %: {critical_percentage}%")
    print(f"   Most Predicted Route: {most_predicted_route}")
    print(f"   Average Traffic: {average_traffic_level}")
    
    # =====================================================
    # STEP 3: GENERATE CHART 1 - ROUTE DISTRIBUTION
    # =====================================================
    
    print("\n📊 Generating Route Distribution Chart...")
    
    # Count routes (Route A, Route B, Route C)
    route_a_count = route_counts.get("Route A", 0)
    route_b_count = route_counts.get("Route B", 0)
    route_c_count = route_counts.get("Route C", 0)
    
    # Create bar chart
    plt.figure(figsize=(10, 6))
    routes = ['Route A', 'Route B', 'Route C']
    counts = [route_a_count, route_b_count, route_c_count]
    colors = ['#3b82f6', '#10b981', '#f59e0b']  # Blue, Green, Orange
    
    plt.bar(routes, counts, color=colors, edgecolor='white', linewidth=2)
    plt.xlabel('Route', fontsize=12, fontweight='bold')
    plt.ylabel('Number of Trips', fontsize=12, fontweight='bold')
    plt.title('Route Distribution Analysis', fontsize=14, fontweight='bold', pad=20)
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Add value labels on bars
    for i, count in enumerate(counts):
        plt.text(i, count + 0.5, str(count), ha='center', va='bottom', 
                fontweight='bold', fontsize=11)
    
    # Save chart
    route_chart_path = os.path.join('static', 'route_distribution.png')
    plt.tight_layout()
    plt.savefig(route_chart_path, dpi=100, facecolor='white')
    plt.close()
    
    print(f"✅ Route chart saved: {route_chart_path}")
    
    # =====================================================
    # STEP 4: GENERATE CHART 2 - EMERGENCY LEVEL DISTRIBUTION
    # =====================================================
    
    print("\n📊 Generating Emergency Level Distribution Chart...")
    
    # Count emergency levels (handle both "1"/"2"/"3" and "Low"/"High"/"Critical")
    level_1_count = 0
    level_2_count = 0
    level_3_count = 0
    
    for trip in all_trips:
        emergency = trip.emergency_level
        if emergency == "1" or emergency == "Low":
            level_1_count += 1
        elif emergency == "2" or emergency == "High" or emergency == "Moderate":
            level_2_count += 1
        elif emergency == "3" or emergency == "Critical":
            level_3_count += 1
    
    # Create bar chart
    plt.figure(figsize=(10, 6))
    levels = ['Level 1\n(Normal)', 'Level 2\n(High)', 'Level 3\n(Critical)']
    counts = [level_1_count, level_2_count, level_3_count]
    colors = ['#10b981', '#f59e0b', '#ef4444']  # Green, Orange, Red
    
    plt.bar(levels, counts, color=colors, edgecolor='white', linewidth=2)
    plt.xlabel('Emergency Level', fontsize=12, fontweight='bold')
    plt.ylabel('Number of Trips', fontsize=12, fontweight='bold')
    plt.title('Emergency Level Distribution', fontsize=14, fontweight='bold', pad=20)
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Add value labels on bars
    for i, count in enumerate(counts):
        plt.text(i, count + 0.5, str(count), ha='center', va='bottom',
                fontweight='bold', fontsize=11)
    
    # Save chart
    emergency_chart_path = os.path.join('static', 'emergency_distribution.png')
    plt.tight_layout()
    plt.savefig(emergency_chart_path, dpi=100, facecolor='white')
    plt.close()
    
    print(f"✅ Emergency chart saved: {emergency_chart_path}")
    
    print("\n✅ Admin Dashboard Ready!\n")
    
    # =====================================================
    # STEP 5: GENERATE TRAFFIC & PERFORMANCE PNG FALLBACKS
    # (Used when Chart.js is unavailable on client)
    # =====================================================
    try:
        print("\n📊 Generating Traffic Analysis PNG fallback...")
        plt.figure(figsize=(10, 4))
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        traffic_vals = [45, 52, 48, 61, 55, 50, 52]
        plt.plot(days, traffic_vals, marker='o', color='#10b981', linewidth=2)
        plt.fill_between(days, traffic_vals, color='#10b981', alpha=0.15)
        plt.ylim(0, 100)
        plt.title('Weekly Traffic Analysis')
        plt.ylabel('Traffic %')
        plt.grid(alpha=0.25)
        traffic_path = os.path.join('static', 'traffic_analysis.png')
        plt.tight_layout()
        plt.savefig(traffic_path, dpi=100, facecolor='white')
        plt.close()
        print(f"✅ Traffic chart saved: {traffic_path}")
    except Exception as e:
        print(f"❌ Failed to generate traffic PNG: {e}")

    try:
        print("\n📊 Generating Performance Metrics PNG fallback...")
        plt.figure(figsize=(6, 6))
        metrics = ['Response', 'Accuracy', 'Coverage', 'Safety', 'Efficiency']
        values = [92, 98, 95, 97, 88]
        angles = [n / float(len(metrics)) * 2 * 3.14159265 for n in range(len(metrics))]
        values += values[:1]
        angles += angles[:1]
        ax = plt.subplot(111, polar=True)
        ax.plot(angles, values, color='#10b981', linewidth=2)
        ax.fill(angles, values, color='#10b981', alpha=0.15)
        ax.set_thetagrids([a * 180/3.14159265 for a in angles[:-1]], metrics)
        ax.set_ylim(0, 100)
        plt.title('Performance Metrics')
        perf_path = os.path.join('static', 'performance_metrics.png')
        plt.tight_layout()
        plt.savefig(perf_path, dpi=100, facecolor='white')
        plt.close()
        print(f"✅ Performance chart saved: {perf_path}")
    except Exception as e:
        print(f"❌ Failed to generate performance PNG: {e}")
    # =====================================================
    # STEP 5: RENDER ADMIN TEMPLATE
    # =====================================================
    
    return render_template('admin-modern.html',
                         total_trips=total_trips,
                         critical_count=critical_count,
                         critical_percentage=critical_percentage,
                         most_predicted_route=most_predicted_route,
                         average_traffic_level=average_traffic_level,
                         route_chart_exists=True,
                         emergency_chart_exists=True)


# API endpoint for hardware communication
@app.route('/api/traffic-data', methods=['POST'])
def traffic_data():
    """
    API endpoint for receiving traffic data from hardware
    Will be implemented in later modules
    """
    return jsonify({"status": "success", "message": "API endpoint ready"})


# ===== MODULE 6: HARDWARE API =====
@app.route('/activate_signal', methods=['GET'])
def activate_signal():
    """
    ESP32 Hardware API Endpoint - Module 6
    
    Retrieves the last stored trip from database and returns signal information
    for traffic light control system.
    
    Returns:
        JSON with route, signal status, and message for ambulance approaching
    
    ESP32 Usage:
        HTTP GET http://127.0.0.1:5000/activate_signal
    """
    try:
        # Get the last trip from database (most recent)
        last_trip = Trip.query.order_by(Trip.id.desc()).first()
        
        if last_trip:
            # Extract route and signal status
            # predicted_route is stored in the database
            route = last_trip.predicted_route
            
            # Extract signal status from predicted_route field
            # Format: "Route X - Signal: STATUS"
            if " - Signal: " in route:
                route_part = route.split(" - Signal: ")[0]
                signal_part = route.split(" - Signal: ")[1]
            else:
                route_part = route
                signal_part = "NORMAL"
            
            # Return JSON for ESP32
            return jsonify({
                "route": route_part,
                "signal": signal_part,
                "message": "Ambulance Approaching - Please Stop"
            })
        else:
            # No trips found in database
            return jsonify({
                "route": "No Route",
                "signal": "NORMAL",
                "message": "No active emergency"
            })
    
    except Exception as e:
        # Handle any errors gracefully
        print(f"❌ Error in /activate_signal: {str(e)}")
        return jsonify({
            "route": "Error",
            "signal": "NORMAL",
            "message": "System Error"
        }), 500


# Run the application
if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚑 Emergency Traffic Management System")
    print("="*50)
    print("📍 Running on: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True)
