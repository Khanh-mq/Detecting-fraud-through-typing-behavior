from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np

app = Flask(__name__)
CORS(app, resources={
    r"/predict": {
        "origins": ["http://localhost", "http://localhost:*"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    },
    r"/features": {
        "origins": ["http://localhost", "http://localhost:*"],
        "methods": ["GET", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})

# Load model files
scaler = joblib.load("scaler.pkl")
# model = joblib.load('onesvm.pkl')
model = joblib.load('iso_forest.pkl')

feature_name = joblib.load('feature_names.pkl')

@app.route("/", methods=["GET"])
def root():
    return jsonify({"message": "keystroke anomaly detection API is running"})

@app.route("/features", methods=["GET"])
def get_features():
    return jsonify({
        "feature_names": list(feature_name),
        "count": len(feature_name),
        "expected_type": "array of numbers"
    })

@app.route("/predict", methods=['POST'])
def predict():
    try:
        data = request.get_json()
        print("Received payload:", data)
        if not data or "features" not in data:
            return jsonify({'error': "Missing 'features' in request body"}), 400
        
        features = data['features']
        if not isinstance(features, list):
            return jsonify({'error': "'features' must be an array"}), 400
        if len(features) != len(feature_name):
            return jsonify({'error': f"Expected {len(feature_name)} features, got {len(features)}"}), 400
        
        # Convert array to DataFrame
        input_data = pd.DataFrame([features], columns=feature_name)
        input_data_scaled = scaler.transform(input_data)
        
        prediction = model.predict(input_data_scaled)
        result = 'Normal' if prediction[0] == 1 else "Anomaly"
        
        return jsonify({
            "prediction": result,
            "raw_prediction": int(prediction[0])
        })
    except ValueError as ve:
        print("ValueError in /predict:", str(ve))
        return jsonify({"error": f"Data processing error: {str(ve)}"}), 400
    except Exception as e:
        print("Error in /predict:", str(e))
        return jsonify({"error": f"Server error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)