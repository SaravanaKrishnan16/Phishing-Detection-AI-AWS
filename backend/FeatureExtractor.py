import re
import urllib.parse
from urllib.parse import urlparse
import socket
import logging

logger = logging.getLogger(__name__)

class FeatureExtractor:
    """Extract features from URLs for phishing detection"""
    
    def __init__(self):
        # Suspicious keywords commonly found in phishing URLs
        self.suspicious_keywords = [
            'secure', 'account', 'update', 'confirm', 'login', 'signin', 'bank',
            'paypal', 'amazon', 'microsoft', 'apple', 'google', 'verify', 'suspended'
        ]
        
        # Legitimate TLDs
        self.legitimate_tlds = [
            '.com', '.org', '.net', '.edu', '.gov', '.mil', '.int'
        ]
    
    def extract_features(self, url):
        """Extract all features from a URL"""
        try:
            parsed_url = urlparse(url)
            features = []
            
            # URL-based features
            features.extend(self._extract_url_features(url, parsed_url))
            
            # Domain-based features
            features.extend(self._extract_domain_features(parsed_url))
            
            # Path-based features
            features.extend(self._extract_path_features(parsed_url))
            
            # Query-based features
            features.extend(self._extract_query_features(parsed_url))
            
            return features
            
        except Exception as e:
            logger.error(f"Error extracting features from {url}: {str(e)}")
            # Return default features if extraction fails
            return [0] * 30
    
    def _extract_url_features(self, url, parsed_url):
        """Extract basic URL features"""
        features = []
        
        # 1. URL length
        features.append(len(url))
        
        # 2. Number of dots in URL
        features.append(url.count('.'))
        
        # 3. Number of hyphens in URL
        features.append(url.count('-'))
        
        # 4. Number of underscores in URL
        features.append(url.count('_'))
        
        # 5. Number of slashes in URL
        features.append(url.count('/'))
        
        # 6. Number of question marks
        features.append(url.count('?'))
        
        # 7. Number of equal signs
        features.append(url.count('='))
        
        # 8. Number of at symbols
        features.append(url.count('@'))
        
        # 9. Number of ampersands
        features.append(url.count('&'))
        
        # 10. Has HTTPS (1 if https, 0 if http)
        features.append(1 if parsed_url.scheme == 'https' else 0)
        
        return features
    
    def _extract_domain_features(self, parsed_url):
        """Extract domain-based features"""
        features = []
        domain = parsed_url.netloc.lower()
        
        # 11. Domain length
        features.append(len(domain))
        
        # 12. Number of subdomains
        subdomains = domain.split('.')
        features.append(len(subdomains) - 2 if len(subdomains) > 2 else 0)
        
        # 13. Has suspicious keywords in domain
        has_suspicious = any(keyword in domain for keyword in self.suspicious_keywords)
        features.append(1 if has_suspicious else 0)
        
        # 14. Has IP address instead of domain
        has_ip = self._is_ip_address(domain)
        features.append(1 if has_ip else 0)
        
        # 15. Has legitimate TLD
        has_legit_tld = any(domain.endswith(tld) for tld in self.legitimate_tlds)
        features.append(1 if has_legit_tld else 0)
        
        # 16. Number of digits in domain
        features.append(sum(c.isdigit() for c in domain))
        
        # 17. Domain has hyphens
        features.append(1 if '-' in domain else 0)
        
        return features
    
    def _extract_path_features(self, parsed_url):
        """Extract path-based features"""
        features = []
        path = parsed_url.path.lower()
        
        # 18. Path length
        features.append(len(path))
        
        # 19. Number of directories in path
        directories = [d for d in path.split('/') if d]
        features.append(len(directories))
        
        # 20. Has suspicious keywords in path
        has_suspicious = any(keyword in path for keyword in self.suspicious_keywords)
        features.append(1 if has_suspicious else 0)
        
        # 21. Path has file extension
        has_extension = '.' in path.split('/')[-1] if path.split('/') else False
        features.append(1 if has_extension else 0)
        
        # 22. Number of parameters in path
        features.append(path.count('='))
        
        return features
    
    def _extract_query_features(self, parsed_url):
        """Extract query string features"""
        features = []
        query = parsed_url.query.lower()
        
        # 23. Query string length
        features.append(len(query))
        
        # 24. Number of parameters in query
        params = query.split('&') if query else []
        features.append(len(params))
        
        # 25. Has suspicious keywords in query
        has_suspicious = any(keyword in query for keyword in self.suspicious_keywords)
        features.append(1 if has_suspicious else 0)
        
        # 26. Has encoded characters
        has_encoded = '%' in query
        features.append(1 if has_encoded else 0)
        
        # 27. Query has email-like pattern
        has_email = '@' in query and '.' in query
        features.append(1 if has_email else 0)
        
        # Additional features for better accuracy
        # 28. URL entropy (measure of randomness)
        features.append(self._calculate_entropy(parsed_url.netloc))
        
        # 29. Has port number
        has_port = parsed_url.port is not None
        features.append(1 if has_port else 0)
        
        # 30. Ratio of digits to total characters
        total_chars = len(parsed_url.netloc)
        digit_ratio = sum(c.isdigit() for c in parsed_url.netloc) / total_chars if total_chars > 0 else 0
        features.append(digit_ratio)
        
        return features
    
    def _is_ip_address(self, domain):
        """Check if domain is an IP address"""
        try:
            socket.inet_aton(domain)
            return True
        except socket.error:
            return False
    
    def _calculate_entropy(self, text):
        """Calculate Shannon entropy of text"""
        if not text:
            return 0
        
        from collections import Counter
        import math
        
        counts = Counter(text)
        length = len(text)
        
        entropy = 0
        for count in counts.values():
            probability = count / length
            entropy -= probability * math.log2(probability)
        
        return entropy
    
    def get_feature_names(self):
        """Return list of feature names for debugging"""
        return [
            'url_length', 'num_dots', 'num_hyphens', 'num_underscores', 'num_slashes',
            'num_question_marks', 'num_equals', 'num_at_symbols', 'num_ampersands', 'has_https',
            'domain_length', 'num_subdomains', 'has_suspicious_domain', 'has_ip_address', 'has_legit_tld',
            'num_digits_domain', 'domain_has_hyphens', 'path_length', 'num_directories', 'has_suspicious_path',
            'path_has_extension', 'num_params_path', 'query_length', 'num_query_params', 'has_suspicious_query',
            'has_encoded_chars', 'query_has_email', 'domain_entropy', 'has_port', 'digit_ratio'
        ]