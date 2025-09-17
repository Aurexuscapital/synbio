"""
Production settings for SynBio Cloud API
"""

from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import Optional, Dict, Any
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Configuration
    api_port: int = Field(default=8080, description="API server port")
    api_host: str = Field(default="0.0.0.0", description="API server host")
    debug: bool = Field(default=False, description="Debug mode")
    
    # Database
    db_url: str = Field(
        default="postgresql+psycopg2://synbio:password@postgres:5432/synbio",
        description="Database connection URL"
    )
    postgres_host: str = Field(default="postgres", description="PostgreSQL host")
    postgres_port: int = Field(default=5432, description="PostgreSQL port")
    postgres_db: str = Field(default="synbio", description="PostgreSQL database name")
    postgres_user: str = Field(default="synbio", description="PostgreSQL username")
    postgres_password: str = Field(default="password", description="PostgreSQL password")
    
    # Object Storage (S3/MinIO)
    s3_bucket: str = Field(default="synbio-artifacts", description="S3 bucket name")
    s3_region: str = Field(default="ap-southeast-2", description="S3 region")
    s3_endpoint: str = Field(default="http://minio:9000", description="S3 endpoint")
    s3_access_key: str = Field(default="minio", description="S3 access key")
    s3_secret_key: str = Field(default="miniosecret", description="S3 secret key")
    
    # Authentication
    jwt_issuer: Optional[str] = Field(default=None, description="JWT issuer")
    jwt_audience: str = Field(default="synbio-cloud", description="JWT audience")
    jwt_jwks_url: Optional[str] = Field(default=None, description="JWT JWKS URL")
    jwt_secret: str = Field(default="your-jwt-secret-for-local-dev", description="JWT secret")
    
    # LLM Providers
    llm_provider: str = Field(default="openai", description="Primary LLM provider")
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    openai_api_base: str = Field(default="https://api.openai.com/v1", description="OpenAI API base URL")
    
    # AWS Bedrock
    aws_region: str = Field(default="us-east-1", description="AWS region")
    aws_access_key_id: Optional[str] = Field(default=None, description="AWS access key ID")
    aws_secret_access_key: Optional[str] = Field(default=None, description="AWS secret access key")
    aws_session_token: Optional[str] = Field(default=None, description="AWS session token")
    bedrock_model_json: str = Field(
        default="anthropic.claude-3-haiku-20240307-v1:0",
        description="Bedrock model for JSON generation"
    )
    bedrock_model_text: str = Field(
        default="anthropic.claude-3-sonnet-20240229-v1:0",
        description="Bedrock model for text generation"
    )
    bedrock_model_embed: str = Field(
        default="amazon.titan-embed-text-v2:0",
        description="Bedrock model for embeddings"
    )
    
    # Embeddings
    embedding_provider: str = Field(default="openai", description="Embedding provider")
    openai_embed_model: str = Field(
        default="text-embedding-3-large",
        description="OpenAI embedding model"
    )
    
    # Structure Prediction
    structure_provider: str = Field(default="esmfold", description="Structure prediction provider")
    structure_api_endpoint: str = Field(
        default="http://structure-svc:8000/predict",
        description="Structure prediction API endpoint"
    )
    structure_api_auth: Optional[str] = Field(default=None, description="Structure API auth token")
    
    # Metabolic Analysis
    metabolic_provider: str = Field(default="cobrapy", description="Metabolic analysis provider")
    
    # Docking
    docking_provider: str = Field(default="none", description="Docking provider")
    
    # Lab Providers
    lab_provider: str = Field(default="ecl", description="Lab provider (ecl/strateos)")
    lab_api_base: str = Field(
        default="https://api.emeraldcloudlab.com/v1",
        description="Lab API base URL"
    )
    lab_api_key: Optional[str] = Field(default=None, description="Lab API key")
    lab_webhook_secret: str = Field(default="replace_me", description="Lab webhook secret")
    
    # Safety
    safety_provider: str = Field(default="hybrid", description="Safety provider")
    safety_moderation_model: str = Field(
        default="omni-moderation-latest",
        description="Safety moderation model"
    )
    
    # Billing
    stripe_key: Optional[str] = Field(default=None, description="Stripe API key")
    
    # Prefect
    prefect_api_url: str = Field(default="http://prefect:4200/api", description="Prefect API URL")
    prefect_ui_url: str = Field(default="http://localhost:4200", description="Prefect UI URL")
    
    # Monitoring
    log_level: str = Field(default="INFO", description="Log level")
    otel_exporter_otlp_endpoint: Optional[str] = Field(
        default=None,
        description="OpenTelemetry OTLP endpoint"
    )
    
    @validator('llm_provider')
    def validate_llm_provider(cls, v):
        if v not in ['openai', 'bedrock']:
            raise ValueError('LLM provider must be "openai" or "bedrock"')
        return v
    
    @validator('embedding_provider')
    def validate_embedding_provider(cls, v):
        if v not in ['openai', 'bedrock']:
            raise ValueError('Embedding provider must be "openai" or "bedrock"')
        return v
    
    @validator('structure_provider')
    def validate_structure_provider(cls, v):
        if v not in ['esmfold', 'alphafold', 'none']:
            raise ValueError('Structure provider must be "esmfold", "alphafold", or "none"')
        return v
    
    @validator('metabolic_provider')
    def validate_metabolic_provider(cls, v):
        if v not in ['cobrapy', 'none']:
            raise ValueError('Metabolic provider must be "cobrapy" or "none"')
        return v
    
    @validator('lab_provider')
    def validate_lab_provider(cls, v):
        if v not in ['ecl', 'strateos', 'mock']:
            raise ValueError('Lab provider must be "ecl", "strateos", or "mock"')
        return v
    
    @validator('safety_provider')
    def validate_safety_provider(cls, v):
        if v not in ['hybrid', 'rules', 'llm', 'none']:
            raise ValueError('Safety provider must be "hybrid", "rules", "llm", or "none"')
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
