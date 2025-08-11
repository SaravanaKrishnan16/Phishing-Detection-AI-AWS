output "website_bucket_name" {
  description = "Name of the S3 bucket for website hosting"
  value       = aws_s3_bucket.website.bucket
}

output "website_url" {
  description = "URL of the static website"
  value       = "http://${aws_s3_bucket.website.bucket}.s3-website-${var.aws_region}.amazonaws.com"
}

output "model_bucket_name" {
  description = "Name of the S3 bucket for ML model storage"
  value       = aws_s3_bucket.model.bucket
}

output "lambda_bucket_name" {
  description = "Name of the S3 bucket for Lambda packages"
  value       = aws_s3_bucket.lambda.bucket
}

output "api_gateway_url" {
  description = "URL of the API Gateway endpoint"
  value       = "https://${aws_api_gateway_rest_api.api.id}.execute-api.${var.aws_region}.amazonaws.com/${var.environment}"
}

output "api_gateway_detect_endpoint" {
  description = "Full URL for the detect endpoint"
  value       = "https://${aws_api_gateway_rest_api.api.id}.execute-api.${var.aws_region}.amazonaws.com/${var.environment}/detect"
}

output "lambda_function_name" {
  description = "Name of the Lambda function"
  value       = aws_lambda_function.predict.function_name
}

output "lambda_function_arn" {
  description = "ARN of the Lambda function"
  value       = aws_lambda_function.predict.arn
}

output "cloudtrail_bucket_name" {
  description = "Name of the CloudTrail S3 bucket"
  value       = var.enable_cloudtrail ? aws_s3_bucket.cloudtrail[0].bucket : null
}

output "deployment_commands" {
  description = "Commands to deploy the application"
  value = {
    upload_model = "aws s3 cp model/phishing_model.pkl s3://${aws_s3_bucket.model.bucket}/"
    upload_lambda = "aws s3 cp backend/lambda_package.zip s3://${aws_s3_bucket.lambda.bucket}/"
    sync_frontend = "aws s3 sync frontend/ s3://${aws_s3_bucket.website.bucket}/"
    update_frontend_config = "Update API_ENDPOINT in frontend/script.js to: https://${aws_api_gateway_rest_api.api.id}.execute-api.${var.aws_region}.amazonaws.com/${var.environment}/detect"
  }
}