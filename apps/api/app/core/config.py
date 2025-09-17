"""
Configuration settings for the SynBio Cloud API
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Configuration
    api_port: int = 8080
    api_host: str = "0.0.0.0"
    debug: bool = False
    
    # Database
    postgres_url: str = "postgresql+psycopg2://synbio:password@postgres:5432/synbio"
    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "synbio"
    postgres_user: str = "synbio"
    postgres_password: str = "password"
    
    # Object Storage (S3/MinIO)
    s3_endpoint: str = "http://minio:9000"
    s3_bucket: str = "synbio-dev"
    s3_access_key: str = "minio"
    s3_secret_key: str = "miniosecret"
    s3_region: str = "us-east-1"
    
    # Authentication
    jwt_issuer: Optional[str] = None
    jwt_audience: str = "synbio-cloud"
    jwt_jwks_url: Optional[str] = None
    jwt_secret: str = "your-jwt-secret-for-local-dev"
    
    # Providers
    llm_provider: str = "bedrock"
    llm_api_key: Optional[str] = None
    perplexity_api_key: Optional[str] = None
    bedrock_region: str = "us-east-1"
    bedrock_model: str = "anthropic.claude-3-sonnet-20240229-v1:0"
    bedrock_haiku_model: str = "anthropic.claude-3-5-haiku-20241022-v1:0"
    bedrock_sonnet4_model: str = "anthropic.claude-sonnet-4-20250514-v1:0"
    titan_embeddings_model: str = "amazon.titan-embed-text-v2:0"
    structure_provider: str = "openfold"
    structure_api_endpoint: Optional[str] = None
    metabolic_provider: str = "cobrapy"
    safety_provider: str = "custom"
    lab_provider: str = "mock"
    lab_api_key: Optional[str] = None
    
    # Billing
    stripe_key: Optional[str] = None
    
    # Prefect
    prefect_api_url: str = "http://prefect:4200/api"
    prefect_ui_url: str = "http://localhost:4200"
    
    # Monitoring
    log_level: str = "INFO"
    otel_exporter_otlp_endpoint: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
