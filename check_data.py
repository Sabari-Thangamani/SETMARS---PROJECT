"""
Check trip data format in database
"""

from app import app, db, Trip

def check_data_format():
    with app.app_context():
        print("\n🔍 Checking Trip Data Format...\n")
        
        # Get first 3 trips
        trips = Trip.query.limit(3).all()
        
        for i, trip in enumerate(trips, 1):
            print(f"Trip {i}:")
            print(f"   ID: {trip.id}")
            print(f"   Predicted Route: {repr(trip.predicted_route)}")
            print(f"   Traffic Level: {repr(trip.traffic_level)}")
            print(f"   Emergency Level: {repr(trip.emergency_level)}")
            print(f"   Current Location: {trip.current_location}")
            print(f"   Accident Location: {trip.accident_location}")
            print()

if __name__ == "__main__":
    check_data_format()
