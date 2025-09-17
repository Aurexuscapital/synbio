#!/bin/bash

# SynBio Cloud Simple AWS Deployment Script
# This script deploys the infrastructure without ECS (for now)

set -e

echo "🚀 SynBio Cloud Simple AWS Deployment"
echo "====================================="

# Check if AWS CLI is configured
if ! aws sts get-caller-identity > /dev/null 2>&1; then
    echo "❌ AWS CLI not configured. Please run 'aws configure' first."
    exit 1
fi

echo "✅ AWS CLI configured"

# Get AWS account info
AWS_ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
AWS_REGION=$(aws configure get region)
echo "📋 AWS Account: $AWS_ACCOUNT"
echo "🌍 AWS Region: $AWS_REGION"

# Create .env file from example
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp env.example .env
    echo "✅ .env file created. Please edit it with your API keys if needed."
fi

# Check if Terraform is installed
if ! command -v terraform &> /dev/null; then
    echo "❌ Terraform not found. Please install Terraform first."
    echo "   Visit: https://developer.hashicorp.com/terraform/downloads"
    exit 1
fi

echo "✅ Terraform found"

# Navigate to terraform directory
cd infra/terraform

# Initialize Terraform
echo "🔧 Initializing Terraform..."
terraform init

# Create terraform.tfvars if it doesn't exist
if [ ! -f terraform.tfvars ]; then
    echo "📝 Creating terraform.tfvars..."
    cat > terraform.tfvars << EOF
# SynBio Cloud Terraform Variables
aws_region = "$AWS_REGION"
environment = "dev"
project_name = "synbio-cloud"

# Domain (optional - leave empty for ALB DNS)
domain_name = ""
certificate_arn = ""

# Database
db_instance_class = "db.t3.micro"
db_allocated_storage = 20
db_max_allocated_storage = 100

# ECS
ecs_cpu = 256
ecs_memory = 512
ecs_desired_count = 1

# S3
s3_bucket_prefix = "synbio-cloud"

# Secrets (will be stored in AWS Secrets Manager)
jwt_secret = "your-jwt-secret-change-this"
llm_api_key = "sk-proj-***"  # Replace with your actual OpenAI API key
lab_api_key = ""
stripe_key = ""

# Tags
tags = {
  Project     = "synbio-cloud"
  Environment = "dev"
  ManagedBy   = "terraform"
  Owner       = "harshajay"
}
EOF
    echo "✅ terraform.tfvars created"
fi

# Create a simplified main.tf that only deploys infrastructure
echo "📝 Creating simplified infrastructure..."
cat > main-simple.tf << 'EOF'
# SynBio Cloud Simplified Infrastructure
# This deploys only the basic infrastructure without ECS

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
EOF

# Plan the deployment
echo "📋 Planning deployment..."
terraform plan -var-file="terraform.tfvars" -var-file="main-simple.tf"

# Ask for confirmation
echo ""
echo "⚠️  This will create AWS resources that may incur costs."
echo "💰 Estimated monthly cost: $15-30 for basic infrastructure"
echo ""
read -p "Do you want to proceed with deployment? (y/N): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🚀 Deploying to AWS..."
    terraform apply -var-file="terraform.tfvars" -var-file="main-simple.tf" -auto-approve
    
    echo ""
    echo "🎉 Infrastructure deployment completed!"
    echo ""
    echo "📊 Deployment Summary:"
    echo "===================="
    terraform output
    
    echo ""
    echo "🔗 Next Steps:"
    echo "============="
    echo "1. Your infrastructure is ready!"
    echo "2. Database endpoint: $(terraform output -raw db_endpoint)"
    echo "3. S3 bucket: $(terraform output -raw s3_bucket_name)"
    echo "4. VPC ID: $(terraform output -raw vpc_id)"
    echo ""
    echo "📝 To deploy the application:"
    echo "1. Build Docker images and push to ECR"
    echo "2. Deploy ECS services"
    echo "3. Or run locally with 'make dev' and connect to AWS resources"
    
else
    echo "❌ Deployment cancelled"
    exit 1
fi



