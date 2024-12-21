# --- IAM Role and Permissions for the Lambda function ---

# Create an IAM Role that the Lambda function can assume.
resource "aws_iam_role" "lambda_exec_role" {
  name = "${var.project_name}-lambda-exec-role"
  tags = var.tags

  # Trust policy allowing the Lambda service to assume this role.
  assume_role_policy = jsonencode({
    Version   = "2012-10-17",
    Statement = [{
      Action    = "sts:AssumeRole",
      Effect    = "Allow",
      Principal = {
        Service = "lambda.amazonaws.com"
      }
    }]
  })
}

# Attach the basic AWS-managed policy for Lambda execution.
# This allows the function to write logs to CloudWatch.
resource "aws_iam_role_policy_attachment" "lambda_basic_execution" {
  role       = aws_iam_role.lambda_exec_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# Create a custom policy to allow the Lambda to send messages to our SQS queue.
resource "aws_iam_policy" "lambda_sqs_policy" {
  name        = "${var.project_name}-lambda-sqs-policy"
  description = "Allows Lambda to send messages to the SQS OCR queue."

  policy = jsonencode({
    Version   = "2012-10-17",
    Statement = [{
      Action   = "sqs:SendMessage",
      Effect   = "Allow",
      Resource = aws_sqs_queue.ocr_job_queue.arn
    }]
  })
}

# Attach the custom SQS policy to the Lambda role.
resource "aws_iam_role_policy_attachment" "lambda_sqs_attachment" {
  role       = aws_iam_role.lambda_exec_role.name
  policy_arn = aws_iam_policy.lambda_sqs_policy.arn
}

# --- Lambda Function ---

# First, create a zip file from our Python script.
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_file = "../lambda_function/trigger_ocr.py"
  output_path = "trigger_ocr.zip"
}

# Now, create the Lambda function resource itself.
resource "aws_lambda_function" "ocr_trigger_lambda" {
  function_name = "${var.project_name}-ocr-trigger"
  role          = aws_iam_role.lambda_exec_role.arn
  handler       = "trigger_ocr.lambda_handler" # filename.function_name
  runtime       = "python3.9"

  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  # Pass the SQS queue URL as an environment variable to the function.
  environment {
    variables = {
      SQS_QUEUE_URL = aws_sqs_queue.ocr_job_queue.id
    }
  }

  tags = var.tags
}

# Grant S3 service the permission to invoke this Lambda function.
resource "aws_lambda_permission" "allow_s3_to_invoke_lambda" {
  statement_id  = "AllowS3Invoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.ocr_trigger_lambda.name
  principal     = "s3.amazonaws.com"
  source_arn    = aws_s3_bucket.pdf_storage.arn
}