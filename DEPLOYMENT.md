# SynBio Cloud Deployment Guide

This guide covers deploying SynBio Cloud to AWS using Terraform.

## Prerequisites

- AWS CLI configured with appropriate permissions
- Terraform >= 1.0
- Docker and Docker Compose
- Node.js 18+ and Python 3.11+

## Quick Start

### 1. Local Development

```bash
# Clone and setup
git clone <repo-url>
cd synbio-cloud
cp env.example .env

# Edit .env with your API keys
nano .env

# Start all services
make dev
```

### 2. AWS Deployment

#### Phase 1: Alpha Deployment (App Runner)

```bash
# Configure AWS credentials
aws configure

# Set up Terraform variables
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
nano terraform.tfvars

# Deploy infrastructure
terraform init
terraform plan
terraform apply
```

#### Phase 2: Production Deployment (ECS Fargate)

```bash
# Use production configuration
cp terraform.tfvars.example prod.tfvars
nano prod.tfvars

# Deploy with production settings
terraform apply -var-file="prod.tfvars"
```

## Infrastructure Components

### Core Services
- **RDS PostgreSQL**: Multi-AZ database with encryption
- **S3 Buckets**: Object storage with lifecycle policies
- **ECS Fargate**: Containerized applications
- **Application Load Balancer**: Traffic distribution
- **CloudFront**: CDN for web assets

### Security
- **VPC**: Isolated network environment
- **Security Groups**: Network access control
- **Secrets Manager**: Secure credential storage
- **IAM Roles**: Least privilege access

### Monitoring
- **CloudWatch Logs**: Centralized logging
- **CloudWatch Metrics**: Performance monitoring
- **X-Ray Tracing**: Distributed tracing (optional)

## Environment Configuration

### Development
```hcl
environment = "dev"
db_instance_class = "db.t3.micro"
ecs_cpu = 256
ecs_memory = 512
ecs_desired_count = 1
```

### Production
```hcl
environment = "prod"
db_instance_class = "db.r5.large"
ecs_cpu = 1024
ecs_memory = 2048
ecs_desired_count = 3
```

## Provider Configuration

### LLM Providers
```bash
# OpenAI
LLM_PROVIDER=openai
LLM_API_KEY=sk-...

# Anthropic
LLM_PROVIDER=anthropic
LLM_API_KEY=sk-ant-...

# Vertex AI
LLM_PROVIDER=vertex
LLM_API_KEY=...
```

### Lab Providers
```bash
# Mock (for testing)
LAB_PROVIDER=mock

# Emerald Cloud Lab
LAB_PROVIDER=ecl
LAB_API_KEY=...

# Strateos
LAB_PROVIDER=strateos
LAB_API_KEY=...
```

## Database Migrations

```bash
# Run migrations
make migrate

# Seed demo data
make seed
```

## Monitoring and Logs

### CloudWatch Logs
- API logs: `/aws/ecs/synbio-cloud-prod-api`
- Worker logs: `/aws/ecs/synbio-cloud-prod-worker`
- Web logs: `/aws/ecs/synbio-cloud-prod-web`

### Health Checks
```bash
# API health
curl https://your-domain.com/api/health

# Web health
curl https://your-domain.com/
```

## Scaling

### Horizontal Scaling
```bash
# Scale ECS services
aws ecs update-service \
  --cluster synbio-cloud-prod \
  --service api \
  --desired-count 5
```

### Database Scaling
```bash
# Scale RDS instance
aws rds modify-db-instance \
  --db-instance-identifier synbio-cloud-prod-db \
  --db-instance-class db.r5.xlarge
```

## Backup and Recovery

### Database Backups
- Automated daily backups (7-day retention)
- Point-in-time recovery enabled
- Cross-region backup replication (optional)

### Application Backups
- S3 versioning enabled
- Cross-region replication for critical data
- Infrastructure as Code for disaster recovery

## Security Considerations

### Network Security
- Private subnets for databases and workers
- Public subnets only for load balancers
- Security groups with minimal required access

### Data Protection
- Encryption at rest (RDS, S3, EBS)
- Encryption in transit (TLS 1.2+)
- Secrets stored in AWS Secrets Manager

### Compliance
- Audit logging for all operations
- Data retention policies
- Biosecurity screening and blocking

## Troubleshooting

### Common Issues

1. **Database Connection Issues**
   ```bash
   # Check security groups
   aws ec2 describe-security-groups --group-ids sg-xxx
   
   # Check RDS status
   aws rds describe-db-instances --db-instance-identifier synbio-cloud-prod-db
   ```

2. **ECS Service Issues**
   ```bash
   # Check service status
   aws ecs describe-services --cluster synbio-cloud-prod --services api
   
   # Check task logs
   aws logs tail /aws/ecs/synbio-cloud-prod-api --follow
   ```

3. **Load Balancer Issues**
   ```bash
   # Check target health
   aws elbv2 describe-target-health --target-group-arn arn:aws:elasticloadbalancing:...
   ```

### Log Analysis
```bash
# API errors
aws logs filter-log-events \
  --log-group-name /aws/ecs/synbio-cloud-prod-api \
  --filter-pattern "ERROR"

# Performance issues
aws logs filter-log-events \
  --log-group-name /aws/ecs/synbio-cloud-prod-api \
  --filter-pattern "slow"
```

## Cost Optimization

### Development Environment
- Use t3.micro instances
- Single AZ deployment
- Minimal storage allocation

### Production Environment
- Reserved instances for predictable workloads
- Spot instances for batch processing
- S3 lifecycle policies for cost reduction

## Maintenance

### Regular Tasks
- Security updates
- Dependency updates
- Performance monitoring
- Cost analysis

### Backup Verification
- Test restore procedures
- Verify backup integrity
- Document recovery procedures

## Support

For issues and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review CloudWatch logs
- Contact the development team



