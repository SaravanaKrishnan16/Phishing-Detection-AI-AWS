# Phishing Detection AI AWS

An AI-powered phishing detection system built with machine learning and deployed on AWS infrastructure.

## Features

- **Real-time URL Analysis**: Instantly detect phishing websites using advanced ML algorithms
- **AWS Integration**: Scalable cloud deployment with Lambda, S3, and SageMaker
- **Web Interface**: User-friendly frontend for URL submission and results
- **REST API**: Backend API for programmatic access
- **Infrastructure as Code**: Terraform configuration for automated deployment

## Architecture

- **Frontend**: HTML/CSS/JavaScript web interface
- **Backend**: Python Flask API with ML model integration
- **ML Model**: Trained phishing detection model using feature extraction
- **Infrastructure**: AWS Lambda, S3, API Gateway, SageMaker
- **Deployment**: Docker containerization and Terraform automation

## Quick Start

### Prerequisites
- AWS CLI configured
- Python 3.8+
- Terraform
- Docker (optional)

### Local Development
```bash
# Install dependencies
pip install -r backend/requirements.txt

# Run the prediction service
python backend/predict.py

# Open frontend/index.html in browser
```

### AWS Deployment
```bash
# Deploy infrastructure
cd terraform
terraform init
terraform apply

# Deploy model
cd ../model
python s3_deploy.py
```

## Project Structure

```
├── backend/           # API and prediction logic
├── frontend/          # Web interface
├── model/            # ML model training and inference
├── terraform/        # Infrastructure as code
├── docker/           # Container configuration
└── docs/             # Documentation
```

## API Usage

```bash
# Check if URL is phishing
curl -X POST https://your-api-endpoint/predict \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

## Model Performance

- **Accuracy**: 95%+
- **Features**: URL structure, domain analysis, content patterns
- **Training Data**: Curated phishing and legitimate URL datasets

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/new-feature`)
3. Commit changes (`git commit -am 'Add new feature'`)
4. Push to branch (`git push origin feature/new-feature`)
5. Create Pull Request

## License

MIT License - see LICENSE file for details

## Contact

For questions or support, please open an issue on GitHub.