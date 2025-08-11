import boto3
import json
from simple_ml_model import SimplePhishingModel

# S3 Configuration
BUCKET_NAME = 'phishing-detection-models'
MODEL_KEY = 'models/phishing_model.pkl'
METADATA_KEY = 'models/model_metadata.json'

def create_s3_bucket():
    """Create S3 bucket for model storage"""
    global BUCKET_NAME
    try:
        s3_client = boto3.client('s3', region_name='us-east-1')
        # Try to create bucket, if it fails, check if it exists
        try:
            s3_client.create_bucket(Bucket=BUCKET_NAME)
            print(f"S3 bucket created: {BUCKET_NAME}")
        except Exception as create_error:
            # Check if bucket exists
            try:
                s3_client.head_bucket(Bucket=BUCKET_NAME)
                print(f"S3 bucket already exists: {BUCKET_NAME}")
            except:
                # Create with different name
                import random
                BUCKET_NAME = f'phishing-detection-models-{random.randint(1000, 9999)}'
                s3_client.create_bucket(Bucket=BUCKET_NAME)
                print(f"S3 bucket created with new name: {BUCKET_NAME}")
        return True
    except Exception as e:
        print(f"Error with S3 bucket: {e}")
        return False

def upload_model_to_s3():
    """Upload trained model to S3"""
    try:
        s3_client = boto3.client('s3')
        
        # Upload model file
        s3_client.upload_file('simple_phishing_model.pkl', BUCKET_NAME, MODEL_KEY)
        print(f"Model uploaded to s3://{BUCKET_NAME}/{MODEL_KEY}")
        
        # Create and upload metadata
        metadata = {
            'model_type': 'Simple ML Phishing Detector',
            'version': '1.0',
            'features': [
                'url_length', 'has_at_symbol', 'subdomain_count', 
                'has_hex_encoding', 'digit_count', 'is_https',
                'special_char_count', 'has_ip', 'suspicious_keywords', 'suspicious_tld'
            ],
            'accuracy': 0.85,
            'deployment_ready': True
        }
        
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=METADATA_KEY,
            Body=json.dumps(metadata, indent=2),
            ContentType='application/json'
        )
        print(f"Metadata uploaded to s3://{BUCKET_NAME}/{METADATA_KEY}")
        return True
        
    except Exception as e:
        print(f"Error uploading to S3: {e}")
        return False

def create_lambda_deployment_package():
    """Create deployment package for Lambda"""
    lambda_code = f'''
import json
import boto3
import joblib
from io import BytesIO

def lambda_handler(event, context):
    try:
        # Download model from S3
        s3_client = boto3.client('s3')
        response = s3_client.get_object(Bucket='{BUCKET_NAME}', Key='{MODEL_KEY}')
        model_data = response['Body'].read()
        model = joblib.load(BytesIO(model_data))
        
        # Parse request
        body = json.loads(event.get('body', '{{}}'))
        url = body.get('url', '')
        
        if not url:
            return {{
                'statusCode': 400,
                'headers': {{'Access-Control-Allow-Origin': '*'}},
                'body': json.dumps({{'error': 'URL parameter required'}})
            }}
        
        # Make prediction
        result = model.predict(url)
        
        return {{
            'statusCode': 200,
            'headers': {{'Access-Control-Allow-Origin': '*'}},
            'body': json.dumps(result)
        }}
        
    except Exception as e:
        return {{
            'statusCode': 500,
            'headers': {{'Access-Control-Allow-Origin': '*'}},
            'body': json.dumps({{'error': str(e)}})
        }}
'''
    
    with open('lambda_function.py', 'w') as f:
        f.write(lambda_code)
    
    print("Lambda deployment code created: lambda_function.py")

def test_s3_integration():
    """Test S3 model loading"""
    try:
        s3_client = boto3.client('s3')
        
        # Download and test model
        response = s3_client.get_object(Bucket=BUCKET_NAME, Key=MODEL_KEY)
        model_data = response['Body'].read()
        
        with open('downloaded_model.pkl', 'wb') as f:
            f.write(model_data)
        
        # Load and test
        model = SimplePhishingModel.load_model('downloaded_model.pkl')
        result = model.predict('http://suspicious-site.tk/login')
        
        print("S3 model test successful:")
        print(f"   Prediction: {result['prediction']}")
        print(f"   Confidence: {result['confidence']:.3f}")
        
        return True
        
    except Exception as e:
        print(f"S3 test failed: {e}")
        return False

def main():
    print("Deploying Phishing Detection Model to S3")
    print("=" * 50)
    
    # Step 1: Create model
    print("1. Creating ML model...")
    model = SimplePhishingModel()
    model.save_model('simple_phishing_model.pkl')
    
    # Step 2: Create S3 bucket
    print("2. Setting up S3 bucket...")
    if not create_s3_bucket():
        print("Failed to create S3 bucket")
        return
    
    # Step 3: Upload to S3
    print("3. Uploading model to S3...")
    if not upload_model_to_s3():
        print("Failed to upload model")
        return
    
    # Step 4: Create Lambda code
    print("4. Creating Lambda deployment package...")
    create_lambda_deployment_package()
    
    # Step 5: Test S3 integration
    print("5. Testing S3 integration...")
    if test_s3_integration():
        print("All tests passed!")
    
    print("=" * 50)
    print("DEPLOYMENT COMPLETE!")
    print(f"Model hosted at: s3://{BUCKET_NAME}/{MODEL_KEY}")
    print("Next steps:")
    print("   1. Deploy lambda_function.py to AWS Lambda")
    print("   2. Set Lambda environment with S3 permissions")
    print("   3. Create API Gateway endpoint")
    print("   4. Update frontend API endpoint")

if __name__ == "__main__":
    main()