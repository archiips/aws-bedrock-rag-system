terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

module "bedrock_kb" {
  source = "../modules/bedrock_kb"

  knowledge_base_name        = var.knowledge_base_name
  knowledge_base_description = var.knowledge_base_description
  s3_bucket_name             = var.s3_bucket_name
  s3_bucket_arn              = var.s3_bucket_arn
  aurora_arn                 = var.aurora_arn
  aurora_secret_arn          = var.aurora_secret_arn
  database_name              = var.database_name
  table_name                 = var.table_name
  aurora_db_name             = var.database_name
  aurora_table_name          = var.table_name
  aurora_primary_key_field   = "id"
  aurora_verctor_field       = "embedding"
  aurora_text_field          = "chunks"
  aurora_metadata_field      = "metadata"
}

# IAM Role for Bedrock Knowledge Base
resource "aws_iam_role" "bedrock_kb_role" {
  name = "${var.knowledge_base_name}-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "bedrock.amazonaws.com"
        }
        Condition = {
          StringEquals = {
            "aws:SourceAccount" = data.aws_caller_identity.current.account_id
          }
          ArnLike = {
            "aws:SourceArn" = "arn:aws:bedrock:${var.aws_region}:${data.aws_caller_identity.current.account_id}:knowledge-base/*"
          }
        }
      }
    ]
  })
}

# Policy for Bedrock to access S3
resource "aws_iam_role_policy" "bedrock_kb_s3_policy" {
  name = "${var.knowledge_base_name}-s3-policy"
  role = aws_iam_role.bedrock_kb_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:ListBucket"
        ]
        Resource = [
          var.s3_bucket_arn,
          "${var.s3_bucket_arn}/*"
        ]
      }
    ]
  })
}

# Policy for Bedrock to access RDS
resource "aws_iam_role_policy" "bedrock_kb_rds_policy" {
  name = "${var.knowledge_base_name}-rds-policy"
  role = aws_iam_role.bedrock_kb_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "rds-data:ExecuteStatement",
          "rds-data:BatchExecuteStatement"
        ]
        Resource = var.aurora_cluster_arn
      },
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue"
        ]
        Resource = var.secret_arn
      }
    ]
  })
}

# Policy for Bedrock model invocation
resource "aws_iam_role_policy" "bedrock_kb_model_policy" {
  name = "${var.knowledge_base_name}-model-policy"
  role = aws_iam_role.bedrock_kb_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "bedrock:InvokeModel"
        ]
        Resource = "arn:aws:bedrock:${var.aws_region}::foundation-model/amazon.titan-embed-text-v2:0"
      }
    ]
  })
}

data "aws_caller_identity" "current" {}