# Ibhath - Infrastructure as Code

This directory contains all the Terraform code required to provision the AWS infrastructure for the Ibhath application.

## Prerequisites

-   [Terraform CLI](https://learn.hashicorp.com/tutorials/terraform/install-cli) installed.
-   [AWS CLI](https://aws.amazon.com/cli/) installed and configured with your credentials (`aws configure`).

## Resources Created

This stack will create the following resources:

-   **Amazon S3 Bucket**: For storing uploaded PDF files.
-   **Amazon SQS Queue**: A message queue for decoupling the file upload from the OCR process.
-   **AWS Lambda Function**: Triggered by S3 uploads to send a message to the SQS queue.
-   **Amazon ECR Repositories (x3)**: Private container registries for the `frontend`, `backend`, and `ocr_processor` Docker images.
-   **IAM Roles & Policies**: Necessary permissions for the services to interact securely.

## Usage

1.  Navigate to this directory: `cd infrastructure`
2.  Initialize Terraform: `terraform init`
3.  Review the plan: `terraform plan`
4.  Apply the configuration: `terraform apply`