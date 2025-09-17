"""
LLM Provider implementations for OpenAI and AWS Bedrock
"""

import json
import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Union
import structlog
import httpx
import boto3
from botocore.exceptions import ClientError

from ..schemas.t2d import T2DOutput

logger = structlog.get_logger()


class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    async def parse_t2d(self, prompt: str) -> Dict[str, Any]:
        """Parse text-to-design prompt and return structured output"""
        pass
    
    @abstractmethod
    async def summarize_results(self, payload: Dict[str, Any]) -> str:
        """Summarize results in plain English"""
        pass


class OpenAILLMProvider(LLMProvider):
    """OpenAI LLM provider implementation"""
    
    def __init__(self, api_key: str, api_base: str = "https://api.openai.com/v1"):
        self.api_key = api_key
        self.api_base = api_base
        self.client = httpx.AsyncClient(
            base_url=api_base,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            timeout=30.0
        )
    
    async def parse_t2d(self, prompt: str) -> Dict[str, Any]:
        """Parse T2D prompt using GPT-4o-mini for JSON generation"""
        try:
            system_prompt = """You are a synthetic biology expert. Parse the user's biological goal and return a structured design specification.

Return ONLY valid JSON matching this exact schema:
{
  "goal": "string",
  "target_protein": "string",
  "host_organism": "string",
  "expression_system": "string",
  "purification_tags": ["string"],
  "safety_level": "BSL-1|BSL-2|BSL-3",
  "estimated_yield": "string",
  "complexity_score": 0.0-10.0,
  "design_notes": ["string"]
}

Be specific and realistic. Use standard biological terminology."""
            
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": "gpt-4o-mini",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 1000
                }
            )
            response.raise_for_status()
            
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            
            # Parse and validate JSON
            try:
                parsed = json.loads(content)
                # Validate against schema
                validated = T2DOutput(**parsed)
                return validated.dict()
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning("Invalid JSON from LLM, attempting repair", error=str(e))
                return await self._repair_json(content, prompt)
                
        except Exception as e:
            logger.error("OpenAI T2D parsing failed", error=str(e))
            raise
    
    async def summarize_results(self, payload: Dict[str, Any]) -> str:
        """Summarize results using GPT-4o for high-quality summaries"""
        try:
            system_prompt = """You are a synthetic biology expert. Summarize the experimental results in clear, plain English for scientists.

Focus on:
- Key findings and metrics
- Success/failure indicators
- Next steps and recommendations
- Any safety concerns

Keep it concise but comprehensive."""
            
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": "gpt-4o",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"Summarize these results: {json.dumps(payload, indent=2)}"}
                    ],
                    "temperature": 0.2,
                    "max_tokens": 500
                }
            )
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except Exception as e:
            logger.error("OpenAI summarization failed", error=str(e))
            raise
    
    async def _repair_json(self, content: str, original_prompt: str) -> Dict[str, Any]:
        """Attempt to repair malformed JSON using LLM"""
        try:
            repair_prompt = f"""The following JSON is malformed. Please fix it and return ONLY valid JSON:

{content}

Original prompt: {original_prompt}

Return ONLY the corrected JSON, no other text."""
            
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": "gpt-4o-mini",
                    "messages": [
                        {"role": "user", "content": repair_prompt}
                    ],
                    "temperature": 0.1,
                    "max_tokens": 1000
                }
            )
            response.raise_for_status()
            
            result = response.json()
            repaired_content = result["choices"][0]["message"]["content"]
            parsed = json.loads(repaired_content)
            validated = T2DOutput(**parsed)
            return validated.dict()
            
        except Exception as e:
            logger.error("JSON repair failed", error=str(e))
            raise ValueError("Unable to generate valid T2D output")
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


