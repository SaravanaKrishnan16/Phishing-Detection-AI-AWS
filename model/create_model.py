import pickle
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from FeatureExtractor import FeatureExtractor

class PhishingModel:
    def __init__(self):
        self.weights = [
            0.1, 0.05, 0.08, 0.03, 0.02, 0.04, 0.06, 0.09, 0.03, 0.15,  # URL features
            0.12, 0.08, 0.2, 0.18, -0.1, 0.07, 0.05, 0.06, 0.04, 0.15,  # Domain features
            0.03, 0.02, 0.08, 0.04, 0.06, 0.03, 0.05, 0.1, 0.07, 0.08   # Path/query features
        ]
        self.threshold = 0.5
    
    def predict(self, features_list):
        predictions = []
        for features in features_list:
            score = sum(f * w for f, w in zip(features, self.weights))
            predictions.append(1 if score > self.threshold else 0)
        return predictions
    
    def predict_proba(self, features_list):
        probabilities = []
        for features in features_list:
            score = sum(f * w for f, w in zip(features, self.weights))
            prob_phishing = 1 / (1 + 2.718 ** (-score))  # sigmoid
            probabilities.append([1 - prob_phishing, prob_phishing])
        return probabilities

# Test the model
extractor = FeatureExtractor()

# Test URLs
test_urls = [
    'https://www.google.com',
    'http://secure-paypal-update.suspicious-domain.tk'
]

model = PhishingModel()

print("Testing model:")
for url in test_urls:
    features = extractor.extract_features(url)
    prediction = model.predict([features])[0]
    prob = model.predict_proba([features])[0]
    result = "Phishing" if prediction == 1 else "Legitimate"
    confidence = max(prob)
    print(f"URL: {url}")
    print(f"Prediction: {result} (confidence: {confidence:.3f})")
    print()

# Save the model
with open('phishing_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Model saved as phishing_model.pkl")