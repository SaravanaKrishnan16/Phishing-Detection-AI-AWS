#!/usr/bin/env python3
"""
Complete training script for phishing detection ML pipeline
Run this script to train models and deploy to S3
"""

import os
import sys
from create_sample_dataset import create_sample_phishing_dataset
from phishing_ml_pipeline import PhishingDetectionPipeline
from s3_integration import train_and_deploy_to_s3

def main():
    print("="*80)
    print("PHISHING DETECTION ML TRAINING PIPELINE")
    print("="*80)
    
    # Configuration
    DATASET_FILE = 'phishing_dataset.csv'
    S3_BUCKET = 'your-phishing-model-bucket'  # Change this to your S3 bucket
    
    # Step 1: Create sample dataset if it doesn't exist
    if not os.path.exists(DATASET_FILE):
        print("\n1. Creating sample dataset...")
        create_sample_phishing_dataset(n_samples=10000, output_file=DATASET_FILE)
    else:
        print(f"\n1. Using existing dataset: {DATASET_FILE}")
    
    # Step 2: Train models locally
    print("\n2. Training ML models...")
    pipeline = PhishingDetectionPipeline()
    
    # Load and preprocess data
    X, y = pipeline.load_and_preprocess_data(DATASET_FILE)
    print(f"Dataset loaded: {X.shape[0]} samples, {X.shape[1]} features")
    
    # Train and evaluate models
    results, X_test = pipeline.train_and_evaluate(X, y)
    
    # Display results
    print("\n" + "="*60)
    print("MODEL EVALUATION RESULTS")
    print("="*60)
    
    # Sort by F1 score
    sorted_results = sorted(results.items(), key=lambda x: x[1]['f1_score'], reverse=True)
    
    for name, result in sorted_results:
        print(f"\n{name}:")
        print(f"  Accuracy:  {result['accuracy']:.4f}")
        print(f"  Precision: {result['precision']:.4f}")
        print(f"  Recall:    {result['recall']:.4f}")
        print(f"  F1-Score:  {result['f1_score']:.4f}")
        print(f"  ROC-AUC:   {result['roc_auc']:.4f}")
        print(f"  MCC:       {result['mcc']:.4f}")
    
    # Plot results
    pipeline.plot_results(results)
    
    # Select and save best model
    best_name, best_model = pipeline.select_best_model(results)
    pipeline.save_model('best_phishing_model.pkl')
    
    print(f"\n3. Best model selected: {best_name}")
    print(f"   F1-Score: {results[best_name]['f1_score']:.4f}")
    print(f"   Recall: {results[best_name]['recall']:.4f}")
    
    # Step 3: Deploy to S3 (optional)
    deploy_to_s3 = input("\n4. Deploy model to S3? (y/n): ").lower().strip()
    
    if deploy_to_s3 == 'y':
        try:
            print(f"\nDeploying to S3 bucket: {S3_BUCKET}")
            train_and_deploy_to_s3(DATASET_FILE, S3_BUCKET)
            print("✅ Model successfully deployed to S3!")
        except Exception as e:
            print(f"❌ S3 deployment failed: {str(e)}")
            print("Make sure your AWS credentials are configured and bucket exists.")
    
    # Step 4: Test the model
    print("\n5. Testing the trained model...")
    test_urls = [
        "https://www.google.com",
        "https://www.amazon.com/products",
        "http://suspicious-phishing-site.tk/login.php?redirect=paypal.com",
        "https://paypal-security-update.com/verify-account",
        "http://192.168.1.1/admin/login"
    ]
    
    from deployment_predictor import PhishingPredictor
    predictor = PhishingPredictor('best_phishing_model.pkl')
    
    print("\nTest Results:")
    print("-" * 80)
    
    for url in test_urls:
        result = predictor.predict(url)
        status = "🚨 PHISHING" if result['prediction'] == 'Phishing' else "✅ SAFE"
        print(f"{status} | {result['confidence']:.3f} | {url[:60]}...")
        print(f"         Reasons: {', '.join(result['reasons'][:3])}")
        print()
    
    print("="*80)
    print("TRAINING COMPLETE!")
    print("="*80)
    print(f"✅ Model saved: best_phishing_model.pkl")
    print(f"✅ Plots saved: confusion_matrices.png, roc_curves.png")
    if deploy_to_s3 == 'y':
        print(f"✅ Model deployed to S3: {S3_BUCKET}")
    print("\nYou can now use the model for predictions or deploy to AWS Lambda.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTraining interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Training failed: {str(e)}")
        sys.exit(1)