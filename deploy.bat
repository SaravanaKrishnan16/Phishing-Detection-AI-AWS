@echo off
REM Windows deployment script for Phishing Detection Application

echo 🚀 Starting Phishing Detection App Deployment
echo ==============================================

REM Check prerequisites
echo 📋 Checking prerequisites...

where terraform >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Terraform is not installed
    exit /b 1
)

where aws >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ AWS CLI is not installed
    exit /b 1
)

where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed
    exit /b 1
)

REM Check AWS credentials
aws sts get-caller-identity >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ AWS credentials not configured
    exit /b 1
)

echo ✅ Prerequisites check passed

REM Step 1: Train and prepare the ML model
echo.
echo 🤖 Step 1: Preparing ML Model...
cd model
python train_model.py
cd ..

REM Step 2: Build Lambda packages manually (Windows)
echo.
echo 📦 Step 2: Building Lambda packages...
cd backend
powershell -Command "Compress-Archive -Path *.py -DestinationPath ../terraform/lambda_package.zip -Force"
cd ..

REM Create lambda layer (simplified for Windows)
mkdir temp_layer\python 2>nul
pip install -r backend/requirements.txt -t temp_layer/python/
cd temp_layer
powershell -Command "Compress-Archive -Path python -DestinationPath ../terraform/lambda_layer.zip -Force"
cd ..
rmdir /s /q temp_layer

REM Step 3: Deploy infrastructure with Terraform
echo.
echo 🏗️ Step 3: Deploying AWS infrastructure...
cd terraform

terraform init
terraform plan -out=tfplan
terraform apply tfplan

REM Get outputs
for /f "tokens=*" %%i in ('terraform output -raw website_bucket_name') do set WEBSITE_BUCKET=%%i
for /f "tokens=*" %%i in ('terraform output -raw model_bucket_name') do set MODEL_BUCKET=%%i
for /f "tokens=*" %%i in ('terraform output -raw api_gateway_predict_endpoint') do set API_ENDPOINT=%%i

cd ..

REM Step 4: Upload model to S3
echo.
echo 📤 Step 4: Uploading ML model...
aws s3 cp model/phishing_model.pkl s3://%MODEL_BUCKET%/

REM Step 5: Update frontend configuration
echo.
echo ⚙️ Step 5: Updating frontend configuration...
powershell -Command "(Get-Content frontend/script.js) -replace 'https://your-api-id.execute-api.us-east-1.amazonaws.com/prod/predict', '%API_ENDPOINT%' | Set-Content frontend/script.js"

REM Step 6: Deploy frontend
echo.
echo 🌐 Step 6: Deploying frontend...
aws s3 sync frontend/ s3://%WEBSITE_BUCKET%/

REM Step 7: Display results
echo.
echo ✅ Deployment completed successfully!
echo ==================================
echo 🌐 Website URL: http://%WEBSITE_BUCKET%.s3-website-us-east-1.amazonaws.com
echo 🔗 API Endpoint: %API_ENDPOINT%
echo.
echo Test the API:
echo curl -X POST %API_ENDPOINT% ^
echo   -H "Content-Type: application/json" ^
echo   -d "{\"url\": \"https://example.com\"}"
echo.
echo 🎉 Your Phishing Detection App is now live!

pause