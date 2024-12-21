# Create the S3 bucket for storing original PDFs.
resource "aws_s3_bucket" "pdf_storage" {
  bucket = "${var.project_name}-pdf-storage-${random_id.bucket_suffix.hex}"
  tags   = var.tags
}

# Add a random suffix to the bucket name to ensure it is globally unique.
resource "random_id" "bucket_suffix" {
  byte_length = 4
}

# Block all public access to the S3 bucket for security.
resource "aws_s3_bucket_public_access_block" "pdf_storage_public_access" {
  bucket                  = aws_s3_bucket.pdf_storage.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# This is the crucial link: Create a notification on the S3 bucket.
# When a new PDF is created in the 'uploads/' folder, it will trigger our Lambda function.
resource "aws_s3_bucket_notification" "pdf_upload_trigger" {
  bucket = aws_s3_bucket.pdf_storage.id

  lambda_function {
    lambda_function_arn = aws_lambda_function.ocr_trigger_lambda.arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "uploads/"
    filter_suffix       = ".pdf"
  }

  # We must explicitly depend on the Lambda permission to ensure it's created first.
  depends_on = [aws_lambda_permission.allow_s3_to_invoke_lambda]
}```

**5. `infrastructure/sqs.tf`**
This defines the SQS queue that will hold messages about new PDFs that need processing.

```terraform
# Create an SQS (Simple Queue Service) queue.
# The OCR processor will poll this queue for new jobs.
resource "aws_sqs_queue" "ocr_job_queue" {
  name = "${var.project_name}-ocr-job-queue"
  tags = var.tags
}