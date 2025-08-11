import os
import zipfile
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder
import joblib

def extract_archive():
    """Extract the archive.zip file"""
    current_dir = os.getcwd()
    archive_path = os.path.join(current_dir, 'archive.zip')
    
    if not os.path.exists(archive_path):
        # Check parent directory
        parent_dir = os.path.dirname(current_dir)
        archive_path = os.path.join(parent_dir, 'archive.zip')
        
        if not os.path.exists(archive_path):
            print("❌ archive.zip not found!")
            print("Please place archive.zip in the current directory or parent directory")
            return None
    
    print(f"📦 Extracting {archive_path}...")
    
    extract_dir = os.path.join(current_dir, 'extracted_dataset')
    os.makedirs(extract_dir, exist_ok=True)
    
    try:
        with zipfile.ZipFile(archive_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        print(f"✅ Extracted to: {extract_dir}")
        return extract_dir
    
    except Exception as e:
        print(f"❌ Error extracting archive: {e}")
        return None

def find_csv_files(extract_dir):
    """Find CSV files in extracted directory"""
    csv_files = []
    
    for root, dirs, files in os.walk(extract_dir):
        for file in files:
            if file.endswith('.csv'):
                csv_files.append(os.path.join(root, file))
    
    return csv_files

def load_phishing_dataset(csv_path):
    """Load and preprocess phishing dataset"""
    print(f"📊 Loading dataset: {os.path.basename(csv_path)}")
    
    try:
        df = pd.read_csv(csv_path)
        print(f"Dataset shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        
        # Find target column
        target_candidates = [
            'class', 'Class', 'label', 'Label', 'target', 'Target',
            'result', 'Result', 'phishing', 'Phishing', 'legitimate',
            'Legitimate', 'status', 'Status'
        ]
        
        target_col = None
        for col in target_candidates:
            if col in df.columns:
                target_col = col
                break
        
        if target_col is None:
            # Use last column
            target_col = df.columns[-1]
            print(f"Using last column as target: {target_col}")
        
        # Separate features and target
        X = df.drop(columns=[target_col])
        y = df[target_col]
        
        print(f"Target column: {target_col}")
        print(f"Unique target values: {y.unique()}")
        
        # Handle categorical target
        le = LabelEncoder()
        if y.dtype == 'object' or len(y.unique()) <= 10:
            y_encoded = le.fit_transform(y)
            print(f"Encoded classes: {dict(zip(le.classes_, range(len(le.classes_))))}")
        else:
            y_encoded = y
            le = None
        
        # Handle missing values
        X = X.fillna(X.median())
        
        # Select numeric columns
        numeric_cols = X.select_dtypes(include=[np.number]).columns
        X_numeric = X[numeric_cols]
        
        print(f"Features shape: {X_numeric.shape}")
        print(f"Target distribution: {np.bincount(y_encoded)}")
        
        return X_numeric, y_encoded, le, list(X_numeric.columns)
        
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return None, None, None, None

def train_ensemble_model(X, y, feature_names):
    """Train ensemble model for phishing detection"""
    print("\n🤖 Training ensemble model...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train multiple models
    models = {
        'RandomForest': RandomForestClassifier(
            n_estimators=200, max_depth=15, min_samples_split=5,
            random_state=42, n_jobs=-1
        ),
        'GradientBoosting': GradientBoostingClassifier(
            n_estimators=100, learning_rate=0.1, max_depth=6,
            random_state=42
        )
    }
    
    best_model = None
    best_accuracy = 0
    best_name = ""
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"{name} Accuracy: {accuracy:.4f}")
        
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_model = model
            best_name = name
    
    print(f"\n🏆 Best Model: {best_name} (Accuracy: {best_accuracy:.4f})")
    
    # Final evaluation
    y_pred_final = best_model.predict(X_test)
    print("\n📈 Classification Report:")
    print(classification_report(y_test, y_pred_final, target_names=['Legitimate', 'Phishing']))
    
    return best_model, best_accuracy, best_name

def create_sagemaker_package(model, accuracy, model_name, label_encoder, feature_names):
    """Create SageMaker deployment package"""
    print("\n📦 Creating SageMaker package...")
    
    model_package = {
        'model': model,
        'accuracy': accuracy,
        'model_name': model_name,
        'label_encoder': label_encoder,
        'feature_names': feature_names,
        'n_features': len(feature_names),
        'model_type': f'Dataset_Trained_{model_name}'
    }
    
    # Save model package
    joblib.dump(model_package, 'dataset_model.joblib')
    print("✅ Model package saved: dataset_model.joblib")
    
    return model_package

def main():
    print("🚀 Phishing Detection Dataset Training")
    print("=" * 50)
    
    # Extract archive
    extract_dir = extract_archive()
    if extract_dir is None:
        return
    
    # Find CSV files
    csv_files = find_csv_files(extract_dir)
    
    if not csv_files:
        print("❌ No CSV files found in archive!")
        return
    
    print(f"📁 Found {len(csv_files)} CSV file(s):")
    for i, csv_file in enumerate(csv_files):
        print(f"  {i+1}. {os.path.basename(csv_file)}")
    
    # Use first CSV file (or largest one)
    main_csv = max(csv_files, key=os.path.getsize)
    print(f"\n📊 Using: {os.path.basename(main_csv)}")
    
    # Load dataset
    X, y, label_encoder, feature_names = load_phishing_dataset(main_csv)
    
    if X is None:
        return
    
    # Train model
    model, accuracy, model_name = train_ensemble_model(X, y, feature_names)
    
    # Create SageMaker package
    model_package = create_sagemaker_package(
        model, accuracy, model_name, label_encoder, feature_names
    )
    
    print(f"\n🎉 Training completed successfully!")
    print(f"📊 Final Accuracy: {accuracy:.4f}")
    print(f"🤖 Model Type: {model_name}")
    print(f"💾 Ready for SageMaker deployment!")

if __name__ == "__main__":
    main()