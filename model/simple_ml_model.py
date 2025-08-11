import json
import joblib
import numpy as np
from urllib.parse import urlparse
import re

class SimplePhishingModel:
    def __init__(self):
        self.weights = {
            'url_length': -0.02,
            'has_at_symbol': 0.8,
            'subdomain_count': 0.3,
            'has_hex_encoding': 0.6,
            'digit_count': 0.05,
            'is_https': -0.4,
            'special_char_count': 0.1,
            'has_ip': 0.9,
            'suspicious_keywords': 0.5,
            'suspicious_tld': 0.7
        }
        self.threshold = 0.5
        
    def extract_features(self, url):
        features = {}
        parsed = urlparse(url)
        domain = parsed.netloc
        
        # Basic features
        features['url_length'] = len(url)
        features['has_at_symbol'] = 1 if '@' in url else 0
        features['subdomain_count'] = domain.count('.') - 1 if domain else 0
        features['has_hex_encoding'] = 1 if re.search(r'%[0-9a-fA-F]{2}', url) else 0
        features['digit_count'] = len(re.findall(r'\d', url))
        features['is_https'] = 1 if url.startswith('https') else 0
        features['special_char_count'] = len(re.findall(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\?]', url))
        features['has_ip'] = 1 if re.match(r'^\d+\.\d+\.\d+\.\d+', domain) else 0
        
        # Suspicious keywords
        keywords = ['secure', 'verify', 'update', 'login', 'bank', 'paypal']
        features['suspicious_keywords'] = sum(1 for k in keywords if k in url.lower())
        
        # Suspicious TLD
        tld = domain.split('.')[-1] if domain and '.' in domain else ''
        suspicious_tlds = ['tk', 'ml', 'ga', 'cf', 'pw']
        features['suspicious_tld'] = 1 if tld in suspicious_tlds else 0
        
        return features
    
    def predict(self, url):
        features = self.extract_features(url)
        
        # Calculate score
        score = 0
        for feature, value in features.items():
            if feature in self.weights:
                score += self.weights[feature] * value
        
        # Normalize score to probability
        probability = 1 / (1 + np.exp(-score))  # Sigmoid
        prediction = 1 if probability > self.threshold else 0
        
        # Generate reasons
        reasons = []
        if features['has_at_symbol']:
            reasons.append("Contains @ symbol")
        if features['has_ip']:
            reasons.append("Uses IP address")
        if features['url_length'] > 100:
            reasons.append("URL is very long")
        if features['suspicious_keywords'] > 0:
            reasons.append("Contains suspicious keywords")
        if features['suspicious_tld']:
            reasons.append("Uses suspicious TLD")
        if not features['is_https']:
            reasons.append("Not using HTTPS")
        
        if not reasons:
            reasons = ["URL appears legitimate" if prediction == 0 else "Multiple suspicious patterns"]
        
        return {
            'prediction': 'Phishing' if prediction == 1 else 'Legitimate',
            'confidence': float(probability if prediction == 1 else 1 - probability),
            'analysis_score': float(probability),
            'reasons': reasons[:4],
            'features_extracted': len(features),
            'engine_type': 'AI Security Engine'
        }
    
    def save_model(self, path='simple_phishing_model.pkl'):
        joblib.dump(self, path)
        print(f"Model saved to {path}")
    
    @classmethod
    def load_model(cls, path='simple_phishing_model.pkl'):
        return joblib.load(path)

# Create and save the model
if __name__ == "__main__":
    model = SimplePhishingModel()
    model.save_model()
    
    # Test the model
    test_urls = [
        "https://www.google.com",
        "http://suspicious-site.tk/login.php",
        "https://192.168.1.1/admin",
        "http://paypal-security@update.com/verify"
    ]
    
    for url in test_urls:
        result = model.predict(url)
        print(f"URL: {url}")
        print(f"Prediction: {result['prediction']}")
        print(f"Confidence: {result['confidence']:.3f}")
        print(f"Reasons: {', '.join(result['reasons'])}")
        print("-" * 50)