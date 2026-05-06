"""
Machine Learning Model Module - UPGRADED VERSION
Implements Multiple ML Models with Automatic Best Model Selection

MODULE 5 UPGRADE v2 - MODEL COMPARISON:
- 800 samples (from 50)
- 5 features (from 3)
- Multi-class classification: Route A, Route B, Route C
- Realistic rule-based dataset generation
- TWO models compared: Decision Tree vs Random Forest
- Automatic best model selection and saving
- Enhanced accuracy reporting with classification report

This module creates a simulated dataset, trains TWO models, compares them,
and saves the best performing model for route prediction.
"""

import joblib
import os
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Model file path
MODEL_PATH = 'model.pkl'


def create_simulated_dataset():
    """
    Creates a large simulated dataset for training the ML model
    
    UPGRADED FEATURES (5 features):
    - traffic_level: Traffic congestion level (0-100)
    - distance: Distance to destination in km (1-15)
    - emergency_level: Urgency level (1=Normal, 2=High, 3=Critical)
    - time_of_day: Time period (0=Night, 1=Day, 2=Peak Hour)
    - weather_condition: Weather (0=Clear, 1=Rain, 2=Heavy Rain)
    
    TARGET (Multi-class):
    - 0: Route A (Fastest, used for critical emergencies)
    - 1: Route B (Balanced, general purpose)
    - 2: Route C (Alternative, used in bad weather/peak hours)
    
    REALISTIC DECISION LOGIC:
    - Route A: Critical emergency with high traffic
    - Route C: Heavy rain or peak hour with high traffic
    - Route B: Default/balanced route
    
    Returns:
    - X: Features array (5 features)
    - y: Target array (0=Route A, 1=Route B, 2=Route C)
    """
    
    print("\n" + "="*60)
    print("📊 CREATING SIMULATED DATASET (UPGRADED)")
    print("="*60)
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Create 800 samples for robust training
    num_samples = 800
    
    # Initialize feature arrays
    traffic_levels = []
    distances = []
    emergency_levels = []
    time_of_days = []
    weather_conditions = []
    routes = []
    
    print(f"Generating {num_samples} samples with realistic logic...")
    
    # Generate diverse dataset with realistic decision logic
    for i in range(num_samples):
        # Generate random features
        traffic = np.random.randint(0, 101)        # 0-100
        distance = np.random.uniform(1, 15)        # 1-15 km
        emergency = np.random.randint(1, 4)        # 1, 2, or 3
        time_of_day = np.random.randint(0, 3)      # 0, 1, or 2
        weather = np.random.randint(0, 3)          # 0, 1, or 2
        
        # ============================================================
        # REALISTIC ROUTE SELECTION LOGIC
        # ============================================================
        
        # RULE 1: Critical emergency (Level 3) with high traffic
        # → Use Route A (fastest emergency route)
        if emergency == 3 and traffic > 70:
            route = 0  # Route A
        
        # RULE 2: Heavy rain with high traffic
        # → Use Route C (safer alternative route)
        elif weather == 2 and traffic > 50:
            route = 2  # Route C
        
        # RULE 3: Peak hour with high traffic
        # → Use Route C (avoid main roads)
        elif time_of_day == 2 and traffic > 60:
            route = 2  # Route C
        
        # RULE 4: Critical emergency regardless of conditions
        # → Use Route A (priority route)
        elif emergency == 3:
            route = 0  # Route A
        
        # RULE 5: Long distance (>10 km) with clear weather
        # → Use Route B (highway route)
        elif distance > 10 and weather == 0:
            route = 1  # Route B
        
        # RULE 6: Night time with low traffic
        # → Use Route A (fastest at night)
        elif time_of_day == 0 and traffic < 30:
            route = 0  # Route A
        
        # RULE 7: Moderate conditions
        # → Use Route B (balanced choice)
        else:
            route = 1  # Route B (default)
        
        # Store the sample
        traffic_levels.append(traffic)
        distances.append(distance)
        emergency_levels.append(emergency)
        time_of_days.append(time_of_day)
        weather_conditions.append(weather)
        routes.append(route)
    
    # Convert to numpy arrays
    X = np.column_stack([
        traffic_levels, 
        distances, 
        emergency_levels,
        time_of_days,
        weather_conditions
    ])
    y = np.array(routes)
    
    # Print dataset statistics
    print(f"\n✅ Dataset created successfully!")
    print(f"   Total samples: {num_samples}")
    print(f"   Features: 5 (traffic, distance, emergency, time, weather)")
    print(f"   Target classes: 3 (Route A, Route B, Route C)")
    print(f"\n📊 Route Distribution:")
    print(f"   Route A samples: {np.sum(y == 0)} ({np.sum(y == 0)/num_samples*100:.1f}%)")
    print(f"   Route B samples: {np.sum(y == 1)} ({np.sum(y == 1)/num_samples*100:.1f}%)")
    print(f"   Route C samples: {np.sum(y == 2)} ({np.sum(y == 2)/num_samples*100:.1f}%)")
    
    return X, y


