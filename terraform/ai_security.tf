# AI Security Engine Infrastructure
resource "aws_iam_role_policy" "lambda_s3_model_access" {
  name = "${var.project_name}-lambda-s3-model-policy"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject"
        ]
        Resource = [
          "${aws_s3_bucket.model.arn}/models/*"
        ]
      }
    ]
  })
}