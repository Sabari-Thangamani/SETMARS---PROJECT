"""
Test script to check admin dashboard functionality
"""

import sys
from app import app, db, Trip, Driver

def test_admin_route():
    """Test the admin route"""
    with app.test_client() as client:
        print("\n🧪 Testing Admin Dashboard...\n")
        
        # Test 1: Check if route exists
        print("Test 1: Checking if /admin route exists...")
        response = client.get('/admin')
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ Admin route is working!")
            print(f"   Response length: {len(response.data)} bytes")
            
            # Check if response contains expected content
            html_content = response.data.decode('utf-8')
            if 'Admin Analytics Dashboard' in html_content:
                print("   ✅ Page contains correct title")
            else:
                print("   ❌ Page title not found")
                
            if 'Total Trips' in html_content:
                print("   ✅ Statistics section present")
            else:
                print("   ❌ Statistics section missing")
                
        elif response.status_code == 404:
            print("   ❌ Admin route not found (404)")
        elif response.status_code == 500:
            print("   ❌ Server error (500)")
            print(f"   Error: {response.data.decode('utf-8')[:200]}")
        else:
            print(f"   ⚠️  Unexpected status code: {response.status_code}")
        
        # Test 2: Check database
        print("\nTest 2: Checking database trips...")
        with app.app_context():
            trip_count = Trip.query.count()
            print(f"   Trips in database: {trip_count}")
            
            if trip_count > 0:
                print("   ✅ Database has trip data")
                latest_trip = Trip.query.order_by(Trip.timestamp.desc()).first()
                print(f"   Latest trip: {latest_trip.current_location} → {latest_trip.accident_location}")
            else:
                print("   ⚠️  No trips in database yet")
        
        print("\n✅ Admin dashboard test complete!\n")

if __name__ == "__main__":
    test_admin_route()
