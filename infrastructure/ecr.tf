# Create an ECR (Elastic Container Registry) repository for the frontend image.
resource "aws_ecr_repository" "frontend" {
  name = "${var.project_name}/frontend"
  tags = var.tags
}

# Create an ECR repository for the backend image.
resource "aws_ecr_repository" "backend" {
  name = "${var.project_name}/backend"
  tags = var.tags
}

# Create an ECR repository for the OCR processor image.
resource "aws_ecr_repository" "ocr_processor" {
  name = "${var.project_name}/ocr_processor"
  tags = var.tags
}