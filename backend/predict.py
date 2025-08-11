import json
import logging
import sys
import os
import boto3
import socket
from urllib.parse import urlparse

# Add current directory to path
sys.path.append(os.path.dirname(__file__))

try:
    from simple_ml_model import SimplePhishingModel
    import boto3
    from io import BytesIO
    ML_MODEL_AVAILABLE = True
    S3_BUCKET = 'phishing-detection-website-mvv1e32p'
    MODEL_KEY = 'models/phishing_model.pkl'
except ImportError:
    ML_MODEL_AVAILABLE = False
    
from FeatureExtractor import FeatureExtractor

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

class URLValidator:
    def __init__(self):
        self.timeout = 3
        
    def validate_url_exists(self, url):
        """Check if URL domain resolves (without external requests)"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            if not domain:
                return False, 0
            
            # Try to resolve domain
            socket.gethostbyname(domain)
            return True, 200  # Domain resolves
        except:
            return False, 0
    
    def extract_domain(self, url):
        """Extract domain from URL"""
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except:
            return ""

class AdvancedPhishingDetector:
    def __init__(self):
        self.validator = URLValidator()
        
        # Known legitimate domains
        self.legitimate_domains = {
            'google.com', 'www.google.com', 'amazon.com', 'www.amazon.com',
            'microsoft.com', 'www.microsoft.com', 'apple.com', 'www.apple.com',
            'facebook.com', 'www.facebook.com', 'twitter.com', 'www.twitter.com',
            'linkedin.com', 'www.linkedin.com', 'github.com', 'www.github.com',
            'stackoverflow.com', 'www.stackoverflow.com', 'wikipedia.org', 'www.wikipedia.org',
            'youtube.com', 'www.youtube.com', 'instagram.com', 'www.instagram.com',
            'netflix.com', 'www.netflix.com', 'paypal.com', 'www.paypal.com',
            'ebay.com', 'www.ebay.com'
        }
        
        # Suspicious patterns
        self.phishing_keywords = {
            'secure', 'verify', 'update', 'confirm', 'suspended', 'locked', 'expired',
            'urgent', 'immediate', 'click', 'login', 'signin', 'account', 'bank',
            'paypal', 'amazon', 'microsoft', 'apple', 'google', 'security'
        }
        
        self.suspicious_tlds = {'.tk', '.ml', '.ga', '.cf', '.pw', '.cc', '.info', '.biz'}
        self.legitimate_tlds = {'.com', '.org', '.net', '.edu', '.gov', '.mil'}
        
        # Typosquatting patterns
        self.typosquatting_targets = {
            'google': ['goog1e', 'googIe', 'gooogle', 'googel'],
            'amazon': ['arnazon', 'amazom', 'amazone', 'amaz0n'],
            'microsoft': ['microsft', 'microsooft', 'micr0soft'],
            'paypal': ['paypaI', 'paypaII', 'paipal', 'paypayl'],
            'apple': ['app1e', 'appIe', 'appl3', 'aple']
        }
    
    def comprehensive_analysis(self, url, features):
        """Comprehensive URL analysis with multiple algorithms"""
        
        # URL validation
        url_exists, status_code = self.validator.validate_url_exists(url)
        domain = self.validator.extract_domain(url)
        
        score = 0
        reasons = []
        validation_notes = []
        
        # 1. URL Existence Check (Critical)
        if not url_exists:
            score += 50
            reasons.append("URL domain does not resolve")
            validation_notes.append("Domain resolution failed")
        else:
            validation_notes.append("Domain resolves successfully")
        
        # 2. Domain Legitimacy Check
        if domain in self.legitimate_domains:
            score -= 40
            reasons.append("Known legitimate domain")
        
        # 3. Typosquatting Detection
        for legitimate, variants in self.typosquatting_targets.items():
            if any(variant in domain for variant in variants):
                score += 45
                reasons.append(f"Potential typosquatting of {legitimate}")
                break
        
        # 4. URL Length Analysis
        url_length = len(url)
        if url_length > 150:
            score += 30
            reasons.append("Extremely long URL")
        elif url_length > 100:
            score += 20
            reasons.append("Long URL")
        elif url_length < 20:
            score -= 10
            reasons.append("Short URL")
        
        # 5. Suspicious Keywords
        url_lower = url.lower()
        keyword_count = sum(1 for keyword in self.phishing_keywords if keyword in url_lower)
        if keyword_count >= 3:
            score += 40
            reasons.append(f"Multiple suspicious keywords ({keyword_count})")
        elif keyword_count >= 2:
            score += 25
            reasons.append(f"Suspicious keywords ({keyword_count})")
        elif keyword_count == 1:
            score += 10
            reasons.append("Contains suspicious keyword")
        
        # 6. TLD Analysis
        tld = self._extract_tld(url)
        if tld in self.suspicious_tlds:
            score += 35
            reasons.append(f"Suspicious TLD ({tld})")
        elif tld in self.legitimate_tlds:
            score -= 15
            reasons.append(f"Legitimate TLD ({tld})")
        
        # 7. Protocol Analysis
        if url.startswith('https://'):
            score -= 10
            reasons.append("Uses HTTPS")
        elif url.startswith('http://'):
            score += 15
            reasons.append("Uses HTTP (insecure)")
        
        # 8. Subdomain Analysis
        subdomain_count = domain.count('.') - 1 if domain else 0
        if subdomain_count >= 3:
            score += 25
            reasons.append(f"Many subdomains ({subdomain_count})")
        elif subdomain_count >= 2:
            score += 15
            reasons.append(f"Multiple subdomains ({subdomain_count})")
        
        # 9. Special Characters
        special_chars = url.count('-') + url.count('_') + url.count('=')
        if special_chars > 10:
            score += 20
            reasons.append("Many special characters")
        elif special_chars > 5:
            score += 10
            reasons.append("Some special characters")
        
        # 10. IP Address Check
        if self._is_ip_address(domain):
            score += 50
            reasons.append("Uses IP address instead of domain")
        
        # Final prediction logic
        if score >= 40:
            prediction = 1  # Phishing
            confidence = min(0.95, 0.6 + (score / 100))
        elif score <= -20:
            prediction = 0  # Legitimate
            confidence = min(0.95, 0.8 + abs(score) / 100)
        elif score >= 20:
            prediction = 1  # Likely phishing
            confidence = 0.7 + (score / 100)
        else:
            prediction = 0  # Likely legitimate
            confidence = 0.75
        
        return {
            'prediction': prediction,
            'confidence': min(confidence, 0.99),
            'score': score,
            'reasons': reasons[:4],  # Top 4 reasons
            'url_exists': url_exists,
            'status_code': status_code,
            'domain': domain,
            'validation_notes': validation_notes,
            'model_type': 'Advanced Multi-Algorithm Analysis'
        }
    
    def _extract_tld(self, url):
        domain = self.validator.extract_domain(url)
        parts = domain.split('.')
        if len(parts) >= 2:
            return '.' + parts[-1]
        return ''
    
    def _is_ip_address(self, domain):
        """Check if domain is an IP address"""
        import re
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        return bool(re.match(ip_pattern, domain))

def lambda_handler(event, context):
    # Handle OPTIONS preflight request
    if event.get('httpMethod') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                'Access-Control-Allow-Methods': 'POST,OPTIONS,GET',
                'Access-Control-Max-Age': '86400'
            },
            'body': ''
        }

def detect_handler(event, context):
    """Main Lambda handler with ML model integration"""
    
    headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
        'Access-Control-Allow-Methods': 'POST,OPTIONS,GET',
        'Access-Control-Max-Age': '86400',
        'Content-Type': 'application/json'
    }
    
    try:
        if event.get('httpMethod') == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps({'message': 'CORS preflight'})
            }
        
        if 'body' not in event:
            raise ValueError("No body in request")
            
        body = json.loads(event['body'])
        url = body.get('url')
        
        if not url:
            raise ValueError("URL parameter is required")
        
        logger.info(f"Analyzing URL: {url}")
        
        # Try ML model first, fallback to rule-based
        if ML_MODEL_AVAILABLE:
            try:
                # Load ML model from S3
                s3_client = boto3.client('s3')
                response = s3_client.get_object(Bucket=S3_BUCKET, Key=MODEL_KEY)
                model_data = response['Body'].read()
                
                # Save temporarily and load
                with open('/tmp/temp_model.pkl', 'wb') as f:
                    f.write(model_data)
                
                model = SimplePhishingModel.load_model('/tmp/temp_model.pkl')
                result = model.predict(url)
                
                logger.info(f"ML Prediction: {result['prediction']}, Confidence: {result['confidence']:.3f}")
                
                response_body = {
                    'prediction': result['prediction'],
                    'confidence': float(result['confidence']),
                    'url': url,
                    'analysis_score': result.get('analysis_score', result['confidence']),
                    'reasons': result.get('reasons', []),
                    'features_extracted': result.get('features_extracted', 10),
                    'engine_type': result.get('engine_type', 'AI Security Engine'),
                    'model_type': 'Machine Learning'
                }
                
                return {
                    'statusCode': 200,
                    'headers': headers,
                    'body': json.dumps(response_body)
                }
                
            except Exception as ml_error:
                logger.warning(f"ML model failed, using fallback: {str(ml_error)}")
        
        # Fallback to rule-based analysis
        feature_extractor = FeatureExtractor()
        detector = AdvancedPhishingDetector()
        
        # Extract features
        features = feature_extractor.extract_features(url)
        
        # Comprehensive analysis
        result = detector.comprehensive_analysis(url, features)
        
        # Convert to human-readable format
        prediction_text = "Phishing" if result['prediction'] == 1 else "Legitimate"
        
        logger.info(f"Rule-based Prediction: {prediction_text}, Confidence: {result['confidence']:.3f}")
        
        # Enhanced response
        response_body = {
            'prediction': prediction_text,
            'confidence': float(result['confidence']),
            'url': url,
            'url_exists': result.get('url_exists', True),
            'status_code': result.get('status_code', 200),
            'domain': result.get('domain', ''),
            'analysis_score': result['score'],
            'reasons': result['reasons'],
            'validation_notes': result.get('validation_notes', []),
            'features_extracted': len(features),
            'engine_type': 'Advanced Security Engine',
            'model_type': result.get('model_type', 'Advanced Multi-Algorithm Analysis')
        }
        
        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps(response_body)
        }
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({
                'error': 'Internal server error',
                'message': str(e)
            })
        }