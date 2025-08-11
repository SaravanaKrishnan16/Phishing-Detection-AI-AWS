import joblib
import json
import numpy as np
import os
import sys
import requests
import socket
from urllib.parse import urlparse

# SageMaker inference script with URL validation
def model_fn(model_dir):
    """Load ensemble model for SageMaker endpoint"""
    model = joblib.load(os.path.join(model_dir, 'ensemble_model.joblib'))
    return model

def validate_url_exists(url, timeout=3):
    """Quick URL validation"""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        return response.status_code < 400, response.status_code
    except:
        try:
            if url.startswith('https://'):
                url = url.replace('https://', 'http://')
                response = requests.head(url, timeout=timeout, allow_redirects=True)
                return response.status_code < 400, response.status_code
        except:
            pass
        return False, 0

def extract_domain(url):
    """Extract domain from URL"""
    try:
        parsed = urlparse(url)
        return parsed.netloc.lower()
    except:
        return ""

def input_fn(request_body, request_content_type):
    """Parse input data for SageMaker endpoint"""
    if request_content_type == 'application/json':
        input_data = json.loads(request_body)
        
        # Get URL and features
        url = input_data.get('url', '')
        features = input_data.get('features', [])
        
        # Validate URL exists
        url_exists, status_code = validate_url_exists(url)
        domain = extract_domain(url)
        
        # Enhanced features with validation
        enhanced_features = features + [
            1 if url_exists else 0,  # URL exists
            1 if status_code == 200 else 0,  # Perfect response
            len(url),  # URL length
            url.count('.'),  # Dot count
            url.count('-'),  # Dash count
        ]
        
        return {
            'features': np.array(enhanced_features).reshape(1, -1),
            'url': url,
            'url_exists': url_exists,
            'status_code': status_code,
            'domain': domain
        }
    else:
        raise ValueError(f"Unsupported content type: {request_content_type}")

def predict_fn(input_data, model):
    """Make prediction using ensemble model"""
    features = input_data['features']
    url = input_data['url']
    url_exists = input_data['url_exists']
    status_code = input_data['status_code']
    domain = input_data['domain']
    
    # Get ensemble prediction
    prediction = model.predict(features)[0]
    prediction_proba = model.predict_proba(features)[0]
    
    # Additional validation logic
    confidence_adjustment = 0
    validation_notes = []
    
    # URL existence check
    if not url_exists:
        if prediction == 0:  # If predicted as legitimate but doesn't exist
            prediction = 1  # Change to phishing
            confidence_adjustment = 0.3
            validation_notes.append("URL does not exist or is inaccessible")
    else:
        validation_notes.append(f"URL accessible (HTTP {status_code})")
    
    # Domain validation
    if domain:
        # Check for suspicious patterns
        suspicious_patterns = ['.tk', '.ml', '.ga', '.cf', 'bit.ly', 'tinyurl']
        if any(pattern in domain for pattern in suspicious_patterns):
            confidence_adjustment += 0.2
            validation_notes.append("Suspicious domain pattern detected")
        
        # Check for typosquatting
        legitimate_domains = ['google', 'amazon', 'microsoft', 'apple', 'paypal']
        for legit in legitimate_domains:
            if legit in domain and domain != f"{legit}.com":
                confidence_adjustment += 0.3
                validation_notes.append("Potential typosquatting detected")
    
    # Adjust confidence
    final_confidence = max(prediction_proba) + confidence_adjustment
    final_confidence = min(final_confidence, 0.99)  # Cap at 99%
    
    return {
        'prediction': int(prediction),
        'confidence': float(final_confidence),
        'probabilities': prediction_proba.tolist(),
        'url_exists': url_exists,
        'status_code': status_code,
        'domain': domain,
        'validation_notes': validation_notes,
        'model_type': 'Advanced Ensemble + URL Validation'
    }

def output_fn(prediction, content_type):
    """Format output for SageMaker endpoint"""
    if content_type == 'application/json':
        return json.dumps(prediction)
    else:
        raise ValueError(f"Unsupported content type: {content_type}")