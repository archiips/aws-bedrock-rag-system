output "cluster_endpoint" {
  description = "The cluster endpoint"
  value       = aws_rds_cluster.aurora.endpoint
}

output "cluster_reader_endpoint" {
  description = "The cluster reader endpoint"
  value       = aws_rds_cluster.aurora.reader_endpoint
}

output "cluster_arn" {
  description = "The ARN of the cluster"
  value       = aws_rds_cluster.aurora.arn
}

output "cluster_id" {
  description = "The ID of the cluster"
  value       = aws_rds_cluster.aurora.id
}

output "cluster_resource_id" {
  description = "The Resource ID of the cluster"
  value       = aws_rds_cluster.aurora.cluster_resource_id
}
