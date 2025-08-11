import joblib
import pandas as pd
import numpy as np
import re
import requests
from urllib.parse import urlparse
import whois
from datetime import datetime
import ssl
import socket

class PhishingPredictor:
    def __init__(self, model_path='best_phishing_model.pkl'):
        """Load the trained model and preprocessing components"""
        self.model_package = joblib.load(model_path)
        self.model = self.model_package['model']
        self.scaler = self.model_package['scaler']
        self.label_encoder = self.model_package['label_encoder']
        self.feature_names = self.model_package['feature_names']
    
    def extract_url_features(self, url):
        """Extract comprehensive features from URL"""
        features = {}
        
        try:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc
            
            # Basic URL features
            features['url_length'] = len(url)
            features['has_at_symbol'] = 1 if '@' in url else 0
            features['subdomain_count'] = domain.count('.') - 1 if domain else 0
            features['excessive_subdomains'] = 1 if features['subdomain_count'] > 3 else 0
            features['has_hex_encoding'] = 1 if re.search(r'%[0-9a-fA-F]{2}', url) else 0
            features['digit_count'] = len(re.findall(r'\d', url))
            features['is_https'] = 1 if url.startswith('https') else 0
            features['special_char_count'] = len(re.findall(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\?]', url))
            
            # Domain features
            features['domain_length'] = len(domain) if domain else 0
            features['has_ip'] = 1 if re.match(r'^\d+\.\d+\.\d+\.\d+', domain) else 0
            
            # Path features
            path = parsed_url.path
            features['path_length'] = len(path)
            features['num_slashes'] = path.count('/')
            
            # Query features
            query = parsed_url.query
            features['query_length'] = len(query)
            features['num_params'] = len(query.split('&')) if query else 0
            
            # Advanced features (optional - may require external APIs)
            try:
                features.update(self.get_domain_features(domain))
            except:
                # Default values if external checks fail
                features['domain_age'] = 0
                features['has_ssl'] = 0
                features['alexa_rank'] = 999999
            
        except Exception as e:
            # Default feature values if URL parsing fails
            features = self.get_default_features()
        
        return features
    
    def get_domain_features(self, domain):
        """Extract domain-specific features (WHOIS, SSL, etc.)"""
        features = {}
        
        try:
            # WHOIS information
            w = whois.whois(domain)
            if w.creation_date:
                creation_date = w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date
                features['domain_age'] = (datetime.now() - creation_date).days
            else:
                features['domain_age'] = 0
        except:
            features['domain_age'] = 0
        
        try:
            # SSL certificate check
            context = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=5) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
                    features['has_ssl'] = 1
        except:
            features['has_ssl'] = 0
        
        # Alexa rank (placeholder - would need actual API)
        features['alexa_rank'] = 999999
        
        return features
    
    def get_default_features(self):
        """Return default feature values"""
        return {
            'url_length': 0,
            'has_at_symbol': 0,
            'subdomain_count': 0,
            'excessive_subdomains': 0,
            'has_hex_encoding': 0,
            'digit_count': 0,
            'is_https': 0,
            'special_char_count': 0,
            'domain_length': 0,
            'has_ip': 0,
            'path_length': 0,
            'num_slashes': 0,
            'query_length': 0,
            'num_params': 0,
            'domain_age': 0,
            'has_ssl': 0,
            'alexa_rank': 999999
        }
    
    def predict(self, url):
        """Main prediction function for deployment"""
        try:
            # Extract features
            features = self.extract_url_features(url)
            
            # Convert to DataFrame
            df = pd.DataFrame([features])
            
            # Ensure all required features are present
            for feature in self.feature_names:
                if feature not in df.columns:
                    df[feature] = 0
            
            # Select only training features in correct order
            X = df[self.feature_names]
            
            # Scale features
            X_scaled = self.scaler.transform(X)
            
            # Make prediction
            prediction = self.model.predict(X_scaled)[0]
            
            # Get probability if available
            if hasattr(self.model, 'predict_proba'):
                probability = self.model.predict_proba(X_scaled)[0]
                confidence = float(probability[1])  # Probability of phishing
            else:
                confidence = float(prediction)
            
            # Convert prediction to readable format
            result = "Phishing" if prediction == 1 else "Legitimate"
            
            # Generate analysis reasons
            reasons = self.generate_analysis_reasons(features, prediction)
            
            return {
                'prediction': result,
                'confidence': confidence,
                'analysis_score': confidence if prediction == 1 else 1 - confidence,
                'reasons': reasons,
                'features_extracted': len(features),
                'engine_type': 'AI Security Engine'
            }
            
        except Exception as e:
            return {
                'prediction': 'Error',
                'confidence': 0.0,
                'analysis_score': 0.0,
                'reasons': [f'Analysis failed: {str(e)}'],
                'features_extracted': 0,
                'engine_type': 'AI Security Engine'
            }
    
    def generate_analysis_reasons(self, features, prediction):
        """Generate human-readable analysis reasons"""
        reasons = []
        
        if features.get('url_length', 0) > 100:
            reasons.append("URL is unusually long")
        
        if features.get('has_at_symbol', 0):
            reasons.append("Contains @ symbol in URL")
        
        if features.get('excessive_subdomains', 0):
            reasons.append("Excessive number of subdomains")
        
        if features.get('has_hex_encoding', 0):
            reasons.append("Contains hexadecimal encoding")
        
        if features.get('has_ip', 0):
            reasons.append("Uses IP address instead of domain")
        
        if not features.get('is_https', 0):
            reasons.append("Not using HTTPS protocol")
        
        if features.get('special_char_count', 0) > 10:
            reasons.append("High number of special characters")
        
        if features.get('domain_age', 0) < 30:
            reasons.append("Domain is very new")
        
        if not features.get('has_ssl', 0):
            reasons.append("No valid SSL certificate")
        
        if not reasons:
            if prediction == 1:
                reasons.append("Multiple suspicious patterns detected")
            else:
                reasons.append("URL appears legitimate")
        
        return reasons[:5]  # Limit to top 5 reasons

# AWS Lambda deployment function
def lambda_handler(event, context):
    """AWS Lambda handler for phishing detection"""
    try:
        # Initialize predictor (model should be in Lambda layer or S3)
        predictor = PhishingPredictor('/opt/ml/model/best_phishing_model.pkl')
        
        # Extract URL from event
        url = event.get('url', '')
        
        if not url:
            return {
                'statusCode': 400,
                'body': {'error': 'URL parameter is required'}
            }
        
        # Make prediction
        result = predictor.predict(url)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': result
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': {'error': str(e)}
        }

# Standalone prediction function
def predict_url(url, model_path='best_phishing_model.pkl'):
    """Standalone function for URL prediction"""
    predictor = PhishingPredictor(model_path)
    return predictor.predict(url)

if __name__ == "__main__":
    # Test the predictor
    test_urls = [
        "https://www.google.com",
        "http://suspicious-site.tk/login.php?redirect=bank.com",
        "https://paypal-security-update.com/verify-account"
    ]
    
    predictor = PhishingPredictor()
    
    for url in test_urls:
        result = predictor.predict(url)
        print(f"\nURL: {url}")
        print(f"Prediction: {result['prediction']}")
        print(f"Confidence: {result['confidence']:.3f}")
        print(f"Reasons: {', '.join(result['reasons'])}")