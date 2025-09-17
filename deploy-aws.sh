#!/bin/bash

# SynBio Cloud AWS Deployment Script
set -e

echo "🚀 Deploying SynBio Cloud to AWS..."

# Get AWS account info
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
AWS_REGION="us-east-1"
RDS_ENDPOINT="synbio-cloud-dev-db.c2xsus2osc4g.us-east-1.rds.amazonaws.com"
S3_BUCKET="synbio-cloud-dev-d3jyyq7i"

echo "📋 AWS Resources:"
echo "  Account ID: $AWS_ACCOUNT_ID"
echo "  Region: $AWS_REGION"
echo "  RDS Endpoint: $RDS_ENDPOINT"
echo "  S3 Bucket: $S3_BUCKET"

# Create production environment file
echo "📝 Creating production environment configuration..."
cat > .env.production << EOF
# SynBio Cloud Production Environment Configuration

# Database (AWS RDS)
DB_URL=postgresql+psycopg2://synbio:password@$RDS_ENDPOINT:5432/synbio
POSTGRES_HOST=$RDS_ENDPOINT
POSTGRES_PORT=5432
POSTGRES_DB=synbio
POSTGRES_USER=synbio
POSTGRES_PASSWORD=password

# Object Storage (AWS S3)
S3_BUCKET=$S3_BUCKET
S3_REGION=$AWS_REGION
S3_ENDPOINT=https://s3.$AWS_REGION.amazonaws.com
S3_ACCESS_KEY=
S3_SECRET_KEY=

# Authentication
JWT_ISSUER=
JWT_AUDIENCE=synbio-cloud
JWT_JWKS_URL=
JWT_SECRET=your-jwt-secret-for-production

# LLMs (OpenAI as primary, Bedrock as fallback)
LLM_PROVIDER=openai
OPENAI_API_KEY=${OPENAI_API_KEY}
ANTHROPIC_API_KEY=
OPENAI_API_BASE=https://api.openai.com/v1

# AWS Bedrock (Claude/Titan) - Fallback
AWS_REGION=$AWS_REGION
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_SESSION_TOKEN=
BEDROCK_MODEL_JSON=anthropic.claude-3-haiku-20240307-v1:0
BEDROCK_MODEL_TEXT=anthropic.claude-3-sonnet-20240229-v1:0
BEDROCK_MODEL_EMBED=amazon.titan-embed-text-v2:0

# Embeddings
EMBEDDING_PROVIDER=openai
OPENAI_EMBED_MODEL=text-embedding-3-large

# Structure folding
STRUCTURE_PROVIDER=esmfold
STRUCTURE_API_ENDPOINT=http://structure-svc:8000/predict
STRUCTURE_API_AUTH=

# Metabolic
METABOLIC_PROVIDER=cobrapy

# Docking (optional)
DOCKING_PROVIDER=none

# Lab vendor
LAB_PROVIDER=mock
LAB_API_BASE=https://api.emeraldcloudlab.com/v1
LAB_API_KEY=
LAB_WEBHOOK_SECRET=replace_me

# Safety
SAFETY_PROVIDER=hybrid
SAFETY_MODERATION_MODEL=omni-moderation-latest

# Billing
STRIPE_KEY=

# Prefect
PREFECT_API_URL=http://prefect:4200/api
PREFECT_UI_URL=http://localhost:4200

# Monitoring
LOG_LEVEL=INFO
OTEL_EXPORTER_OTLP_ENDPOINT=
EOF

echo "✅ Production environment created"

# Test database connection
echo "🔍 Testing database connection..."
if docker run --rm postgres:15 psql -h $RDS_ENDPOINT -U synbio -d synbio -c "SELECT 1;" > /dev/null 2>&1; then
    echo "✅ Database connection successful"
else
    echo "❌ Database connection failed - please check RDS security groups"
    echo "   Make sure port 5432 is open for your IP address"
fi

# Test S3 access
echo "🔍 Testing S3 access..."
if aws s3 ls s3://$S3_BUCKET/ > /dev/null 2>&1; then
    echo "✅ S3 access successful"
else
    echo "❌ S3 access failed - please check IAM permissions"
fi

# Update docker-compose for production
echo "🐳 Updating Docker Compose for production..."
cat > docker-compose.production.yml << EOF
services:
  api:
    build:
      context: .
      dockerfile: infra/docker/api/Dockerfile
    environment:
      - DB_URL=postgresql+psycopg2://synbio:password@$RDS_ENDPOINT:5432/synbio
      - S3_BUCKET=$S3_BUCKET
      - S3_REGION=$AWS_REGION
      - LLM_PROVIDER=openai
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - AWS_REGION=$AWS_REGION
    ports:
      - "8080:8080"
    depends_on:
      - postgres
    networks:
      - synbio-network

  web:
    build:
      context: .
      dockerfile: infra/docker/web/Dockerfile
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8080
    ports:
      - "3000:3000"
    depends_on:
      - api
    networks:
      - synbio-network

  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: synbio
      POSTGRES_USER: synbio
      POSTGRES_PASSWORD: password
    ports:
      - "5433:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - synbio-network

  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: minio
      MINIO_ROOT_PASSWORD: miniosecret
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data
    networks:
      - synbio-network

networks:
  synbio-network:
    driver: bridge

volumes:
  postgres_data:
  minio_data:
EOF

echo "✅ Docker Compose production file created"

# Build and start services
echo "🔨 Building and starting services..."
docker compose -f docker-compose.production.yml build
docker compose -f docker-compose.production.yml up -d

echo "⏳ Waiting for services to start..."
sleep 10

# Test API health
echo "🔍 Testing API health..."
if curl -s http://localhost:8080/health | grep -q "healthy"; then
    echo "✅ API is healthy"
else
    echo "❌ API health check failed"
fi

# Test web interface
echo "🔍 Testing web interface..."
if curl -s http://localhost:3000 | grep -q "SynBio Cloud"; then
    echo "✅ Web interface is accessible"
else
    echo "❌ Web interface check failed"
fi

echo ""
echo "🎉 Deployment complete!"
echo ""
echo "📊 Services:"
echo "  🌐 Web Interface: http://localhost:3000"
echo "  🔌 API: http://localhost:8080"
echo "  📚 API Docs: http://localhost:8080/docs"
echo "  🗄️  Database: $RDS_ENDPOINT:5432"
echo "  📦 S3 Bucket: $S3_BUCKET"
echo ""
echo "🔧 Next steps:"
echo "  1. Open http://localhost:3000 in your browser"
echo "  2. Try the Text-to-Design feature"
echo "  3. Check the API documentation at http://localhost:8080/docs"
echo ""
echo "📝 To view logs:"
echo "  docker compose -f docker-compose.production.yml logs -f"
echo ""
echo "🛑 To stop services:"
echo "  docker compose -f docker-compose.production.yml down"



