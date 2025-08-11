import joblib
import json
import numpy as np
import os
import sys

# SageMaker inference script
def model_fn(model_dir):
    """Load model for SageMaker endpoint"""
    model = joblib.load(os.path.join(model_dir, 'model.joblib'))
    return model

def input_fn(request_body, request_content_type):
    """Parse input data for SageMaker endpoint"""
    if request_content_type == 'application/json':
        input_data = json.loads(request_body)
        return np.array(input_data['features']).reshape(1, -1)
    else:
        raise ValueError(f"Unsupported content type: {request_content_type}")

def predict_fn(input_data, model):
    """Make prediction using the model"""
    prediction = model.predict(input_data)[0]
    prediction_proba = model.predict_proba(input_data)[0]
    
    return {
        'prediction': int(prediction),
        'confidence': float(max(prediction_proba)),
        'probabilities': prediction_proba.tolist()
    }

def output_fn(prediction, content_type):
    """Format output for SageMaker endpoint"""
    if content_type == 'application/json':
        return json.dumps(prediction)
    else:
        raise ValueError(f"Unsupported content type: {content_type}")