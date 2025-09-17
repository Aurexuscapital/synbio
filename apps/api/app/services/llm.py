"""
LLM service for text-to-design processing
"""

from app.core.config import settings
from app.schemas.t2d import T2DOutput
import structlog

logger = structlog.get_logger()


class LLMService:
    """Service for LLM operations"""
    
    def __init__(self):
        self.provider = self._get_provider()
    
    def _get_provider(self):
        """Get the configured LLM provider"""
        if settings.llm_provider == "openai":
            # TODO: Initialize OpenAI provider
            from packages.providers.src.adapters import OpenAILLMProvider
            return OpenAILLMProvider(settings.llm_api_key)
        elif settings.llm_provider == "anthropic":
            # TODO: Initialize Anthropic provider
            from packages.providers.src.adapters import AnthropicLLMProvider
            return AnthropicLLMProvider(settings.llm_api_key)
        elif settings.llm_provider == "bedrock":
            # Initialize Bedrock provider
            from app.services.bedrock import BedrockLLMService
            return BedrockLLMService(
                region=getattr(settings, 'bedrock_region', 'us-east-1'),
                model=getattr(settings, 'bedrock_model', 'anthropic.claude-3-sonnet-20240229-v1:0')
            )
        else:
            # Use mock provider for development
            from packages.providers.src.mocks import MockLLMProvider
            return MockLLMProvider()
    
    async def parse_t2d(self, prompt: str) -> T2DOutput:
        """Parse text to design using LLM"""
        logger.info("Parsing T2D with LLM", provider=settings.llm_provider)
        
        try:
            result = await self.provider.parseT2D(prompt)
            logger.info("T2D parsing completed", provider=settings.llm_provider)
            return result
        except Exception as e:
            logger.error("Error parsing T2D", error=str(e), provider=settings.llm_provider)
            raise
    
    async def summarize_results(self, data: dict) -> str:
        """Summarize results using LLM"""
        logger.info("Summarizing results with LLM", provider=settings.llm_provider)
        
        try:
            result = await self.provider.summarizeResults(data)
            logger.info("Results summarization completed", provider=settings.llm_provider)
            return result
        except Exception as e:
            logger.error("Error summarizing results", error=str(e), provider=settings.llm_provider)
            raise
