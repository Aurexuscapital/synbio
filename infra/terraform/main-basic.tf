# SynBio Cloud Basic Infrastructure
# This deploys only the essential infrastructure

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = var.tags
  }
}

# Data sources
data "aws_caller_identity" "current" {}
data "aws_availability_zones" "available" {
  state = "available"
}

# VPC and Networking
module "vpc" {
  source = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"
  
  name = "${var.project_name}-vpc"
  cidr = "10.0.0.0/16"
  
  azs             = slice(data.aws_availability_zones.available.names, 0, 2)
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]
  
  enable_nat_gateway = true
  enable_vpn_gateway = false
  enable_dns_hostnames = true
  enable_dns_support = true
  
  tags = {
    Name = "${var.project_name}-vpc"
  }
}

# RDS Database
module "rds" {
  source = "./modules/rds"
  
  project_name = var.project_name
  environment  = var.environment
  
  vpc_id = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnets
  
  instance_class = var.db_instance_class
  allocated_storage = var.db_allocated_storage
  max_allocated_storage = var.db_max_allocated_storage
  
  tags = var.tags
}

# S3 Buckets
module "s3" {
  source = "./modules/s3"
  
  project_name = var.project_name
  environment  = var.environment
  bucket_prefix = var.s3_bucket_prefix
  
  tags = var.tags
}

# Secrets Manager
resource "aws_secretsmanager_secret" "app_secrets" {
  name = "${var.project_name}-${var.environment}-secrets"
  description = "Application secrets for SynBio Cloud"
  
  tags = var.tags
}

resource "aws_secretsmanager_secret_version" "app_secrets" {
  secret_id = aws_secretsmanager_secret.app_secrets.id
  secret_string = jsonencode({
    jwt_secret = var.jwt_secret
    llm_api_key = var.llm_api_key
    lab_api_key = var.lab_api_key
    stripe_key = var.stripe_key
    db_password = module.rds.db_password
  })
}

# CloudWatch Log Groups
resource "aws_cloudwatch_log_group" "api_logs" {
  name = "/aws/ecs/${var.project_name}-${var.environment}-api"
  retention_in_days = 30
  
  tags = var.tags
}

resource "aws_cloudwatch_log_group" "worker_logs" {
  name = "/aws/ecs/${var.project_name}-${var.environment}-worker"
  retention_in_days = 30
  
  tags = var.tags
}

resource "aws_cloudwatch_log_group" "web_logs" {
  name = "/aws/ecs/${var.project_name}-${var.environment}-web"
  retention_in_days = 30
  
  tags = var.tags
}



