variable "knowledge_base_name" {
  description = "Name of the Bedrock Knowledge Base"
  type        = string
}

variable "knowledge_base_description" {
  description = "Description of the Bedrock Knowledge Base"
  type        = string
}

variable "s3_bucket_name" {
  description = "Name of the S3 bucket"
  type        = string
}

variable "s3_bucket_arn" {
  description = "ARN of the S3 bucket"
  type        = string
}

variable "aurora_arn" {
  description = "ARN of the Aurora cluster"
  type        = string
}

variable "aurora_secret_arn" {
  description = "ARN of the Secrets Manager secret for Aurora credentials"
  type        = string
}

variable "database_name" {
  description = "Name of the database"
  type        = string
}

variable "table_name" {
  description = "Name of the table (schema.table format)"
  type        = string
}

variable "aurora_db_name" {
  description = "Database name for Aurora"
  type        = string
}

variable "aurora_table_name" {
  description = "Table name for vector storage"
  type        = string
}

variable "aurora_primary_key_field" {
  description = "Primary key field name"
  type        = string
  default     = "id"
}

variable "aurora_verctor_field" {
  description = "Vector field name"
  type        = string
  default     = "embedding"
}

variable "aurora_text_field" {
  description = "Text field name"
  type        = string
  default     = "chunks"
}

variable "aurora_metadata_field" {
  description = "Metadata field name"
  type        = string
  default     = "metadata"
}