# Phishing Detection App - Architecture Overview

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           AWS Cloud Infrastructure                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌─────────────┐ │
│  │    User     │───▶│   S3 Static  │    │ API Gateway │───▶│   Lambda    │ │
│  │  (Browser)  │    │   Website    │    │   (REST)    │    │  Function   │ │
│  └─────────────┘    └──────────────┘    └─────────────┘    └─────────────┘ │
│                             │                   │                   │       │
│                             │                   │                   ▼       │
│                             │                   │          ┌─────────────┐ │
│                             │                   │          │     S3      │ │
│                             │                   │          │ Model Store │ │
│                             │                   │          └─────────────┘ │
│                             │                   │                          │
│                             │                   ▼                          │
│                             │          ┌─────────────┐                     │
│                             │          │ CloudWatch  │                     │
│                             │          │    Logs     │                     │
│                             │          └─────────────┘                     │
│                             │                                              │
│                             ▼                                              │
│                    ┌─────────────┐                                         │
│                    │ CloudTrail  │                                         │
│                    │   Logging   │                                         │
│                    └─────────────┘                                         │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow

### 1. User Interaction
```
User enters URL → Frontend validation → API call preparation
```

### 2. API Request Flow
```
Frontend → API Gateway → Lambda Function → Feature Extraction → ML Prediction
```

### 3. ML Processing
```
Lambda loads model from S3 → Extract URL features → Make prediction → Return result
```

### 4. Response Flow
```
Lambda response → API Gateway → Frontend → User sees result
```

## 🧩 Component Details

### Frontend (S3 Static Website)
- **Technology**: HTML5, CSS3, JavaScript (ES6+)
- **Hosting**: Amazon S3 with static website hosting
- **Features**:
  - Responsive design
  - Real-time URL validation
  - Loading states and error handling
  - CORS-enabled API calls

### API Gateway (REST API)
- **Type**: Regional REST API
- **Endpoints**:
  - `POST /predict` - Main prediction endpoint
  - `OPTIONS /predict` - CORS preflight
- **Features**:
  - CORS configuration
  - Request/response logging
  - Throttling and rate limiting
  - Integration with Lambda

### Lambda Function
- **Runtime**: Python 3.9
- **Memory**: 512 MB (configurable)
- **Timeout**: 30 seconds
- **Features**:
  - Model caching for performance
  - Comprehensive error handling
  - CloudWatch logging
  - S3 integration for model loading

### Machine Learning Pipeline
- **Model Type**: Random Forest Classifier
- **Features**: 30 URL-based features
- **Storage**: Amazon S3 (versioned)
- **Feature Extraction**:
  - URL length and structure analysis
  - Domain characteristics
  - Path and query analysis
  - Suspicious keyword detection

### Security & Monitoring
- **IAM**: Least privilege roles and policies
- **CloudTrail**: API call auditing
- **CloudWatch**: Metrics and logging
- **S3 Security**: Bucket policies and encryption

## 🔐 Security Architecture

### IAM Roles and Policies
```
┌─────────────────┐
│ Lambda Role     │
├─────────────────┤
│ • S3:GetObject  │
│ • Logs:*        │
│ • Basic Exec    │
└─────────────────┘

┌─────────────────┐
│ CloudTrail Role │
├─────────────────┤
│ • S3:PutObject  │
│ • S3:GetBucket  │
└─────────────────┘
```

### Network Security
- API Gateway with CORS properly configured
- S3 buckets with appropriate access policies
- No direct internet access to Lambda (VPC optional)

### Data Security
- Model files encrypted at rest in S3
- CloudTrail logs for audit compliance
- No sensitive data stored in Lambda environment

## 📊 Scalability & Performance

### Auto-Scaling Components
- **Lambda**: Automatic scaling (up to 1000 concurrent executions)
- **API Gateway**: Handles high request volumes
- **S3**: Unlimited storage and bandwidth

### Performance Optimizations
- Model caching in Lambda global variables
- Efficient feature extraction algorithms
- Minimal Lambda cold start time
- CDN-ready static website

### Cost Optimization
- Pay-per-use Lambda pricing
- S3 lifecycle policies for log retention
- API Gateway caching (optional)
- Reserved capacity for predictable workloads

## 🔄 CI/CD Pipeline (Future Enhancement)

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   GitHub    │───▶│   GitHub    │───▶│  Terraform  │───▶│    AWS      │
│ Repository  │    │   Actions   │    │   Deploy    │    │ Resources   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

## 🌐 Multi-Region Deployment (Future)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Route 53 DNS                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────┐    ┌─────────────────────────────┐        │
│  │        US-East-1            │    │        EU-West-1            │        │
│  │  ┌─────────┐ ┌─────────┐   │    │  ┌─────────┐ ┌─────────┐   │        │
│  │  │   S3    │ │ Lambda  │   │    │  │   S3    │ │ Lambda  │   │        │
│  │  │Website  │ │Function │   │    │  │Website  │ │Function │   │        │
│  │  └─────────┘ └─────────┘   │    │  └─────────┘ └─────────┘   │        │
│  └─────────────────────────────┘    └─────────────────────────────┘        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 📈 Monitoring Dashboard

### Key Metrics to Track
- **API Gateway**: Request count, latency, error rate
- **Lambda**: Invocations, duration, errors, cold starts
- **S3**: Request metrics, data transfer
- **Model Performance**: Prediction accuracy, confidence scores

### Alerting Strategy
- High error rates (>5%)
- Unusual latency spikes (>5 seconds)
- Lambda timeout errors
- S3 access failures

## 🔧 Maintenance & Updates

### Regular Tasks
- Model retraining with new data
- Security patches and updates
- Performance monitoring and optimization
- Cost analysis and optimization

### Backup Strategy
- S3 versioning for model files
- Terraform state backup
- CloudTrail log retention
- Regular infrastructure snapshots

This architecture provides a robust, scalable, and secure foundation for the phishing detection application while maintaining cost-effectiveness and ease of maintenance.