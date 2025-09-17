"""
Embedding Provider implementations for OpenAI and AWS Bedrock
"""

import json
import asyncio
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Union
import structlog
import httpx
import boto3
from botocore.exceptions import ClientError

logger = structlog.get_logger()


class EmbeddingProvider(ABC):
    """Abstract base class for embedding providers"""
    
    @abstractmethod
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for a list of texts"""
        pass
    
    @abstractmethod
    async def get_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text"""
        pass


class OpenAIEmbeddingProvider(EmbeddingProvider):
    """OpenAI embedding provider implementation"""
    
    def __init__(self, api_key: str, model: str = "text-embedding-3-large", api_base: str = "https://api.openai.com/v1"):
        self.api_key = api_key
        self.model = model
        self.api_base = api_base
        self.client = httpx.AsyncClient(
            base_url=api_base,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            timeout=30.0
        )
    
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts"""
        try:
            response = await self.client.post(
                "/embeddings",
                json={
                    "model": self.model,
                    "input": texts,
                    "encoding_format": "float"
                }
            )
            response.raise_for_status()
            
            result = response.json()
            return [item["embedding"] for item in result["data"]]
            
        except Exception as e:
            logger.error("OpenAI embeddings failed", error=str(e))
            raise
    
    async def get_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text"""
        embeddings = await self.get_embeddings([text])
        return embeddings[0]
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


class BedrockEmbeddingProvider(EmbeddingProvider):
    """AWS Bedrock embedding provider implementation using Titan"""
    
    def __init__(
        self,
        region: str = "us-east-1",
        model: str = "amazon.titan-embed-text-v2:0",
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        session_token: Optional[str] = None
    ):
        self.region = region
        self.model = model
        
        # Initialize Bedrock client
        session_kwargs = {"region_name": region}
        if access_key and secret_key:
            session_kwargs.update({
                "aws_access_key_id": access_key,
                "aws_secret_access_key": secret_key
            })
            if session_token:
                session_kwargs["aws_session_token"] = session_token
        
        session = boto3.Session(**session_kwargs)
        self.client = session.client('bedrock-runtime')
    
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts using Titan"""
        try:
            # Process texts in parallel
            tasks = [self._get_single_embedding(text) for text in texts]
            embeddings = await asyncio.gather(*tasks)
            return embeddings
            
        except Exception as e:
            logger.error("Bedrock embeddings failed", error=str(e))
            raise
    
    async def get_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text"""
        return await self._get_single_embedding(text)
    
    async def _get_single_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text using Titan"""
        try:
            body = {
                "inputText": text
            }
            
            response = self.client.invoke_model(
                modelId=self.model,
                body=json.dumps(body),
                contentType="application/json"
            )
            
            result = json.loads(response['body'].read())
            return result['embedding']
            
        except ClientError as e:
            logger.error("Bedrock single embedding failed", error=str(e))
            raise
        except Exception as e:
            logger.error("Bedrock single embedding failed", error=str(e))
            raise


class EmbeddingService:
    """Service for managing embeddings with database storage"""
    
    def __init__(self, provider: EmbeddingProvider, db_session=None):
        self.provider = provider
        self.db_session = db_session
    
    async def get_or_create_embeddings(
        self,
        texts: List[str],
        content_type: str = "text",
        content_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get embeddings from cache or create new ones"""
        if not self.db_session:
            # No database, just create embeddings
            embeddings = await self.provider.get_embeddings(texts)
            return [
                {
                    "text": text,
                    "embedding": embedding,
                    "content_type": content_type,
                    "content_id": content_id
                }
                for text, embedding in zip(texts, embeddings)
            ]
        
        # TODO: Implement database caching with pgvector
        # For now, just create embeddings
        embeddings = await self.provider.get_embeddings(texts)
        return [
            {
                "text": text,
                "embedding": embedding,
                "content_type": content_type,
                "content_id": content_id
            }
            for text, embedding in zip(texts, embeddings)
        ]
    
    async def search_similar(
        self,
        query: str,
        content_type: Optional[str] = None,
        limit: int = 10,
        threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Search for similar content using vector similarity"""
        if not self.db_session:
            logger.warning("No database session for similarity search")
            return []
        
        # Get query embedding
        query_embedding = await self.provider.get_embedding(query)
        
        # TODO: Implement pgvector similarity search
        # For now, return empty results
        logger.info("Similarity search not implemented yet")
        return []
    
    async def store_embeddings(
        self,
        embeddings_data: List[Dict[str, Any]]
    ) -> List[str]:
        """Store embeddings in database"""
        if not self.db_session:
            logger.warning("No database session for storing embeddings")
            return []
        
        # TODO: Implement pgvector storage
        # For now, just return mock IDs
        return [f"embedding_{i}" for i in range(len(embeddings_data))]


def get_embedding_provider(settings) -> EmbeddingProvider:
    """Get the appropriate embedding provider based on settings"""
    if settings.embedding_provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key is required")
        return OpenAIEmbeddingProvider(
            api_key=settings.openai_api_key,
            model=settings.openai_embed_model,
            api_base=settings.openai_api_base
        )
    elif settings.embedding_provider == "bedrock":
        return BedrockEmbeddingProvider(
            region=settings.aws_region,
            model=settings.bedrock_model_embed,
            access_key=settings.aws_access_key_id,
            secret_key=settings.aws_secret_access_key,
            session_token=settings.aws_session_token
        )
    else:
        raise ValueError(f"Unsupported embedding provider: {settings.embedding_provider}")


def get_embedding_service(settings, db_session=None) -> EmbeddingService:
    """Get embedding service with appropriate provider"""
    provider = get_embedding_provider(settings)
    return EmbeddingService(provider, db_session)