def train_model():
    """
    Trains and compares TWO ML models, selects the best one
    
    UPGRADED TRAINING WITH MODEL COMPARISON:
    - Trains Decision Tree AND Random Forest
    - Compares performance on test set
    - Automatically selects best model
    - Saves only the best performing model
    
    Models:
    1. Decision Tree: max_depth=6
    2. Random Forest: n_estimators=100, max_depth=8
    
    Steps:
    1. Create simulated dataset
    2. Split into training and testing sets (80/20)
    3. Train BOTH models
    4. Evaluate and compare both models
    5. Select best model
    6. Save best model to disk
    
    Returns:
    - best_model: Best performing model (DecisionTree or RandomForest)
    - best_accuracy: Best model's accuracy on test set
    - model_name: Name of best model
    """
    
    print("\n" + "="*60)
    print("🤖 TRAINING MACHINE LEARNING MODELS (COMPARISON MODE)")
    print("="*60)
    
    # Step 1: Create dataset
    X, y = create_simulated_dataset()
    
    # Step 2: Split data into training and testing sets
    # 80% for training, 20% for testing
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n📚 Training set: {len(X_train)} samples")
    print(f"📝 Testing set: {len(X_test)} samples")
    
    # =====================================================
    # Step 3A: Train MODEL 1 - DECISION TREE
    # =====================================================
    print("\n" + "="*60)
    print("🌲 MODEL 1: DECISION TREE CLASSIFIER")
    print("="*60)
    
    # Create Decision Tree model
    dt_model = DecisionTreeClassifier(
        max_depth=6,           # Limit tree depth
        random_state=42        # For reproducibility
    )
    
    # Train Decision Tree
    print("Training Decision Tree...")
    dt_model.fit(X_train, y_train)
    print("✅ Decision Tree training completed!")
    
    # Evaluate Decision Tree
    dt_train_predictions = dt_model.predict(X_train)
    dt_train_accuracy = accuracy_score(y_train, dt_train_predictions)
    
    dt_test_predictions = dt_model.predict(X_test)
    dt_test_accuracy = accuracy_score(y_test, dt_test_predictions)
    
    print(f"\n📊 Decision Tree Results:")
    print(f"   Training Accuracy: {dt_train_accuracy * 100:.2f}%")
    print(f"   Testing Accuracy:  {dt_test_accuracy * 100:.2f}%")
    
    # =====================================================
    # Step 3B: Train MODEL 2 - RANDOM FOREST
    # =====================================================
    print("\n" + "="*60)
    print("🌳 MODEL 2: RANDOM FOREST CLASSIFIER")
    print("="*60)
    
    # Create Random Forest model
    rf_model = RandomForestClassifier(
        n_estimators=100,      # 100 trees in the forest
        max_depth=8,           # Maximum tree depth
        random_state=42        # For reproducibility
    )
    
    # Train Random Forest
    print("Training Random Forest (100 trees)...")
    rf_model.fit(X_train, y_train)
    print("✅ Random Forest training completed!")
    
    # Evaluate Random Forest
    rf_train_predictions = rf_model.predict(X_train)
    rf_train_accuracy = accuracy_score(y_train, rf_train_predictions)
    
    rf_test_predictions = rf_model.predict(X_test)
    rf_test_accuracy = accuracy_score(y_test, rf_test_predictions)
    
    print(f"\n📊 Random Forest Results:")
    print(f"   Training Accuracy: {rf_train_accuracy * 100:.2f}%")
    print(f"   Testing Accuracy:  {rf_test_accuracy * 100:.2f}%")
    
    # =====================================================
    # Step 4: COMPARE MODELS AND SELECT BEST
    # =====================================================
    print("\n" + "="*60)
    print("⚖️  MODEL COMPARISON")
    print("="*60)
    
    print(f"\n📈 Test Accuracy Comparison:")
    print(f"   Decision Tree:  {dt_test_accuracy * 100:.2f}%")
    print(f"   Random Forest:  {rf_test_accuracy * 100:.2f}%")
    
    # Select best model based on test accuracy
    if rf_test_accuracy > dt_test_accuracy:
        best_model = rf_model
        best_accuracy = rf_test_accuracy
        best_predictions = rf_test_predictions
        model_name = "Random Forest"
        print(f"\n🏆 Winner: Random Forest (Higher Accuracy)")
    else:
        best_model = dt_model
        best_accuracy = dt_test_accuracy
        best_predictions = dt_test_predictions
        model_name = "Decision Tree"
        print(f"\n🏆 Winner: Decision Tree (Higher or Equal Accuracy)")
    
    print(f"\n✅ Selected Best Model: {model_name}")
    print(f"   Best Test Accuracy: {best_accuracy * 100:.2f}%")
    
    # =====================================================
    # Step 5: DETAILED REPORT FOR BEST MODEL
    # =====================================================
    print("\n" + "="*60)
    print(f"📋 CLASSIFICATION REPORT - {model_name.upper()}")
    print("="*60)
    
    # Create target names for better readability
    target_names = ['Route A', 'Route B', 'Route C']
    
    # Print classification report for best model
    report = classification_report(
        y_test, 
        best_predictions, 
        target_names=target_names,
        digits=3
    )
    print(report)
    
    # =====================================================
    # Step 6: SAVE BEST MODEL TO DISK
    # =====================================================
    print("="*60)
    print(f"💾 Saving best model ({model_name}) to disk...")
    joblib.dump(best_model, MODEL_PATH)
    
    # Get model file size
    model_size = os.path.getsize(MODEL_PATH) / 1024  # Convert to KB
    print(f"✅ Model saved successfully!")
    print(f"   Model Type: {model_name}")
    print(f"   Location: {MODEL_PATH}")
    print(f"   Size: {model_size:.2f} KB")
    
    print("\n" + "="*60)
    print("🎉 MODEL TRAINING AND SELECTION COMPLETE!")
    print("="*60 + "\n")
    
    return best_model, best_accuracy, model_name


