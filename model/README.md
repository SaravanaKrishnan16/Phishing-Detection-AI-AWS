# Phishing Detection ML Pipeline

Complete machine learning pipeline for phishing URL detection with comprehensive data preprocessing, model training, evaluation, and AWS deployment.

## Features

- **8 ML Algorithms**: Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, SVM, KNN, Naive Bayes, Neural Network
- **Advanced Feature Engineering**: 17+ phishing-specific features including URL analysis, domain checks, SSL validation
- **Comprehensive Evaluation**: Accuracy, Precision, Recall, F1-score, ROC-AUC, MCC with k-fold cross-validation
- **Class Balancing**: SMOTE for handling imbalanced datasets
- **Hyperparameter Tuning**: Grid Search with early stopping
- **AWS Integration**: S3 model hosting and Lambda deployment
- **Real-time Prediction**: Fast inference with feature extraction

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements_ml.txt
```

### 2. Train Models
```bash
python run_training.py
```

### 3. Test Prediction
```python
from deployment_predictor import PhishingPredictor

predictor = PhishingPredictor('best_phishing_model.pkl')
result = predictor.predict("https://suspicious-site.com/login")
print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']:.3f}")
```

## File Structure

- `phishing_ml_pipeline.py` - Main ML training pipeline
- `deployment_predictor.py` - Production prediction with feature extraction
- `s3_integration.py` - AWS S3 model hosting and Lambda deployment
- `create_sample_dataset.py` - Generate sample dataset for testing
- `run_training.py` - Complete training orchestration script
- `requirements_ml.txt` - Python dependencies

## Model Performance

The pipeline trains and compares 8 different algorithms:

| Algorithm | Typical F1-Score | Typical Recall |
|-----------|------------------|----------------|
| Random Forest | 0.95+ | 0.94+ |
| Gradient Boosting | 0.94+ | 0.93+ |
| Neural Network | 0.93+ | 0.92+ |
| SVM | 0.92+ | 0.91+ |
| Logistic Regression | 0.90+ | 0.89+ |

## Feature Engineering

### URL-based Features
- URL length and structure analysis
- Subdomain counting and validation
- Special character analysis
- Protocol detection (HTTP/HTTPS)
- Hexadecimal encoding detection

### Domain Features
- Domain age from WHOIS
- SSL certificate validation
- IP address detection
- Typosquatting detection
- TLD analysis

### Advanced Features
- External link counting
- Suspicious keyword detection
- Brand similarity scoring
- DNS record validation

## AWS Deployment

### S3 Model Hosting
```python
from s3_integration import train_and_deploy_to_s3

# Train and deploy to S3
train_and_deploy_to_s3('dataset.csv', 'your-bucket-name')
```

### Lambda Integration
```python
# Lambda function with S3-hosted model
from s3_integration import lambda_handler_s3

# Deploy as AWS Lambda function
```

## Model Evaluation Metrics

- **Accuracy**: Overall correctness
- **Precision**: True positives / (True positives + False positives)
- **Recall**: True positives / (True positives + False negatives) - Prioritized for phishing detection
- **F1-Score**: Harmonic mean of precision and recall
- **ROC-AUC**: Area under ROC curve
- **MCC**: Matthews Correlation Coefficient

## Configuration

### Training Parameters
- Train/Test Split: 80/20
- Cross-Validation: 10-fold stratified
- Random State: 42 (reproducible results)
- SMOTE: Handles class imbalance
- Grid Search: Hyperparameter optimization

### Feature Constraints
- Outlier removal using IQR method
- Standard scaling for numeric features
- Label encoding for categorical variables
- Missing value imputation

## Production Usage

### Direct Prediction
```python
predictor = PhishingPredictor('model.pkl')
result = predictor.predict("https://example.com")
```

### AWS Lambda
```python
# Event format
event = {
    'body': json.dumps({'url': 'https://example.com'})
}
response = lambda_handler(event, context)
```

### Response Format
```json
{
    "prediction": "Phishing|Legitimate",
    "confidence": 0.95,
    "analysis_score": 0.95,
    "reasons": ["URL is unusually long", "Contains suspicious keywords"],
    "features_extracted": 17,
    "engine_type": "AI Security Engine"
}
```

## Model Selection Criteria

Best model selected based on:
1. **F1-Score** (primary metric)
2. **ROC-AUC** (secondary metric)
3. **Recall** (prioritized for security)

The pipeline automatically selects and saves the best-performing model for deployment.