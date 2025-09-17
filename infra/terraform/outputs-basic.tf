# SynBio Cloud Basic Infrastructure Outputs

output "vpc_id" {
  description = "VPC ID"
  value       = module.vpc.vpc_id
}

output "private_subnet_ids" {
  description = "Private subnet IDs"
  value       = module.vpc.private_subnets
}

output "public_subnet_ids" {
  description = "Public subnet IDs"
  value       = module.vpc.public_subnets
}

output "db_endpoint" {
  description = "RDS instance endpoint"
  value       = module.rds.db_instance_endpoint
  sensitive   = true
}

output "db_name" {
  description = "RDS database name"
  value       = module.rds.db_name
}

output "s3_bucket_name" {
  description = "Main S3 bucket name"
  value       = module.s3.main_bucket_name
}

output "s3_bucket_arn" {
  description = "Main S3 bucket ARN"
  value       = module.s3.main_bucket_arn
}

output "secrets_manager_arn" {
  description = "Secrets Manager secret ARN"
  value       = aws_secretsmanager_secret.app_secrets.arn
}

output "aws_region" {
  description = "AWS Region"
  value       = var.aws_region
}

output "aws_account_id" {
  description = "AWS Account ID"
  value       = data.aws_caller_identity.current.account_id
}



