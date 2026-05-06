"""
Comprehensive Project Test Suite
Tests database operations, models, and basic functionality
"""

from app import app, db, Driver, Trip
from werkzeug.security import generate_password_hash
from datetime import datetime
import sys

def test_database_operations():
    """Test database models and operations"""
    print("\n" + "="*60)
    print("🧪 TEST 1: Database Operations")
    print("="*60)
    
    try:
        with app.app_context():
            # Clear existing test data
            Driver.query.filter_by(username='test_driver').delete()
            db.session.commit()
            
            # Test 1: Create a Driver
            print("\n✓ Creating test driver...")
            driver = Driver(
                name="John Doe",
                username="test_driver",
                password_hash=generate_password_hash("password123")
            )
            db.session.add(driver)
            db.session.commit()
            print(f"  Created: {driver}")
            
            # Test 2: Query the Driver
            print("\n✓ Querying driver from database...")
            queried_driver = Driver.query.filter_by(username='test_driver').first()
            if queried_driver:
                print(f"  Found: {queried_driver}")
                print(f"  ID: {queried_driver.id}")
                print(f"  Name: {queried_driver.name}")
                print(f"  Username: {queried_driver.username}")
            else:
                print("  ❌ Driver not found!")
                return False
            
            # Test 3: Create a Trip
            print("\n✓ Creating test trip...")
            trip = Trip(
                driver_id=queried_driver.id,
                current_location="Hospital A",
                accident_location="Main Street Intersection",
                traffic_level="High",
                emergency_level="Critical",
                predicted_route="Route via Highway 1",
                timestamp=datetime.utcnow()
            )
            db.session.add(trip)
            db.session.commit()
            print(f"  Created: {trip}")
            
            # Test 4: Query the Trip
            print("\n✓ Querying trip from database...")
            queried_trip = Trip.query.filter_by(id=trip.id).first()
            if queried_trip:
                print(f"  Found: {queried_trip}")
                print(f"  ID: {queried_trip.id}")
                print(f"  Driver ID: {queried_trip.driver_id}")
                print(f"  Current Location: {queried_trip.current_location}")
                print(f"  Accident Location: {queried_trip.accident_location}")
                print(f"  Traffic Level: {queried_trip.traffic_level}")
                print(f"  Emergency Level: {queried_trip.emergency_level}")
                print(f"  Timestamp: {queried_trip.timestamp}")
            else:
                print("  ❌ Trip not found!")
                return False
            
            # Test 5: Test Relationship
            print("\n✓ Testing Driver-Trip relationship...")
            driver_trips = queried_driver.trips
            print(f"  Driver has {len(driver_trips)} trip(s)")
            if driver_trips:
                print(f"  First trip: {driver_trips[0]}")
            
            # Test 6: Query all drivers and trips
            print("\n✓ Counting database records...")
            total_drivers = Driver.query.count()
            total_trips = Trip.query.count()
            print(f"  Total Drivers: {total_drivers}")
            print(f"  Total Trips: {total_trips}")
            
            print("\n" + "="*60)
            print("✅ DATABASE OPERATIONS: PASSED")
            print("="*60)
            return True
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("="*60)
        print("❌ DATABASE OPERATIONS: FAILED")
        print("="*60)
        return False


def test_models():
    """Test model definitions and constraints"""
    print("\n" + "="*60)
    print("🧪 TEST 2: Model Definitions")
    print("="*60)
    
    try:
        with app.app_context():
            # Test Driver model attributes
            print("\n✓ Checking Driver model...")
            driver_columns = Driver.__table__.columns.keys()
            required_driver_cols = ['id', 'name', 'username', 'password_hash']
            
            for col in required_driver_cols:
                if col in driver_columns:
                    print(f"  ✓ {col} exists")
                else:
                    print(f"  ❌ {col} missing!")
                    return False
            
            # Test Trip model attributes
            print("\n✓ Checking Trip model...")
            trip_columns = Trip.__table__.columns.keys()
            required_trip_cols = ['id', 'driver_id', 'current_location', 
                                 'accident_location', 'traffic_level', 
                                 'emergency_level', 'predicted_route', 'timestamp']
            
            for col in required_trip_cols:
                if col in trip_columns:
                    print(f"  ✓ {col} exists")
                else:
                    print(f"  ❌ {col} missing!")
                    return False
            
            # Test unique constraint on username
            print("\n✓ Testing unique constraint on username...")
            try:
                driver1 = Driver(
                    name="Test User 1",
                    username="unique_test",
                    password_hash="hash1"
                )
                db.session.add(driver1)
                db.session.commit()
                
                driver2 = Driver(
                    name="Test User 2",
                    username="unique_test",  # Same username
                    password_hash="hash2"
                )
                db.session.add(driver2)
                db.session.commit()
                
                # If we reach here, unique constraint failed
                print("  ❌ Unique constraint not enforced!")
                return False
                
            except Exception as e:
                # Expected behavior - duplicate username should fail
                db.session.rollback()
                print("  ✓ Unique constraint working correctly")
            
            # Cleanup
            Driver.query.filter_by(username='unique_test').delete()
            db.session.commit()
            
            print("\n" + "="*60)
            print("✅ MODEL DEFINITIONS: PASSED")
            print("="*60)
            return True
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("="*60)
        print("❌ MODEL DEFINITIONS: FAILED")
        print("="*60)
        return False


def test_flask_routes():
    """Test Flask routes are accessible"""
    print("\n" + "="*60)
    print("🧪 TEST 3: Flask Routes")
    print("="*60)
    
    try:
        with app.test_client() as client:
            # Test home route
            print("\n✓ Testing route: /")
            response = client.get('/')
            print(f"  Status Code: {response.status_code}")
            if response.status_code in [200, 302]:  # 302 for redirect
                print("  ✓ Route accessible")
            else:
                print("  ❌ Route failed")
                return False
            
            # Test login route
            print("\n✓ Testing route: /login")
            response = client.get('/login')
            print(f"  Status Code: {response.status_code}")
            if response.status_code == 200:
                print("  ✓ Route accessible")
            else:
                print("  ❌ Route failed")
                return False
            
            # Test dashboard route
            print("\n✓ Testing route: /dashboard")
            response = client.get('/dashboard')
            print(f"  Status Code: {response.status_code}")
            if response.status_code in [200, 302]:
                print("  ✓ Route accessible")
            else:
                print("  ❌ Route failed")
                return False
            
            print("\n" + "="*60)
            print("✅ FLASK ROUTES: PASSED")
            print("="*60)
            return True
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("="*60)
        print("❌ FLASK ROUTES: FAILED")
        print("="*60)
        return False


def run_all_tests():
    """Run all tests and provide summary"""
    print("\n" + "="*60)
    print("🚀 STARTING PROJECT TESTS")
    print("="*60)
    
    results = {
        'Database Operations': test_database_operations(),
        'Model Definitions': test_models(),
        'Flask Routes': test_flask_routes()
    }
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "="*60)
    print(f"Total: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("="*60)
        print("🎉 ALL TESTS PASSED! PROJECT IS WORKING CORRECTLY!")
        print("="*60)
        return 0
    else:
        print("="*60)
        print("⚠️  SOME TESTS FAILED! PLEASE CHECK ERRORS ABOVE")
        print("="*60)
        return 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
