import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, matthews_corrcoef, confusion_matrix, roc_curve
from imblearn.over_sampling import SMOTE
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import warnings
warnings.filterwarnings('ignore')

class PhishingDetectionPipeline:
    def __init__(self, random_state=42):
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.best_model = None
        self.feature_names = None
        
    def load_and_preprocess_data(self, data_path):
        """Load and preprocess the phishing dataset"""
        # Load dataset
        df = pd.read_csv(data_path)
        
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Handle missing values
        df = df.fillna(df.median(numeric_only=True))
        df = df.fillna(df.mode().iloc[0])
        
        # Feature engineering
        df = self.engineer_features(df)
        
        # Separate features and target
        X = df.drop(['class', 'url'], axis=1, errors='ignore')
        y = df['class'] if 'class' in df.columns else df.iloc[:, -1]
        
        # Encode target variable
        y = self.label_encoder.fit_transform(y)
        
        # Handle outliers using IQR method
        X = self.remove_outliers(X)
        
        # Store feature names
        self.feature_names = X.columns.tolist()
        
        return X, y
    
    def engineer_features(self, df):
        """Engineer additional phishing detection features"""
        if 'url' in df.columns:
            # URL length
            df['url_length'] = df['url'].str.len()
            
            # Presence of @ symbol
            df['has_at_symbol'] = df['url'].str.contains('@').astype(int)
            
            # Number of subdomains
            df['subdomain_count'] = df['url'].str.count('\.') - 1
            df['excessive_subdomains'] = (df['subdomain_count'] > 3).astype(int)
            
            # Hexadecimal encoding
            df['has_hex_encoding'] = df['url'].str.contains('%[0-9a-fA-F]{2}').astype(int)
            
            # Number of digits
            df['digit_count'] = df['url'].str.count(r'\d')
            
            # HTTPS usage
            df['is_https'] = df['url'].str.startswith('https').astype(int)
            
            # Special characters count
            df['special_char_count'] = df['url'].str.count(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\?]')
            
        return df
    
    def remove_outliers(self, X):
        """Remove outliers using IQR method"""
        Q1 = X.quantile(0.25)
        Q3 = X.quantile(0.75)
        IQR = Q3 - Q1
        
        # Define outlier bounds
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        # Remove outliers
        mask = ~((X < lower_bound) | (X > upper_bound)).any(axis=1)
        return X[mask]
    
    def prepare_models(self):
        """Initialize all models with hyperparameter grids"""
        models = {
            'Logistic Regression': {
                'model': LogisticRegression(random_state=self.random_state, max_iter=1000),
                'params': {'C': [0.1, 1, 10], 'penalty': ['l1', 'l2'], 'solver': ['liblinear']}
            },
            'Decision Tree': {
                'model': DecisionTreeClassifier(random_state=self.random_state),
                'params': {'max_depth': [5, 10, 15], 'min_samples_split': [2, 5, 10]}
            },
            'Random Forest': {
                'model': RandomForestClassifier(random_state=self.random_state),
                'params': {'n_estimators': [50, 100, 200], 'max_depth': [5, 10, 15]}
            },
            'Gradient Boosting': {
                'model': GradientBoostingClassifier(random_state=self.random_state),
                'params': {'n_estimators': [50, 100], 'learning_rate': [0.1, 0.2], 'max_depth': [3, 5]}
            },
            'SVM': {
                'model': SVC(random_state=self.random_state, probability=True),
                'params': {'C': [0.1, 1, 10], 'kernel': ['rbf', 'linear']}
            },
            'KNN': {
                'model': KNeighborsClassifier(),
                'params': {'n_neighbors': [3, 5, 7], 'weights': ['uniform', 'distance']}
            },
            'Naive Bayes': {
                'model': GaussianNB(),
                'params': {}
            },
            'Neural Network': {
                'model': MLPClassifier(random_state=self.random_state, max_iter=500),
                'params': {'hidden_layer_sizes': [(50,), (100,), (50, 50)], 'alpha': [0.001, 0.01]}
            }
        }
        return models
    
    def train_and_evaluate(self, X, y):
        """Train and evaluate all models"""
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=self.random_state, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Handle class imbalance with SMOTE
        smote = SMOTE(random_state=self.random_state)
        X_train_balanced, y_train_balanced = smote.fit_resample(X_train_scaled, y_train)
        
        # Initialize models
        models = self.prepare_models()
        results = {}
        
        # K-fold cross validation
        kfold = StratifiedKFold(n_splits=10, shuffle=True, random_state=self.random_state)
        
        for name, model_info in models.items():
            print(f"Training {name}...")
            
            # Grid search for hyperparameter tuning
            if model_info['params']:
                grid_search = GridSearchCV(
                    model_info['model'], 
                    model_info['params'], 
                    cv=5, 
                    scoring='f1',
                    n_jobs=-1
                )
                grid_search.fit(X_train_balanced, y_train_balanced)
                best_model = grid_search.best_estimator_
            else:
                best_model = model_info['model']
                best_model.fit(X_train_balanced, y_train_balanced)
            
            # Cross validation
            cv_scores = cross_val_score(best_model, X_train_balanced, y_train_balanced, cv=kfold, scoring='f1')
            
            # Predictions
            y_pred = best_model.predict(X_test_scaled)
            y_pred_proba = best_model.predict_proba(X_test_scaled)[:, 1] if hasattr(best_model, 'predict_proba') else y_pred
            
            # Calculate metrics
            results[name] = {
                'model': best_model,
                'accuracy': accuracy_score(y_test, y_pred),
                'precision': precision_score(y_test, y_pred),
                'recall': recall_score(y_test, y_pred),
                'f1_score': f1_score(y_test, y_pred),
                'roc_auc': roc_auc_score(y_test, y_pred_proba),
                'mcc': matthews_corrcoef(y_test, y_pred),
                'cv_f1_mean': cv_scores.mean(),
                'cv_f1_std': cv_scores.std(),
                'y_pred': y_pred,
                'y_pred_proba': y_pred_proba,
                'y_test': y_test
            }
        
        return results, X_test_scaled
    
    def plot_results(self, results):
        """Plot confusion matrices and ROC curves"""
        # Sort models by F1 score
        sorted_models = sorted(results.items(), key=lambda x: x[1]['f1_score'], reverse=True)
        
        # Plot confusion matrices for top 3 models
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        for i, (name, result) in enumerate(sorted_models[:3]):
            cm = confusion_matrix(result['y_test'], result['y_pred'])
            sns.heatmap(cm, annot=True, fmt='d', ax=axes[i], cmap='Blues')
            axes[i].set_title(f'{name}\nF1: {result["f1_score"]:.3f}')
            axes[i].set_xlabel('Predicted')
            axes[i].set_ylabel('Actual')
        plt.tight_layout()
        plt.savefig('confusion_matrices.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Plot ROC curves
        plt.figure(figsize=(10, 8))
        for name, result in results.items():
            if hasattr(result['model'], 'predict_proba'):
                fpr, tpr, _ = roc_curve(result['y_test'], result['y_pred_proba'])
                plt.plot(fpr, tpr, label=f"{name} (AUC: {result['roc_auc']:.3f})")
        
        plt.plot([0, 1], [0, 1], 'k--', label='Random')
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curves Comparison')
        plt.legend()
        plt.grid(True)
        plt.savefig('roc_curves.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def select_best_model(self, results):
        """Select best model based on F1-score and ROC-AUC"""
        best_model_name = max(results.keys(), key=lambda k: (results[k]['f1_score'] + results[k]['roc_auc']) / 2)
        self.best_model = results[best_model_name]['model']
        
        print(f"\nBest Model: {best_model_name}")
        print(f"F1-Score: {results[best_model_name]['f1_score']:.4f}")
        print(f"ROC-AUC: {results[best_model_name]['roc_auc']:.4f}")
        print(f"Recall: {results[best_model_name]['recall']:.4f}")
        
        return best_model_name, self.best_model
    
    def save_model(self, model_path='best_phishing_model.pkl'):
        """Save the best model and preprocessing components"""
        model_package = {
            'model': self.best_model,
            'scaler': self.scaler,
            'label_encoder': self.label_encoder,
            'feature_names': self.feature_names
        }
        joblib.dump(model_package, model_path)
        print(f"Model saved to {model_path}")
    
    def predict(self, url_features):
        """Predict function for deployment"""
        if isinstance(url_features, dict):
            # Convert single URL features to DataFrame
            df = pd.DataFrame([url_features])
        else:
            df = url_features
        
        # Apply same preprocessing
        df_processed = self.engineer_features(df)
        
        # Select only training features
        X = df_processed[self.feature_names]
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Make prediction
        prediction = self.best_model.predict(X_scaled)
        probability = self.best_model.predict_proba(X_scaled)[:, 1] if hasattr(self.best_model, 'predict_proba') else prediction
        
        # Convert to readable format
        result = "Phishing" if prediction[0] == 1 else "Legitimate"
        confidence = float(probability[0]) if hasattr(self.best_model, 'predict_proba') else float(prediction[0])
        
        return {
            'prediction': result,
            'confidence': confidence,
            'probability': confidence
        }

def main():
    # Initialize pipeline
    pipeline = PhishingDetectionPipeline()
    
    # Load and preprocess data (replace with your dataset path)
    print("Loading and preprocessing data...")
    X, y = pipeline.load_and_preprocess_data('phishing_dataset.csv')
    
    # Train and evaluate models
    print("Training and evaluating models...")
    results, X_test = pipeline.train_and_evaluate(X, y)
    
    # Display results
    print("\n" + "="*80)
    print("MODEL EVALUATION RESULTS")
    print("="*80)
    for name, result in results.items():
        print(f"\n{name}:")
        print(f"  Accuracy:  {result['accuracy']:.4f}")
        print(f"  Precision: {result['precision']:.4f}")
        print(f"  Recall:    {result['recall']:.4f}")
        print(f"  F1-Score:  {result['f1_score']:.4f}")
        print(f"  ROC-AUC:   {result['roc_auc']:.4f}")
        print(f"  MCC:       {result['mcc']:.4f}")
        print(f"  CV F1:     {result['cv_f1_mean']:.4f} ± {result['cv_f1_std']:.4f}")
    
    # Plot results
    pipeline.plot_results(results)
    
    # Select and save best model
    best_name, best_model = pipeline.select_best_model(results)
    pipeline.save_model()
    
    return pipeline

if __name__ == "__main__":
    pipeline = main()