def load_model():
    """
    Load the trained ML model from disk
    
    Returns:
    - model: Trained DecisionTreeClassifier or None if not found
    """
    if not os.path.exists(MODEL_PATH):
        return None

    try:
        model = joblib.load(MODEL_PATH)

        # Validate that loaded model can perform inference in current sklearn
        # version. Some legacy pickles load but fail at predict time.
        validation_features = np.array([[50, 5.0, 2, 1, 0]])
        _ = model.predict(validation_features)

        return model
    except Exception as e:
        # If the saved model is incompatible with current numpy/sklearn,
        # delete it and retrain automatically.
        print(f"⚠️  Existing model is incompatible: {e}")
        print("⚠️  Removing incompatible model file and retraining...")
        try:
            os.remove(MODEL_PATH)
        except OSError:
            pass
        model, _, _ = train_model()
        return model


def predict_route(traffic_level, distance, emergency_level, time_of_day=1, weather_condition=0):
    """
    Predicts the optimal route for emergency vehicle
    
    UPGRADED PREDICTION:
    - Accepts 5 features (2 new features added)
    - Returns Route A, Route B, or Route C
    
    Parameters:
    - traffic_level (int): Traffic congestion level (0-100)
    - distance (float): Distance to destination in km (1-15)
    - emergency_level (int): Emergency urgency (1=Normal, 2=High, 3=Critical)
    - time_of_day (int): Time period (0=Night, 1=Day, 2=Peak Hour) [DEFAULT: 1]
    - weather_condition (int): Weather (0=Clear, 1=Rain, 2=Heavy Rain) [DEFAULT: 0]
    
    Returns:
    - route (str): Predicted route ("Route A", "Route B", or "Route C")
    
    Route Meanings:
    - Route A: Fastest route, used for critical emergencies
    - Route B: Balanced route, general purpose
    - Route C: Alternative route, used in bad weather/peak hours
    
    Example:
        >>> route = predict_route(75, 5.5, 3, 2, 1)
        >>> print(route)  # Output: "Route A" or "Route B" or "Route C"
    """
    
    # Load the trained model
    model = load_model()
    
    # If model doesn't exist, train it first
    if model is None:
        print("⚠️  Model not found. Training new model...")
        model, _, _ = train_model()  # Unpack 3 return values
    
    # Prepare input features as 2D array (required by sklearn)
    # Order: traffic_level, distance, emergency_level, time_of_day, weather_condition
    features = np.array([[
        traffic_level, 
        distance, 
        emergency_level,
        time_of_day,
        weather_condition
    ]])
    
    # Make prediction (0 = Route A, 1 = Route B, 2 = Route C)
    try:
        prediction = model.predict(features)[0]
    except Exception as e:
        # Last-resort safety in case an incompatible model slips through.
        print(f"⚠️  Prediction failed with loaded model: {e}")
        print("⚠️  Retraining model and retrying prediction...")
        try:
            if os.path.exists(MODEL_PATH):
                os.remove(MODEL_PATH)
        except OSError:
            pass
        model, _, _ = train_model()
        prediction = model.predict(features)[0]
    
    # Convert numeric prediction to route name
    route_map = {
        0: "Route A",
        1: "Route B",
        2: "Route C"
    }
    
    route = route_map[prediction]
    
    return route


