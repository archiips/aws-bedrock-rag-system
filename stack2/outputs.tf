output "bedrock_knowledge_base_id" {
  value = module.bedrock_kb.id
}

output "bedrock_knowledge_base_arn" {
  value = module.bedrock_kb.arn
}

output "bedrock_kb_role_arn" {
  description = "ARN of the IAM role for Bedrock Knowledge Base"
  value       = aws_iam_role.bedrock_kb_role.arn
}

output "bedrock_kb_role_name" {
  description = "Name of the IAM role for Bedrock Knowledge Base"
  value       = aws_iam_role.bedrock_kb_role.name
}
