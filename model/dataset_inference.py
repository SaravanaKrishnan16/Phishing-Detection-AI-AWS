import joblib
import json
import numpy as np
import os
import sys

# Add backend to path for feature extraction
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

def model_fn(model_dir):
    """Load trained model package for SageMaker endpoint"""
    model_package = joblib.load(os.path.join(model_dir, 'phishing_model_package.joblib'))
    return model_package

def input_fn(request_body, request_content_type):
    """Parse input data for SageMaker endpoint"""
    if request_content_type == 'application/json':
        input_data = json.loads(request_body)
        
        # Get URL and features
        url = input_data.get('url', '')
        features = input_data.get('features', [])
        
        # Convert to numpy array
        if isinstance(features, list):
            features = np.array(features).reshape(1, -1)
        
        return {
            'features': features,
            'url': url
        }
    else:
        raise ValueError(f"Unsupported content type: {request_content_type}")

def predict_fn(input_data, model_package):
    """Make prediction using trained model"""
    features = input_data['features']
    url = input_data['url']
    
    # Extract model components
    model = model_package['model']
    scaler = model_package.get('scaler')
    label_encoder = model_package.get('label_encoder')
    model_name = model_package.get('model_name', 'unknown')
    accuracy = model_package.get('accuracy', 0.0)
    
    # Prepare features
    if scaler and model_name == 'logistic_regression':
        # Use scaled features for logistic regression
        features_processed = scaler.transform(features)
    else:
        # Use original features for tree-based models
        features_processed = features
    
    # Make prediction
    prediction = model.predict(features_processed)[0]
    prediction_proba = model.predict_proba(features_processed)[0]
    
    # Convert prediction back to original labels if needed
    if label_encoder:
        prediction_label = label_encoder.inverse_transform([prediction])[0]
        class_names = label_encoder.classes_
    else:
        prediction_label = 'Phishing' if prediction == 1 else 'Legitimate'
        class_names = ['Legitimate', 'Phishing']
    
    # Calculate confidence
    confidence = float(max(prediction_proba))
    
    # Additional URL analysis
    url_analysis = analyze_url_features(url)
    
    return {
        'prediction': int(prediction),
        'prediction_label': prediction_label,
        'confidence': confidence,
        'probabilities': prediction_proba.tolist(),
        'class_names': class_names.tolist() if hasattr(class_names, 'tolist') else list(class_names),
        'model_name': model_name,
        'model_accuracy': float(accuracy),
        'url_analysis': url_analysis,
        'model_type': f'Dataset-Trained {model_name.replace("_", " ").title()}'
    }

def analyze_url_features(url):
    """Quick URL analysis for additional insights"""
    analysis = {
        'url_length': len(url),
        'has_https': url.startswith('https://'),
        'domain_count': url.count('.'),
        'suspicious_chars': url.count('-') + url.count('_'),
        'has_ip': bool(re.search(r'\d+\.\d+\.\d+\.\d+', url)) if url else False
    }
    
    # Simple risk assessment
    risk_score = 0
    if analysis['url_length'] > 100:
        risk_score += 2
    if not analysis['has_https']:
        risk_score += 1
    if analysis['domain_count'] > 3:
        risk_score += 1
    if analysis['suspicious_chars'] > 5:
        risk_score += 1
    if analysis['has_ip']:
        risk_score += 3
    
    analysis['risk_score'] = risk_score
    analysis['risk_level'] = 'High' if risk_score >= 4 else 'Medium' if risk_score >= 2 else 'Low'
    
    return analysis

def output_fn(prediction, content_type):
    """Format output for SageMaker endpoint"""
    if content_type == 'application/json':
        return json.dumps(prediction)
    else:
        raise ValueError(f"Unsupported content type: {content_type}")

# Import regex for URL analysis
import re