def model_exists():
    """
    Check if trained model file exists
    
    Returns:
    - bool: True if model file exists, False otherwise
    """
    return os.path.exists(MODEL_PATH)


# Main execution - Train model when script is run directly
if __name__ == '__main__':
    """
    Main function to train and test the upgraded model with comparison
    
    UPGRADED TESTS v2 - MODEL COMPARISON:
    - Compares Decision Tree vs Random Forest
    - Selects and saves best model
    - Tests multi-class predictions (Route A, B, C)
    - Tests new features (time_of_day, weather_condition)
    - Tests various scenarios
    
    Run this file directly to train the model:
        python ml_model.py
    """
    
    print("\n" + "="*60)
    print("🚑 EMERGENCY ROUTE PREDICTION - MODEL COMPARISON MODE")
    print("="*60)
    
    # Train and compare models (returns best model, accuracy, and name)
    best_model, best_accuracy, model_name = train_model()
    
    # Test the prediction function
    print("\n" + "="*60)
    print("🧪 TESTING PREDICTION FUNCTION")
    print("="*60)
    
    # Test Case 1: Critical emergency + High traffic + Peak hour
    print("\n📍 Test Case 1: Critical Emergency Scenario")
    print("   Input: traffic=85, distance=6.5, emergency=3, time=2, weather=0")
    route1 = predict_route(
        traffic_level=85, 
        distance=6.5, 
        emergency_level=3,
        time_of_day=2,
        weather_condition=0
    )
    print(f"   → Predicted Route: {route1}")
    
    # Test Case 2: Normal emergency + Low traffic + Night
    print("\n📍 Test Case 2: Normal Emergency at Night")
    print("   Input: traffic=25, distance=3.2, emergency=1, time=0, weather=0")
    route2 = predict_route(
        traffic_level=25, 
        distance=3.2, 
        emergency_level=1,
        time_of_day=0,
        weather_condition=0
    )
    print(f"   → Predicted Route: {route2}")
    
    # Test Case 3: Medium scenario with heavy rain
    print("\n📍 Test Case 3: Heavy Rain Condition")
    print("   Input: traffic=60, distance=8.0, emergency=2, time=1, weather=2")
    route3 = predict_route(
        traffic_level=60, 
        distance=8.0, 
        emergency_level=2,
        time_of_day=1,
        weather_condition=2
    )
    print(f"   → Predicted Route: {route3}")
    
    # Test Case 4: Peak hour with moderate traffic
    print("\n📍 Test Case 4: Peak Hour Traffic")
    print("   Input: traffic=70, distance=10.0, emergency=2, time=2, weather=0")
    route4 = predict_route(
        traffic_level=70, 
        distance=10.0, 
        emergency_level=2,
        time_of_day=2,
        weather_condition=0
    )
    print(f"   → Predicted Route: {route4}")
    
    # Test Case 5: Long distance + Clear weather
    print("\n📍 Test Case 5: Long Distance Journey")
    print("   Input: traffic=40, distance=14.0, emergency=1, time=1, weather=0")
    route5 = predict_route(
        traffic_level=40, 
        distance=14.0, 
        emergency_level=1,
        time_of_day=1,
        weather_condition=0
    )
    print(f"   → Predicted Route: {route5}")
    
    print("\n" + "="*60)
    print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
    print("="*60)
    print(f"\n💡 Final Model Summary:")
    print(f"   - Dataset: 800 samples")
    print(f"   - Features: 5 (traffic, distance, emergency, time, weather)")
    print(f"   - Classes: 3 (Route A, Route B, Route C)")
    print(f"   - Models Compared: Decision Tree vs Random Forest")
    print(f"   - Selected Best Model: {model_name}")
    print(f"   - Best Test Accuracy: {best_accuracy * 100:.2f}%")
    print("="*60 + "\n")
