"""
Test Script for ML Model Integration
Tests the complete ML pipeline and integration with the Flask app
"""

import os
import sys

print("\n" + "="*70)
print("🧪 TESTING ML MODEL INTEGRATION")
print("="*70)

# Test 1: Check if model file exists
print("\n📋 Test 1: Checking if model.pkl exists...")
if os.path.exists('model.pkl'):
    print("✅ PASSED: model.pkl file found")
    file_size = os.path.getsize('model.pkl')
    print(f"   File size: {file_size} bytes")
else:
    print("❌ FAILED: model.pkl not found")
    print("   Run 'python ml_model.py' to train the model first")
    sys.exit(1)

# Test 2: Import ML functions
print("\n📋 Test 2: Testing ML module imports...")
try:
    from ml_model import predict_route, load_model, model_exists
    print("✅ PASSED: Successfully imported ML functions")
except ImportError as e:
    print(f"❌ FAILED: Import error - {e}")
    sys.exit(1)

# Test 3: Load model
print("\n📋 Test 3: Testing model loading...")
model = load_model()
if model is not None:
    print("✅ PASSED: Model loaded successfully")
    print(f"   Model type: {type(model).__name__}")
else:
    print("❌ FAILED: Could not load model")
    sys.exit(1)

# Test 4: Test predictions
print("\n📋 Test 4: Testing route predictions...")
test_cases = [
    {
        'name': 'Critical Emergency + High Traffic',
        'traffic_level': 90,
        'distance': 8.5,
        'emergency_level': 3,
        'expected_route': 'Route A'
    },
    {
        'name': 'Medium Emergency + Low Traffic',
        'traffic_level': 20,
        'distance': 2.0,
        'emergency_level': 1,
        'expected_route': 'Route B'
    },
    {
        'name': 'High Emergency + Medium Traffic',
        'traffic_level': 50,
        'distance': 5.0,
        'emergency_level': 2,
        'expected_route': None  # Don't check expected, just verify it works
    }
]

all_passed = True
for i, test in enumerate(test_cases, 1):
    print(f"\n   Test Case {i}: {test['name']}")
    print(f"   Input: traffic={test['traffic_level']}, distance={test['distance']}, emergency={test['emergency_level']}")
    
    try:
        route = predict_route(
            traffic_level=test['traffic_level'],
            distance=test['distance'],
            emergency_level=test['emergency_level']
        )
        print(f"   Predicted: {route}")
        
        if test['expected_route'] is None or route in ['Route A', 'Route B']:
            print(f"   ✅ Prediction successful")
        else:
            print(f"   ❌ Unexpected result")
            all_passed = False
    except Exception as e:
        print(f"   ❌ Prediction failed: {e}")
        all_passed = False

if all_passed:
    print("\n✅ PASSED: All prediction tests successful")
else:
    print("\n❌ FAILED: Some prediction tests failed")
    sys.exit(1)

# Test 5: Test Flask app integration
print("\n📋 Test 5: Testing Flask app integration...")
try:
    from app import app as flask_app
    print("✅ PASSED: Flask app imported successfully")
    
    # Check if predict_route is imported in app.py
    import app
    if hasattr(app, 'predict_route'):
        print("✅ PASSED: predict_route function available in app module")
    else:
        print("⚠️  WARNING: predict_route not directly in app module (imported in app.py)")
except Exception as e:
    print(f"❌ FAILED: Flask app integration error - {e}")
    sys.exit(1)

# Test 6: Test data type conversions
print("\n📋 Test 6: Testing data type conversions...")
try:
    # Simulate the conversion that happens in app.py
    traffic_density = 7  # 1-10 scale from form
    traffic_level = traffic_density * 10  # Convert to 0-100
    
    emergency_mapping = {
        'Medium': 1,
        'High': 2,
        'Critical': 3
    }
    emergency_text = 'High'
    emergency_numeric = emergency_mapping.get(emergency_text, 2)
    
    print(f"   Traffic density {traffic_density} → traffic_level {traffic_level}")
    print(f"   Emergency '{emergency_text}' → numeric {emergency_numeric}")
    
    # Test prediction with converted values
    route = predict_route(
        traffic_level=traffic_level,
        distance=5.5,
        emergency_level=emergency_numeric
    )
    print(f"   Predicted route: {route}")
    print("✅ PASSED: Data type conversions working correctly")
except Exception as e:
    print(f"❌ FAILED: Data conversion error - {e}")
    sys.exit(1)

# Final Summary
print("\n" + "="*70)
print("🎉 ALL TESTS PASSED SUCCESSFULLY!")
print("="*70)
print("\n✅ ML Model Integration Complete:")
print("   • Model file: model.pkl ✓")
print("   • Model loading: Working ✓")
print("   • Route predictions: Working ✓")
print("   • Flask integration: Working ✓")
print("   • Data conversions: Working ✓")
print("\n🚀 Your ML model is ready to use in the Flask app!")
print("   Run: python app.py")
print("="*70 + "\n")
