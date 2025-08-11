import pickle

# Simple model that works with pickle
class SimpleModel:
    def predict(self, features):
        # Simple rule: if URL length > 50, it's suspicious
        if len(features) > 0 and features[0][0] > 50:
            return [1]  # Phishing
        return [0]  # Real
    
    def predict_proba(self, features):
        prediction = self.predict(features)[0]
        if prediction == 1:
            return [[0.3, 0.7]]  # 70% phishing
        return [[0.8, 0.2]]  # 80% real

# Create and save model
model = SimpleModel()
with open('phishing_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Fixed model created and saved!")