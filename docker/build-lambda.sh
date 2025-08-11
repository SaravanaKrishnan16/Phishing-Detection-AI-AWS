#!/bin/bash

# Build Lambda Layer and Package using Docker
# This ensures compatibility with AWS Lambda runtime

echo "Building Lambda deployment packages..."

# Build Docker image
docker build -t phishing-detection-builder .

# Create container and copy files
docker create --name temp-container phishing-detection-builder
docker cp temp-container:/var/task/lambda_layer.zip ./terraform/
docker cp temp-container:/var/task/lambda_package.zip ./terraform/

# Cleanup
docker rm temp-container

echo "Lambda packages created:"
echo "- terraform/lambda_layer.zip (dependencies)"
echo "- terraform/lambda_package.zip (function code)"
echo ""
echo "Ready for Terraform deployment!"