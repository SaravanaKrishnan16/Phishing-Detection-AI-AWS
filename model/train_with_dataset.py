import os
import sys
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib

def find_dataset_file():
    """Find the phishing dataset file"""
    current_dir = os.getcwd()
    possible_paths = [
        current_dir,
        os.path.join(current_dir, 'dataset'),
        os.path.join(current_dir, 'data'),
        os.path.join(current_dir, '..', 'dataset'),
        os.path.join(current_dir, '..', 'data')
    ]
    
    possible_filenames = [
        'phishing.csv', 'dataset.csv', 'phishing_dataset.csv',
        'web_phishing.csv', 'data.csv', 'phishing_data.csv',
        'Website Phishing.csv', 'phishing_websites.csv'
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            for filename in possible_filenames:
                filepath = os.path.join(path, filename)
                if os.path.exists(filepath):
                    return filepath
            
            # Check for any CSV file
            try:
                csv_files = [f for f in os.listdir(path) if f.endswith('.csv')]
                if csv_files:
                    return os.path.join(path, csv_files[0])
            except:
                continue
    
    return None

def load_and_prepare_data(filepath):
    """Load and prepare the dataset"""
    print(f"Loading dataset from: {filepath}")
    
    try:
        df = pd.read_csv(filepath)
        print(f"Dataset shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        
        # Find target column
        target_candidates = ['class', 'label', 'target', 'result', 'phishing', 'legitimate', 'Class']
        target_col = None
        
        for col in target_candidates:
            if col in df.columns:
                target_col = col
                break
        
        if target_col is None:
            target_col = df.columns[-1]
            print(f"Using last column as target: {target_col}")
        
        # Separate features and target
        X = df.drop(columns=[target_col])
        y = df[target_col]
        
        # Handle categorical target
        if y.dtype == 'object':
            # Map common phishing labels
            label_mapping = {
                'phishing': 1, 'legitimate': 0, 'legit': 0,
                'bad': 1, 'good': 0, 'malicious': 1, 'benign': 0,
                'fraud': 1, 'safe': 0, 'unsafe': 1, 'secure': 0,
                '1': 1, '0': 0, 1: 1, 0: 0
            }
            
            y = y.map(lambda x: label_mapping.get(str(x).lower(), x))
            y = pd.to_numeric(y, errors='coerce')
        
        # Handle missing values
        X = X.fillna(X.median())
        y = y.fillna(0)
        
        # Select numeric columns only
        numeric_cols = X.select_dtypes(include=[np.number]).columns
        X = X[numeric_cols]
        
        print(f"Features shape: {X.shape}")
        print(f"Target distribution: {np.bincount(y.astype(int))}")
        
        return X, y
        
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return None, None

def train_model(X, y):
    """Train the phishing detection model"""
    print("\nTraining phishing detection model...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train Random Forest model
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Model Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Phishing']))
    
    # Feature importance
    if hasattr(model, 'feature_importances_'):
        feature_importance = pd.DataFrame({
            'feature': X.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nTop 10 Most Important Features:")
        print(feature_importance.head(10))
    
    return model, accuracy

def save_model_package(model, accuracy, feature_names):
    """Save model package for SageMaker"""
    model_package = {
        'model': model,
        'accuracy': accuracy,
        'feature_names': feature_names,
        'model_type': 'RandomForest_Dataset_Trained',
        'n_features': len(feature_names)
    }
    
    # Save model package
    joblib.dump(model_package, 'phishing_model_package.joblib')
    print(f"\nModel package saved: phishing_model_package.joblib")
    
    return model_package

def main():
    print("🚀 Training Phishing Detection Model with Your Dataset")
    print("=" * 60)
    
    # Find dataset
    dataset_path = find_dataset_file()
    
    if dataset_path is None:
        print("❌ No dataset file found!")
        print("Please ensure your CSV dataset is in one of these locations:")
        print("- Current directory")
        print("- ./dataset/ folder")
        print("- ./data/ folder")
        return
    
    # Load data
    X, y = load_and_prepare_data(dataset_path)
    
    if X is None or y is None:
        print("❌ Failed to load dataset!")
        return
    
    # Train model
    model, accuracy = train_model(X, y)
    
    # Save model package
    model_package = save_model_package(model, accuracy, list(X.columns))
    
    print("\n🎉 Training completed successfully!")
    print(f"📊 Final Accuracy: {accuracy:.4f}")
    print(f"💾 Model ready for SageMaker deployment!")

if __name__ == "__main__":
    main()