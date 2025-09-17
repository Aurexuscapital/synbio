# SynBio Cloud Infrastructure Variables

variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "synbio-cloud"
}

# Domain and SSL
variable "domain_name" {
  description = "Domain name for the application"
  type        = string
  default     = ""
}

variable "certificate_arn" {
  description = "ACM certificate ARN for HTTPS"
  type        = string
  default     = ""
}

# Database
variable "db_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.t3.micro"
}

variable "db_allocated_storage" {
  description = "RDS allocated storage in GB"
  type        = number
  default     = 20
}

variable "db_max_allocated_storage" {
  description = "RDS maximum allocated storage in GB"
  type        = number
  default     = 100
}

# ECS
variable "ecs_cpu" {
  description = "ECS CPU units"
  type        = number
  default     = 256
}

variable "ecs_memory" {
  description = "ECS memory in MB"
  type        = number
  default     = 512
}

variable "ecs_desired_count" {
  description = "ECS desired task count"
  type        = number
  default     = 1
}

# S3
variable "s3_bucket_prefix" {
  description = "S3 bucket name prefix"
  type        = string
  default     = "synbio-cloud"
}

# Secrets
variable "jwt_secret" {
  description = "JWT secret for authentication"
  type        = string
  sensitive   = true
  default     = ""
}

variable "llm_api_key" {
  description = "LLM API key"
  type        = string
  sensitive   = true
  default     = ""
}

variable "lab_api_key" {
  description = "Lab provider API key"
  type        = string
  sensitive   = true
  default     = ""
}

variable "stripe_key" {
  description = "Stripe API key"
  type        = string
  sensitive   = true
  default     = ""
}

# Tags
variable "tags" {
  description = "Common tags for all resources"
  type        = map(string)
  default = {
    Project     = "synbio-cloud"
    Environment = "dev"
    ManagedBy   = "terraform"
  }
}



