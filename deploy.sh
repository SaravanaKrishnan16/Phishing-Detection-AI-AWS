#!/bin/bash

# Complete deployment script for Phishing Detection Application

set -e

echo "🚀 Starting Phishing Detection App Deployment"
echo "=============================================="

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v terraform &> /dev/null; then
    echo "❌ Terraform is not installed"
    exit 1
fi

if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI is not installed"
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    exit 1
fi

# Check AWS credentials
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS credentials not configured"
    exit 1
fi

echo "✅ Prerequisites check passed"

# Step 1: Train and prepare the ML model
echo ""
echo "🤖 Step 1: Preparing ML Model..."
cd model
python train_model.py
cd ..

# Step 2: Build Lambda packages
echo ""
echo "📦 Step 2: Building Lambda packages..."
chmod +x docker/build-lambda.sh
./docker/build-lambda.sh

# Step 3: Deploy infrastructure with Terraform
echo ""
echo "🏗️  Step 3: Deploying AWS infrastructure..."
cd terraform

terraform init
terraform plan -out=tfplan
terraform apply tfplan

# Get outputs
WEBSITE_BUCKET=$(terraform output -raw website_bucket_name)
MODEL_BUCKET=$(terraform output -raw model_bucket_name)
API_ENDPOINT=$(terraform output -raw api_gateway_predict_endpoint)

cd ..

# Step 4: Upload model to S3
echo ""
echo "📤 Step 4: Uploading ML model..."
aws s3 cp model/phishing_model.pkl s3://$MODEL_BUCKET/

# Step 5: Update frontend configuration
echo ""
echo "⚙️  Step 5: Updating frontend configuration..."
sed -i.bak "s|https://your-api-id.execute-api.us-east-1.amazonaws.com/prod/predict|$API_ENDPOINT|g" frontend/script.js

# Step 6: Deploy frontend
echo ""
echo "🌐 Step 6: Deploying frontend..."
aws s3 sync frontend/ s3://$WEBSITE_BUCKET/

# Step 7: Test the deployment
echo ""
echo "🧪 Step 7: Testing deployment..."
WEBSITE_URL="http://$WEBSITE_BUCKET.s3-website-us-east-1.amazonaws.com"

echo ""
echo "✅ Deployment completed successfully!"
echo "=================================="
echo "🌐 Website URL: $WEBSITE_URL"
echo "🔗 API Endpoint: $API_ENDPOINT"
echo ""
echo "Test the API:"
echo "curl -X POST $API_ENDPOINT \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"url\": \"https://example.com\"}'"
echo ""
echo "🎉 Your Phishing Detection App is now live!"