variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "bedrock-kb"
}

variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "database_name" {
  description = "Name of the Aurora database"
  type        = string
  default     = "bedrockdb"
}

variable "master_username" {
  description = "Master username for Aurora"
  type        = string
  default     = "dbadmin"
}
