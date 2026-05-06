"""
MODULE 6 TEST SUITE - Hardware API Testing
Tests the /activate_signal endpoint for ESP32 integration
"""

import sys
import os
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

print("\n" + "="*60)
print("🔧 MODULE 6 TEST SUITE - Hardware API")
print("="*60)


# ===== TEST 1: Import Required Modules =====
print("\n📦 Test 1: Importing modules...")
try:
    from app import app, db, Trip, Driver
    print("✅ Test 1 PASSED: All modules imported successfully")
except Exception as e:
    print(f"❌ Test 1 FAILED: {str(e)}")
    sys.exit(1)


# ===== TEST 2: Check Route Exists =====
print("\n🛣️  Test 2: Checking /activate_signal route exists...")
try:
    with app.app_context():
        rules = [rule.rule for rule in app.url_map.iter_rules()]
        if '/activate_signal' in rules:
            print("✅ Test 2 PASSED: /activate_signal route found")
        else:
            print("❌ Test 2 FAILED: /activate_signal route not found")
            print(f"Available routes: {rules}")
            sys.exit(1)
except Exception as e:
    print(f"❌ Test 2 FAILED: {str(e)}")
    sys.exit(1)


# ===== TEST 3: Test API with Test Client (No Trips) =====
print("\n🧪 Test 3: Testing API response with no trips...")
try:
    with app.test_client() as client:
        response = client.get('/activate_signal')
        data = response.get_json()
        
        if response.status_code == 200:
            print(f"   Status Code: {response.status_code} ✅")
            print(f"   Response: {data}")
            
            if 'route' in data and 'signal' in data and 'message' in data:
                print("✅ Test 3 PASSED: API returns correct JSON structure")
            else:
                print("❌ Test 3 FAILED: Missing required fields in JSON")
                sys.exit(1)
        else:
            print(f"❌ Test 3 FAILED: Status code {response.status_code}")
            sys.exit(1)
except Exception as e:
    print(f"❌ Test 3 FAILED: {str(e)}")
    sys.exit(1)


# ===== TEST 4: Create Sample Trip and Test API =====
print("\n🚑 Test 4: Testing API with sample trip data...")
try:
    with app.app_context():
        # Create a test trip
        test_trip = Trip(
            driver_id=1,
            current_location="Test Location",
            accident_location="Test Hospital",
            traffic_level="75",
            emergency_level="3",
            predicted_route="Route A - Signal: GREEN PRIORITY",
            timestamp=datetime.now()
        )
        
        db.session.add(test_trip)
        db.session.commit()
        print(f"   Created test trip ID: {test_trip.id}")
        
        # Now test the API
        with app.test_client() as client:
            response = client.get('/activate_signal')
            data = response.get_json()
            
            print(f"   API Response: {data}")
            
            # Verify response
            if data['route'] == "Route A":
                print("   ✅ Route: Route A")
            else:
                print(f"   ❌ Route mismatch: {data['route']}")
                
            if data['signal'] == "GREEN PRIORITY":
                print("   ✅ Signal: GREEN PRIORITY")
            else:
                print(f"   ❌ Signal mismatch: {data['signal']}")
                
            if data['message'] == "Ambulance Approaching - Please Stop":
                print("   ✅ Message correct")
            else:
                print(f"   ❌ Message mismatch: {data['message']}")
            
            if (data['route'] == "Route A" and 
                data['signal'] == "GREEN PRIORITY" and 
                data['message'] == "Ambulance Approaching - Please Stop"):
                print("✅ Test 4 PASSED: API returns correct trip data")
            else:
                print("❌ Test 4 FAILED: Incorrect data returned")
                sys.exit(1)
        
        # Clean up test trip
        db.session.delete(test_trip)
        db.session.commit()
        
except Exception as e:
    print(f"❌ Test 4 FAILED: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)


# ===== TEST 5: Test Multiple Trip Priority =====
print("\n🔄 Test 5: Testing API returns most recent trip...")
try:
    with app.app_context():
        from datetime import datetime
        
        # Create two test trips
        trip1 = Trip(
            driver_id=1,
            current_location="Location 1",
            accident_location="Hospital 1",
            traffic_level="50",
            emergency_level="1",
            predicted_route="Route B - Signal: NORMAL",
            timestamp=datetime.now()
        )
        
        trip2 = Trip(
            driver_id=1,
            current_location="Location 2",
            accident_location="Hospital 2",
            traffic_level="85",
            emergency_level="3",
            predicted_route="Route A - Signal: GREEN PRIORITY",
            timestamp=datetime.now()
        )
        
        db.session.add(trip1)
        db.session.commit()
        print(f"   Created trip 1 ID: {trip1.id}")
        
        db.session.add(trip2)
        db.session.commit()
        print(f"   Created trip 2 ID: {trip2.id}")
        
        # API should return trip2 (most recent)
        with app.test_client() as client:
            response = client.get('/activate_signal')
            data = response.get_json()
            
            print(f"   API Response: {data}")
            
            if data['route'] == "Route A" and data['signal'] == "GREEN PRIORITY":
                print("✅ Test 5 PASSED: API returns most recent trip")
            else:
                print(f"❌ Test 5 FAILED: Expected Route A/GREEN PRIORITY, got {data['route']}/{data['signal']}")
                sys.exit(1)
        
        # Clean up
        db.session.delete(trip1)
        db.session.delete(trip2)
        db.session.commit()
        
except Exception as e:
    print(f"❌ Test 5 FAILED: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)


# ===== TEST 6: ESP32 URL Format Test =====
print("\n📡 Test 6: Testing ESP32 compatible URL format...")
try:
    # Simulate ESP32 HTTP GET request
    print("   ESP32 Command: GET http://127.0.0.1:5000/activate_signal")
    
    with app.test_client() as client:
        response = client.get('/activate_signal')
        
        if response.status_code == 200:
            print("   ✅ HTTP 200 OK")
            
            # Check if response is valid JSON
            try:
                data = response.get_json()
                print(f"   ✅ Valid JSON: {data}")
                print("✅ Test 6 PASSED: ESP32 compatible endpoint")
            except:
                print("   ❌ Invalid JSON response")
                sys.exit(1)
        else:
            print(f"   ❌ HTTP {response.status_code}")
            sys.exit(1)
            
except Exception as e:
    print(f"❌ Test 6 FAILED: {str(e)}")
    sys.exit(1)


# ===== FINAL SUMMARY =====
print("\n" + "="*60)
print("🎉 ALL MODULE 6 TESTS PASSED!")
print("="*60)
print("\n✅ Hardware API Ready for ESP32 Integration")
print("\n📋 Test Results:")
print("   ✅ Test 1: Module imports")
print("   ✅ Test 2: Route exists")
print("   ✅ Test 3: No trips response")
print("   ✅ Test 4: Sample trip data")
print("   ✅ Test 5: Most recent trip priority")
print("   ✅ Test 6: ESP32 URL compatibility")
print("\n🔌 ESP32 Integration:")
print("   URL: http://127.0.0.1:5000/activate_signal")
print("   Method: GET")
print("   Response: JSON {route, signal, message}")
print("\n" + "="*60 + "\n")
