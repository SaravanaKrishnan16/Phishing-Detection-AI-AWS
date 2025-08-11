# Phishing Detection App - Complete Deployment Guide

## 🎯 Overview

This guide provides step-by-step instructions to deploy a complete cloud-native phishing detection web application on AWS.

## 📋 Prerequisites

### Required Software
- **AWS CLI** (configured with credentials)
- **Terraform** (>= 1.0)
- **Docker** (for building Lambda packages)
- **Python 3.9+** (for model training)
- **Git** (optional, for version control)

### AWS Requirements
- AWS Account with appropriate permissions
- AWS CLI configured with access keys
- Permissions for: S3, Lambda, API Gateway, IAM, CloudTrail

## 🚀 Quick Deployment (Automated)

### Windows Users
```batch
# Run the automated deployment script
deploy.bat
```

### Linux/Mac Users
```bash
# Make script executable and run
chmod +x deploy.sh
./deploy.sh
```

## 📖 Manual Deployment Steps

### Step 1: Clone and Setup
```bash
# Navigate to the project directory
cd phishing-detection-app

# Install Python dependencies for model training
pip install scikit-learn numpy pandas
```

### Step 2: Train the ML Model
```bash
cd model
python train_model.py
cd ..
```

### Step 3: Build Lambda Packages

#### Option A: Using Docker (Recommended)
```bash
# Build Lambda layer and package
docker build -t phishing-detection-builder .
docker create --name temp-container phishing-detection-builder
docker cp temp-container:/var/task/lambda_layer.zip ./terraform/
docker cp temp-container:/var/task/lambda_package.zip ./terraform/
docker rm temp-container
```

#### Option B: Manual Build (Windows)
```batch
# Create Lambda function package
cd backend
powershell -Command "Compress-Archive -Path *.py -DestinationPath ../terraform/lambda_package.zip -Force"
cd ..

# Create Lambda layer
mkdir temp_layer\python
pip install -r backend/requirements.txt -t temp_layer/python/
cd temp_layer
powershell -Command "Compress-Archive -Path python -DestinationPath ../terraform/lambda_layer.zip -Force"
cd ..
rmdir /s /q temp_layer
```

### Step 4: Deploy Infrastructure
```bash
cd terraform

# Initialize Terraform
terraform init

# Review the deployment plan
terraform plan

# Deploy the infrastructure
terraform apply

# Note the outputs (bucket names, API endpoint)
terraform output
```

### Step 5: Upload Model and Deploy Frontend
```bash
# Get the bucket names from Terraform output
MODEL_BUCKET=$(terraform output -raw model_bucket_name)
WEBSITE_BUCKET=$(terraform output -raw website_bucket_name)
API_ENDPOINT=$(terraform output -raw api_gateway_predict_endpoint)

# Upload the trained model
aws s3 cp ../model/phishing_model.pkl s3://$MODEL_BUCKET/

# Update frontend configuration
cd ../frontend
# Replace the API endpoint in script.js
sed -i "s|https://your-api-id.execute-api.us-east-1.amazonaws.com/prod/predict|$API_ENDPOINT|g" script.js

# Deploy frontend to S3
aws s3 sync . s3://$WEBSITE_BUCKET/
```

## 🧪 Testing the Deployment

### Test the API Endpoint
```bash
# Test with a legitimate URL
curl -X POST https://your-api-id.execute-api.us-east-1.amazonaws.com/prod/predict \
  -H "Content-Type: application/json" \
  -d '{"url": "https://google.com"}'

# Test with a suspicious URL
curl -X POST https://your-api-id.execute-api.us-east-1.amazonaws.com/prod/predict \
  -H "Content-Type: application/json" \
  -d '{"url": "http://phishing-site.suspicious.tk"}'
```

### Run Automated Tests
```bash
python test_api.py https://your-api-id.execute-api.us-east-1.amazonaws.com/prod/predict
```

### Test the Web Interface
1. Open the website URL from Terraform output
2. Enter a URL to test
3. Verify the prediction results

## 🔧 Configuration

### Environment Variables
Update these in `terraform/variables.tf`:
- `aws_region`: AWS region for deployment
- `environment`: Environment name (prod, dev, staging)
- `lambda_timeout`: Lambda function timeout
- `lambda_memory_size`: Lambda memory allocation

### Frontend Configuration
Update `frontend/script.js`:
- `API_ENDPOINT`: Your API Gateway endpoint URL

### Backend Configuration
Update `backend/predict.py`:
- `model_bucket`: S3 bucket name for model storage
- `model_key`: S3 key for the model file

## 🛡️ Security Best Practices

### IAM Roles and Policies
- Lambda execution role with minimal S3 read permissions
- S3 bucket policies for secure access
- API Gateway with CORS properly configured

### CloudTrail Logging
- Enabled by default for auditing
- Logs stored in dedicated S3 bucket
- Tracks all API calls and resource access

### S3 Security
- Website bucket: Public read access only
- Model bucket: Private with Lambda access only
- CloudTrail bucket: Private with service access only

## 📊 Monitoring and Logging

### CloudWatch Logs
- Lambda function logs: `/aws/lambda/phishing-detection-predict`
- API Gateway logs: Enabled with detailed metrics
- Log retention: 14 days (configurable)

### CloudWatch Metrics
- Lambda invocations, duration, errors
- API Gateway requests, latency, errors
- S3 bucket metrics

## 🔄 Updates and Maintenance

### Update the ML Model
```bash
# Train new model
cd model
python train_model.py

# Upload to S3
aws s3 cp phishing_model.pkl s3://your-model-bucket/
```

### Update Lambda Function
```bash
# Update code and create new package
cd backend
zip -r lambda_package.zip *.py

# Update Lambda function
aws lambda update-function-code \
  --function-name phishing-detection-predict \
  --zip-file fileb://lambda_package.zip
```

### Update Frontend
```bash
# Sync changes to S3
cd frontend
aws s3 sync . s3://your-website-bucket/
```

## 🧹 Cleanup

To destroy all resources:
```bash
cd terraform
terraform destroy
```

## 🆘 Troubleshooting

### Common Issues

1. **Lambda timeout errors**
   - Increase timeout in `terraform/variables.tf`
   - Optimize model loading (use global variables)

2. **CORS errors**
   - Verify API Gateway CORS configuration
   - Check frontend origin settings

3. **Model loading errors**
   - Verify S3 bucket permissions
   - Check model file exists in S3
   - Validate pickle file format

4. **API Gateway 502 errors**
   - Check Lambda function logs
   - Verify Lambda execution role permissions
   - Test Lambda function directly

### Debug Commands
```bash
# Check Lambda logs
aws logs tail /aws/lambda/phishing-detection-predict --follow

# Test Lambda function directly
aws lambda invoke \
  --function-name phishing-detection-predict \
  --payload '{"body": "{\"url\": \"https://example.com\"}"}' \
  response.json

# Check S3 bucket contents
aws s3 ls s3://your-model-bucket/
```

## 📞 Support

For issues and questions:
1. Check CloudWatch logs for errors
2. Verify all prerequisites are installed
3. Ensure AWS credentials have proper permissions
4. Review Terraform state for resource status

## 🎉 Success!

Your phishing detection application should now be fully deployed and operational on AWS!