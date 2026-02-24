from flask import Flask, request, jsonify
import joblib
import numpy as np
from flask_cors import CORS  # Để tránh lỗi CORS

app = Flask(__name__)
CORS(app)  # Cho phép request từ frontend
model = joblib.load('onesvm.pkl')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json(force=True)
    
    # Chuyển dữ liệu thành DataFrame với các feature đúng thứ tự
    features = {}
    for feature_name in model.feature_names_in_:
        features[feature_name] = data.get(feature_name, 0.0)  # Điền 0 nếu thiếu feature
    
    # Dự đoán
    X = np.array([list(features.values())])
    predictions = model.predict(X)
    
    return jsonify({
        'predictions': predictions.tolist(),
        'anomalies': np.where(predictions == -1)[0].tolist()
    })

if __name__ == '__main__':
    app.run(port=5000, debug=True)