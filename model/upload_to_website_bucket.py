import boto3
import os

# Website bucket configuration
WEBSITE_BUCKET = 'phishing-detection-website-mvv1e32p'
MODEL_SOURCE_BUCKET = 'phishing-detection-models-3190'

def upload_model_to_website_bucket():
    """Upload ML model to website S3 bucket"""
    s3_client = boto3.client('s3')
    
    try:
        # Copy model from source bucket to website bucket
        copy_source = {'Bucket': MODEL_SOURCE_BUCKET, 'Key': 'models/phishing_model.pkl'}
        s3_client.copy_object(
            CopySource=copy_source,
            Bucket=WEBSITE_BUCKET,
            Key='models/phishing_model.pkl'
        )
        print(f"Model copied to {WEBSITE_BUCKET}/models/phishing_model.pkl")
        
        # Copy metadata
        copy_source = {'Bucket': MODEL_SOURCE_BUCKET, 'Key': 'models/model_metadata.json'}
        s3_client.copy_object(
            CopySource=copy_source,
            Bucket=WEBSITE_BUCKET,
            Key='models/model_metadata.json'
        )
        print(f"Metadata copied to {WEBSITE_BUCKET}/models/model_metadata.json")
        
        # Upload local model files
        if os.path.exists('simple_phishing_model.pkl'):
            s3_client.upload_file('simple_phishing_model.pkl', WEBSITE_BUCKET, 'models/simple_phishing_model.pkl')
            print(f"Local model uploaded to {WEBSITE_BUCKET}/models/simple_phishing_model.pkl")
        
        # Upload model code
        if os.path.exists('simple_ml_model.py'):
            s3_client.upload_file('simple_ml_model.py', WEBSITE_BUCKET, 'models/simple_ml_model.py')
            print(f"Model code uploaded to {WEBSITE_BUCKET}/models/simple_ml_model.py")
        
        return True
        
    except Exception as e:
        print(f"Error uploading to website bucket: {e}")
        return False

def update_backend_config():
    """Update backend to use website bucket"""
    backend_path = '../backend/predict.py'
    
    try:
        with open(backend_path, 'r') as f:
            content = f.read()
        
        # Update S3 bucket reference
        updated_content = content.replace(
            "S3_BUCKET = 'phishing-detection-models-3190'",
            f"S3_BUCKET = '{WEBSITE_BUCKET}'"
        )
        
        with open(backend_path, 'w') as f:
            f.write(updated_content)
        
        print(f"Backend updated to use {WEBSITE_BUCKET}")
        return True
        
    except Exception as e:
        print(f"Error updating backend: {e}")
        return False

if __name__ == "__main__":
    print("Uploading ML model to website bucket...")
    
    if upload_model_to_website_bucket():
        print("Model upload successful")
        
        if update_backend_config():
            print("Backend configuration updated")
            print(f"ML model now hosted at: {WEBSITE_BUCKET}")
        else:
            print("Backend update failed")
    else:
        print("Model upload failed")