# S3 Module Outputs

output "main_bucket_name" {
  description = "Main S3 bucket name"
  value       = aws_s3_bucket.main.bucket
}

output "main_bucket_arn" {
  description = "Main S3 bucket ARN"
  value       = aws_s3_bucket.main.arn
}

output "main_bucket_domain_name" {
  description = "Main S3 bucket domain name"
  value       = aws_s3_bucket.main.bucket_domain_name
}

output "static_bucket_name" {
  description = "Static S3 bucket name"
  value       = aws_s3_bucket.static.bucket
}

output "static_bucket_arn" {
  description = "Static S3 bucket ARN"
  value       = aws_s3_bucket.static.arn
}

output "static_bucket_domain_name" {
  description = "Static S3 bucket domain name"
  value       = aws_s3_bucket.static.bucket_domain_name
}