class BedrockLLMProvider(LLMProvider):
    """AWS Bedrock LLM provider implementation"""
    
    def __init__(
        self,
        region: str = "us-east-1",
        json_model: str = "anthropic.claude-3-haiku-20240307-v1:0",
        text_model: str = "anthropic.claude-3-sonnet-20240229-v1:0",
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        session_token: Optional[str] = None
    ):
        self.region = region
        self.json_model = json_model
        self.text_model = text_model
        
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
    
    async def parse_t2d(self, prompt: str) -> Dict[str, Any]:
        """Parse T2D prompt using Claude Haiku for JSON generation"""
        try:
            system_prompt = """You are a synthetic biology expert. Parse the user's biological goal and return a structured design specification.

Return ONLY valid JSON matching this exact schema:
{
  "goal": "string",
  "target_protein": "string",
  "host_organism": "string",
  "expression_system": "string",
  "purification_tags": ["string"],
  "safety_level": "BSL-1|BSL-2|BSL-3",
  "estimated_yield": "string",
  "complexity_score": 0.0-10.0,
  "design_notes": ["string"]
}

Be specific and realistic. Use standard biological terminology."""
            
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "temperature": 0.3,
                "system": system_prompt,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            response = self.client.invoke_model(
                modelId=self.json_model,
                body=json.dumps(body),
                contentType="application/json"
            )
            
            result = json.loads(response['body'].read())
            content = result['content'][0]['text']
            
            # Parse and validate JSON
            try:
                parsed = json.loads(content)
                validated = T2DOutput(**parsed)
                return validated.dict()
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning("Invalid JSON from Bedrock, attempting repair", error=str(e))
                return await self._repair_json(content, prompt)
                
        except ClientError as e:
            logger.error("Bedrock T2D parsing failed", error=str(e))
            raise
        except Exception as e:
            logger.error("Bedrock T2D parsing failed", error=str(e))
            raise
    
    async def summarize_results(self, payload: Dict[str, Any]) -> str:
        """Summarize results using Claude Sonnet for high-quality summaries"""
        try:
            system_prompt = """You are a synthetic biology expert. Summarize the experimental results in clear, plain English for scientists.

Focus on:
- Key findings and metrics
- Success/failure indicators
- Next steps and recommendations
- Any safety concerns

Keep it concise but comprehensive."""
            
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 500,
                "temperature": 0.2,
                "system": system_prompt,
                "messages": [
                    {
                        "role": "user",
                        "content": f"Summarize these results: {json.dumps(payload, indent=2)}"
                    }
                ]
            }
            
            response = self.client.invoke_model(
                modelId=self.text_model,
                body=json.dumps(body),
                contentType="application/json"
            )
            
            result = json.loads(response['body'].read())
            return result['content'][0]['text']
            
        except ClientError as e:
            logger.error("Bedrock summarization failed", error=str(e))
            raise
        except Exception as e:
            logger.error("Bedrock summarization failed", error=str(e))
            raise
    
    async def _repair_json(self, content: str, original_prompt: str) -> Dict[str, Any]:
        """Attempt to repair malformed JSON using Bedrock"""
        try:
            repair_prompt = f"""The following JSON is malformed. Please fix it and return ONLY valid JSON:

{content}

Original prompt: {original_prompt}

Return ONLY the corrected JSON, no other text."""
            
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "temperature": 0.1,
                "messages": [
                    {
                        "role": "user",
                        "content": repair_prompt
                    }
                ]
            }
            
            response = self.client.invoke_model(
                modelId=self.json_model,
                body=json.dumps(body),
                contentType="application/json"
            )
            
            result = json.loads(response['body'].read())
            repaired_content = result['content'][0]['text']
            parsed = json.loads(repaired_content)
            validated = T2DOutput(**parsed)
            return validated.dict()
            
        except Exception as e:
            logger.error("JSON repair failed", error=str(e))
            raise ValueError("Unable to generate valid T2D output")


def get_llm_provider(settings) -> LLMProvider:
    """Get the appropriate LLM provider based on settings"""
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key is required")
        return OpenAILLMProvider(
            api_key=settings.openai_api_key,
            api_base=settings.openai_api_base
        )
    elif settings.llm_provider == "bedrock":
        return BedrockLLMProvider(
            region=settings.aws_region,
            json_model=settings.bedrock_model_json,
            text_model=settings.bedrock_model_text,
            access_key=settings.aws_access_key_id,
            secret_key=settings.aws_secret_access_key,
            session_token=settings.aws_session_token
        )
    else:
        raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")



