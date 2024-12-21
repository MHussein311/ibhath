# Configure Terraform settings, including required provider versions.
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.3"
    }
  }
}

# Configure the AWS provider, setting the region from a variable.
provider "aws" {
  region = var.aws_region
}