import boto3
import joblib
import json
from io import BytesIO
import pandas as pd

class S3ModelManager:
    def __init__(self, bucket_name, aws_access_key=None, aws_secret_key=None, region='us-east-1'):
        """Initialize S3 client for model management"""
        self.bucket_name = bucket_name
        
        if aws_access_key and aws_secret_key:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=aws_access_key,
                aws_secret_access_key=aws_secret_key,
                region_name=region
            )
        else:
            # Use default credentials (IAM role, environment variables, etc.)
            self.s3_client = boto3.client('s3', region_name=region)
    
    def upload_model(self, model_path, s3_key='models/phishing_model.pkl'):
        """Upload trained model to S3"""
        try:
            self.s3_client.upload_file(model_path, self.bucket_name, s3_key)
            print(f"Model uploaded to s3://{self.bucket_name}/{s3_key}")
            return True
        except Exception as e:
            print(f"Error uploading model: {str(e)}")
            return False
    
    def download_model(self, s3_key='models/phishing_model.pkl', local_path='downloaded_model.pkl'):
        """Download model from S3"""
        try:
            self.s3_client.download_file(self.bucket_name, s3_key, local_path)
            print(f"Model downloaded from s3://{self.bucket_name}/{s3_key}")
            return local_path
        except Exception as e:
            print(f"Error downloading model: {str(e)}")
            return None
    
    def load_model_from_s3(self, s3_key='models/phishing_model.pkl'):
        """Load model directly from S3 into memory"""
        try:
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=s3_key)
            model_data = response['Body'].read()
            model = joblib.load(BytesIO(model_data))
            print(f"Model loaded from s3://{self.bucket_name}/{s3_key}")
            return model
        except Exception as e:
            print(f"Error loading model from S3: {str(e)}")
            return None
    
    def upload_training_data(self, data_path, s3_key='data/training_data.csv'):
        """Upload training dataset to S3"""
        try:
            self.s3_client.upload_file(data_path, self.bucket_name, s3_key)
            print(f"Training data uploaded to s3://{self.bucket_name}/{s3_key}")
            return True
        except Exception as e:
            print(f"Error uploading training data: {str(e)}")
            return False
    
    def upload_model_metadata(self, metadata, s3_key='models/model_metadata.json'):
        """Upload model metadata (performance metrics, feature names, etc.)"""
        try:
            metadata_json = json.dumps(metadata, indent=2)
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=metadata_json,
                ContentType='application/json'
            )
            print(f"Model metadata uploaded to s3://{self.bucket_name}/{s3_key}")
            return True
        except Exception as e:
            print(f"Error uploading metadata: {str(e)}")
            return False
    
    def get_model_metadata(self, s3_key='models/model_metadata.json'):
        """Get model metadata from S3"""
        try:
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=s3_key)
            metadata = json.loads(response['Body'].read().decode('utf-8'))
            return metadata
        except Exception as e:
            print(f"Error getting metadata: {str(e)}")
            return None

class S3PhishingPredictor:
    """Phishing predictor that loads model from S3"""
    
    def __init__(self, bucket_name, model_s3_key='models/phishing_model.pkl'):
        self.s3_manager = S3ModelManager(bucket_name)
        self.model_package = self.s3_manager.load_model_from_s3(model_s3_key)
        
        if self.model_package:
            self.model = self.model_package['model']
            self.scaler = self.model_package['scaler']
            self.label_encoder = self.model_package['label_encoder']
            self.feature_names = self.model_package['feature_names']
        else:
            raise Exception("Failed to load model from S3")
    
    def predict(self, url):
        """Predict using model loaded from S3"""
        # Import the predictor class
        from deployment_predictor import PhishingPredictor
        
        # Create temporary predictor with loaded model
        temp_predictor = PhishingPredictor.__new__(PhishingPredictor)
        temp_predictor.model = self.model
        temp_predictor.scaler = self.scaler
        temp_predictor.label_encoder = self.label_encoder
        temp_predictor.feature_names = self.feature_names
        
        return temp_predictor.predict(url)

# Lambda function for S3-hosted model
def lambda_handler_s3(event, context):
    """AWS Lambda handler using S3-hosted model"""
    try:
        # Configuration
        BUCKET_NAME = 'your-phishing-model-bucket'
        MODEL_S3_KEY = 'models/phishing_model.pkl'
        
        # Initialize S3 predictor
        predictor = S3PhishingPredictor(BUCKET_NAME, MODEL_S3_KEY)
        
        # Extract URL from event
        body = json.loads(event.get('body', '{}'))
        url = body.get('url', '')
        
        if not url:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': 'URL parameter is required'})
            }
        
        # Make prediction
        result = predictor.predict(url)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(result)
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e)})
        }

# Training pipeline with S3 integration
def train_and_deploy_to_s3(dataset_path, bucket_name):
    """Complete training pipeline with S3 deployment"""
    from phishing_ml_pipeline import PhishingDetectionPipeline
    
    # Initialize pipeline
    pipeline = PhishingDetectionPipeline()
    
    # Load and preprocess data
    print("Loading and preprocessing data...")
    X, y = pipeline.load_and_preprocess_data(dataset_path)
    
    # Train models
    print("Training models...")
    results, X_test = pipeline.train_and_evaluate(X, y)
    
    # Select best model
    best_name, best_model = pipeline.select_best_model(results)
    
    # Save model locally
    model_path = 'best_phishing_model.pkl'
    pipeline.save_model(model_path)
    
    # Upload to S3
    s3_manager = S3ModelManager(bucket_name)
    s3_manager.upload_model(model_path, 'models/phishing_model.pkl')
    
    # Upload training data
    s3_manager.upload_training_data(dataset_path, 'data/training_data.csv')
    
    # Create and upload metadata
    metadata = {
        'best_model': best_name,
        'performance_metrics': {
            'accuracy': float(results[best_name]['accuracy']),
            'precision': float(results[best_name]['precision']),
            'recall': float(results[best_name]['recall']),
            'f1_score': float(results[best_name]['f1_score']),
            'roc_auc': float(results[best_name]['roc_auc']),
            'mcc': float(results[best_name]['mcc'])
        },
        'feature_names': pipeline.feature_names,
        'training_date': pd.Timestamp.now().isoformat(),
        'model_version': '1.0'
    }
    
    s3_manager.upload_model_metadata(metadata, 'models/model_metadata.json')
    
    print(f"Training complete! Model deployed to S3 bucket: {bucket_name}")
    return pipeline, s3_manager

if __name__ == "__main__":
    # Example usage
    BUCKET_NAME = 'your-phishing-model-bucket'
    
    # Train and deploy
    # train_and_deploy_to_s3('phishing_dataset.csv', BUCKET_NAME)
    
    # Test S3 predictor
    try:
        predictor = S3PhishingPredictor(BUCKET_NAME)
        result = predictor.predict("https://suspicious-site.com/login")
        print(f"Prediction: {result}")
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure to train and upload model first!")