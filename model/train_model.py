"""
Training script for phishing detection model
This creates a simple model for demonstration purposes.
In production, you would train on a real phishing dataset.
"""

import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import sys
import os

# Add backend to path to import FeatureExtractor
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from FeatureExtractor import FeatureExtractor

def generate_sample_data():
    """Generate sample training data for demonstration"""
    
    # Sample legitimate URLs
    legitimate_urls = [
        'https://www.google.com',
        'https://www.amazon.com',
        'https://www.microsoft.com',
        'https://www.github.com',
        'https://www.stackoverflow.com',
        'https://www.wikipedia.org',
        'https://www.youtube.com',
        'https://www.linkedin.com',
        'https://www.facebook.com',
        'https://www.twitter.com'
    ]
    
    # Sample phishing URLs (simulated)
    phishing_urls = [
        'http://secure-paypal-update.suspicious-domain.tk',
        'https://amazon-security-alert.fake-site.ml',
        'http://microsoft-account-verify.phishing.ga',
        'https://google-security-check.malicious.cf',
        'http://bank-account-suspended.fake-bank.tk',
        'https://apple-id-locked.suspicious.ml',
        'http://facebook-security-alert.phishing.ga',
        'https://instagram-verify-account.fake.cf',
        'http://twitter-account-suspended.malicious.tk',
        'https://linkedin-security-update.phishing.ml'
    ]
    
    # Extract features
    extractor = FeatureExtractor()
    
    X = []
    y = []
    
    # Process legitimate URLs
    for url in legitimate_urls:
        features = extractor.extract_features(url)
        X.append(features)
        y.append(0)  # 0 = legitimate
    
    # Process phishing URLs
    for url in phishing_urls:
        features = extractor.extract_features(url)
        X.append(features)
        y.append(1)  # 1 = phishing
    
    return np.array(X), np.array(y)

def train_model():
    """Train the phishing detection model"""
    
    print("Generating sample training data...")
    X, y = generate_sample_data()
    
    print(f"Dataset shape: {X.shape}")
    print(f"Legitimate URLs: {sum(y == 0)}")
    print(f"Phishing URLs: {sum(y == 1)}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )
    
    # Train model
    print("Training Random Forest model...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        class_weight='balanced'
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Model Accuracy: {accuracy:.3f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Phishing']))
    
    # Feature importance
    extractor = FeatureExtractor()
    feature_names = extractor.get_feature_names()
    feature_importance = model.feature_importances_
    
    print("\nTop 10 Most Important Features:")
    importance_pairs = list(zip(feature_names, feature_importance))
    importance_pairs.sort(key=lambda x: x[1], reverse=True)
    
    for i, (feature, importance) in enumerate(importance_pairs[:10]):
        print(f"{i+1}. {feature}: {importance:.4f}")
    
    return model

def save_model(model, filename='phishing_model.pkl'):
    """Save the trained model"""
    with open(filename, 'wb') as f:
        pickle.dump(model, f)
    print(f"Model saved as {filename}")

if __name__ == "__main__":
    print("=== Phishing Detection Model Training ===")
    
    # Train model
    model = train_model()
    
    # Save model
    save_model(model)
    
    print("\nTraining completed successfully!")
    print("Upload the phishing_model.pkl file to your S3 model bucket.")