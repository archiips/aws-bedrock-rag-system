output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.main.id
}

output "private_subnet_ids" {
  description = "Private subnet IDs"
  value       = [aws_subnet.private_1.id, aws_subnet.private_2.id]
}

output "aurora_cluster_endpoint" {
  description = "Aurora cluster endpoint"
  value       = module.aurora_serverless.cluster_endpoint
}

output "aurora_cluster_arn" {
  description = "Aurora cluster ARN"
  value       = module.aurora_serverless.cluster_arn
}

output "database_name" {
  description = "Database name"
  value       = var.database_name
}

output "secret_arn" {
  description = "Secrets Manager ARN for Aurora credentials"
  value       = aws_secretsmanager_secret.aurora_credentials.arn
}

output "s3_bucket_name" {
  description = "S3 bucket name for documents"
  value       = aws_s3_bucket.documents.id
}

output "s3_bucket_arn" {
  description = "S3 bucket ARN"
  value       = aws_s3_bucket.documents.arn
}

output "bedrock_s3_role_arn" {
  description = "IAM role ARN for Bedrock to access S3"
  value       = aws_iam_role.bedrock_s3_role.arn
}

output "aurora_security_group_id" {
  description = "Security group ID for Aurora"
  value       = aws_security_group.aurora.id
}