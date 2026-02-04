variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "knowledge_base_name" {
  description = "Name of the Bedrock Knowledge Base"
  type        = string
  default     = "bedrock-document-kb"
}

variable "knowledge_base_description" {
  description = "Description of the Bedrock Knowledge Base"
  type        = string
  default     = "Knowledge base for document querying system"
}

variable "s3_bucket_name" {
  description = "Name of the S3 bucket for documents"
  type        = string
}

variable "s3_bucket_arn" {
  description = "ARN of the S3 bucket for documents"
  type        = string
}

variable "aurora_arn" {
  description = "ARN of the Aurora cluster"
  type        = string
}

variable "aurora_secret_arn" {
  description = "ARN of the Secrets Manager secret for Aurora"
  type        = string
}

variable "aurora_cluster_arn" {
  description = "ARN of the Aurora cluster (alias)"
  type        = string
}

variable "database_name" {
  description = "Name of the database"
  type        = string
}

variable "table_name" {
  description = "Name of the table for vector storage"
  type        = string
  default     = "bedrock_integration.bedrock_kb"
}

variable "secret_arn" {
  description = "ARN of the Secrets Manager secret (alias)"
  type        = string
}

variable "bedrock_s3_role_arn" {
  description = "ARN of the IAM role for Bedrock to access S3"
  type        = string
}
