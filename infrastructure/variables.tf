variable "aws_region" {
  description = "The AWS region where resources will be created."
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "The unique name for the project, used to prefix resource names."
  type        = string
  default     = "ibhath"
}

variable "tags" {
  description = "A map of common tags to apply to all resources."
  type        = map(string)
  default = {
    Project   = "Ibhath"
    ManagedBy = "Terraform"
  }
}