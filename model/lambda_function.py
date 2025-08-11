import json
import boto3
import joblib
from io import BytesIO

def lambda_handler(event, context):
    try:
        # Download model from S3
        s3_client = boto3.client('s3')
        response = s3_client.get_object(Bucket='phishing-detection-website-mvv1e32p', Key='models/phishing_model.pkl')
        model_data = response['Body'].read()
        model = joblib.load(BytesIO(model_data))
        
        # Parse request
        body = json.loads(event.get('body', '{}'))
        url = body.get('url', '')
        
        if not url:
            return {
                'statusCode': 400,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'error': 'URL parameter required'})
            }
        
        # Make prediction
        result = model.predict(url)
        
        return {
            'statusCode': 200,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps(result)
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': str(e)})
        }