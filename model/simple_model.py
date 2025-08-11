import pickle
import random

# Create a simple mock model for demonstration
class SimplePhishingModel:
    def predict(self, features):
        # Simple rule-based prediction for demo
        url_length = features[0][0] if features and len(features[0]) > 0 else 50
        has_suspicious = features[0][12] if features and len(features[0]) > 12 else 0
        
        # Simple logic: long URLs or suspicious keywords = phishing
        if url_length > 100 or has_suspicious:
            return [1]  # Phishing
        return [0]  # Legitimate
    
    def predict_proba(self, features):
        prediction = self.predict(features)[0]
        if prediction == 1:
            return [[0.2, 0.8]]  # 80% confidence phishing
        return [[0.9, 0.1]]  # 90% confidence legitimate

# Create and save the model
model = SimplePhishingModel()

with open('phishing_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Simple model created and saved as phishing_model.pkl")