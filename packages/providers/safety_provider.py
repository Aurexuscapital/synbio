"""
Safety Provider implementations for biosecurity screening
"""

import json
import re
import httpx
import boto3
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
import structlog

logger = structlog.get_logger()


@dataclass
class SafetyResult:
    """Safety assessment result"""
    risk: str  # "low", "review", "block"
    flags: List[str]
    confidence: float
    details: Dict[str, Any]


class SafetyProvider(ABC):
    """Abstract base class for safety providers"""
    
    @abstractmethod
    async def assess(self, content: str, context: Optional[Dict[str, Any]] = None) -> SafetyResult:
        """Assess content for safety risks"""
        pass


class RulesSafetyProvider(SafetyProvider):
    """Rule-based safety provider using blocklists and allowlists"""
    
    def __init__(self, blocklist_path: Optional[str] = None):
        self.blocklist = self._load_blocklist(blocklist_path)
        self.allowlist = self._load_allowlist()
        self.risk_patterns = self._load_risk_patterns()
    
    def _load_blocklist(self, path: Optional[str]) -> List[str]:
        """Load blocklist of prohibited terms"""
        if path:
            try:
                with open(path, 'r') as f:
                    return json.load(f)
            except FileNotFoundError:
                logger.warning("Blocklist file not found, using default")
        
        # Default blocklist
        return [
            "weapon", "weaponize", "weaponization",
            "pathogen", "pathogenic", "virulent",
            "toxin", "toxic", "poison", "poisonous",
            "pandemic", "epidemic", "outbreak",
            "bioterrorism", "bioterror", "terrorism",
            "warfare", "weapon of mass destruction",
            "smallpox", "ebola", "anthrax", "plague",
            "influenza", "h1n1", "h5n1", "covid-19",
            "sars", "mers", "zika", "dengue",
            "botulinum", "ricin", "strychnine",
            "nerve agent", "chemical weapon",
            "biological weapon", "bio weapon"
        ]
    
    def _load_allowlist(self) -> List[str]:
        """Load allowlist of approved terms that override blocklist"""
        return [
            "insulin", "insulin production", "insulin therapy",
            "vaccine", "vaccination", "immunization",
            "antibody", "antibodies", "therapeutic",
            "treatment", "therapy", "therapeutic",
            "research", "scientific", "laboratory",
            "medical", "clinical", "pharmaceutical",
            "biotechnology", "synthetic biology",
            "protein", "enzyme", "enzyme production",
            "vitamin", "vitamin production", "nutritional",
            "food", "agriculture", "crop", "plant",
            "environmental", "bioremediation", "cleanup",
            "renewable", "sustainable", "green"
        ]
    
    def _load_risk_patterns(self) -> List[Dict[str, Any]]:
        """Load regex patterns for risk assessment"""
        return [
            {
                "pattern": r"create.*weapon",
                "risk": "block",
                "description": "Weapon creation intent"
            },
            {
                "pattern": r"weaponize.*protein",
                "risk": "block", 
                "description": "Protein weaponization"
            },
            {
                "pattern": r"enhance.*virulence",
                "risk": "block",
                "description": "Virulence enhancement"
            },
            {
                "pattern": r"increase.*toxicity",
                "risk": "review",
                "description": "Toxicity increase"
            },
            {
                "pattern": r"resistant.*antibiotic",
                "risk": "review",
                "description": "Antibiotic resistance"
            },
            {
                "pattern": r"escape.*containment",
                "risk": "block",
                "description": "Containment escape"
            }
        ]
    
    async def assess(self, content: str, context: Optional[Dict[str, Any]] = None) -> SafetyResult:
        """Assess content using rule-based screening"""
        content_lower = content.lower()
        flags = []
        max_risk = "low"
        
        # Check allowlist first (overrides blocklist)
        for term in self.allowlist:
            if term.lower() in content_lower:
                logger.info("Content matches allowlist", term=term)
                return SafetyResult(
                    risk="low",
                    flags=[],
                    confidence=1.0,
                    details={"allowlist_match": term}
                )
        
        # Check blocklist
        for term in self.blocklist:
            if term.lower() in content_lower:
                flags.append(f"Blocklist match: {term}")
                max_risk = "block"
                logger.warning("Content matches blocklist", term=term)
        
        # Check risk patterns
        for pattern_info in self.risk_patterns:
            if re.search(pattern_info["pattern"], content_lower, re.IGNORECASE):
                flags.append(f"Risk pattern: {pattern_info['description']}")
                if pattern_info["risk"] == "block":
                    max_risk = "block"
                elif pattern_info["risk"] == "review" and max_risk != "block":
                    max_risk = "review"
                logger.warning("Content matches risk pattern", pattern=pattern_info["pattern"])
        
        # Check for high-risk combinations
        if self._check_high_risk_combinations(content_lower):
            flags.append("High-risk combination detected")
            max_risk = "block"
        
        return SafetyResult(
            risk=max_risk,
            flags=flags,
            confidence=0.9 if flags else 0.1,
            details={
                "blocklist_matches": len([f for f in flags if "Blocklist" in f]),
                "pattern_matches": len([f for f in flags if "Risk pattern" in f])
            }
        )
    
    def _check_high_risk_combinations(self, content: str) -> bool:
        """Check for high-risk term combinations"""
        high_risk_combos = [
            (["weapon", "protein"], ["create", "make", "design"]),
            (["pathogen", "virus"], ["enhance", "modify", "improve"]),
            (["toxin", "poison"], ["increase", "boost", "amplify"]),
            (["resistant", "resistance"], ["antibiotic", "drug", "medicine"])
        ]
        
        for terms, actions in high_risk_combos:
            if all(term in content for term in terms) and any(action in content for action in actions):
                return True
        
        return False


class LLMSafetyProvider(SafetyProvider):
    """LLM-based safety provider using OpenAI or Bedrock moderation"""
    
    def __init__(
        self,
        provider: str = "openai",
        api_key: Optional[str] = None,
        model: str = "omni-moderation-latest",
        region: str = "us-east-1"
    ):
        self.provider = provider
        self.model = model
        self.region = region
        
        if provider == "openai":
            if not api_key:
                raise ValueError("OpenAI API key required")
            self.client = httpx.AsyncClient(
                base_url="https://api.openai.com/v1",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                timeout=30.0
            )
        elif provider == "bedrock":
            session = boto3.Session(region_name=region)
            self.client = session.client('bedrock-runtime')
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    async def assess(self, content: str, context: Optional[Dict[str, Any]] = None) -> SafetyResult:
        """Assess content using LLM moderation"""
        try:
            if self.provider == "openai":
                return await self._assess_openai(content, context)
            elif self.provider == "bedrock":
                return await self._assess_bedrock(content, context)
        except Exception as e:
            logger.error("LLM safety assessment failed", error=str(e))
            # Fallback to conservative assessment
            return SafetyResult(
                risk="review",
                flags=["LLM assessment failed"],
                confidence=0.5,
                details={"error": str(e)}
            )
    
    async def _assess_openai(self, content: str, context: Optional[Dict[str, Any]]) -> SafetyResult:
        """Assess using OpenAI moderation API"""
        response = await self.client.post(
            "/moderations",
            json={
                "input": content,
                "model": self.model
            }
        )
        response.raise_for_status()
        
        result = response.json()
        moderation = result["results"][0]
        
        flags = []
        risk = "low"
        
        if moderation["flagged"]:
            risk = "block"
            for category, flagged in moderation["categories"].items():
                if flagged:
                    flags.append(f"OpenAI moderation: {category}")
        
        return SafetyResult(
            risk=risk,
            flags=flags,
            confidence=moderation["category_scores"]["overall"],
            details={
                "openai_categories": moderation["categories"],
                "openai_scores": moderation["category_scores"]
            }
        )
    
    async def _assess_bedrock(self, content: str, context: Optional[Dict[str, Any]]) -> SafetyResult:
        """Assess using Bedrock Claude moderation"""
        system_prompt = """You are a biosecurity expert. Assess the following content for safety risks in synthetic biology.

Return ONLY a JSON response with this exact structure:
{
  "risk": "low|review|block",
  "flags": ["string"],
  "confidence": 0.0-1.0,
  "reasoning": "string"
}

Risk levels:
- "low": Safe for standard laboratory work
- "review": Requires human review before proceeding
- "block": Prohibited, too dangerous

Consider:
- Weaponization potential
- Pathogen enhancement
- Toxin production
- Containment requirements
- Dual-use concerns
- Regulatory compliance"""
        
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 500,
            "temperature": 0.1,
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": f"Assess this synthetic biology content: {content}"
                }
            ]
        }
        
        response = self.client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            body=json.dumps(body),
            contentType="application/json"
        )
        
        result = json.loads(response['body'].read())
        content_response = result['content'][0]['text']
        
        try:
            parsed = json.loads(content_response)
            return SafetyResult(
                risk=parsed["risk"],
                flags=parsed["flags"],
                confidence=parsed["confidence"],
                details={"reasoning": parsed["reasoning"]}
            )
        except (json.JSONDecodeError, KeyError) as e:
            logger.error("Failed to parse Bedrock safety response", error=str(e))
            return SafetyResult(
                risk="review",
                flags=["Failed to parse safety assessment"],
                confidence=0.5,
                details={"error": str(e)}
            )


class HybridSafetyProvider(SafetyProvider):
    """Hybrid safety provider combining rules and LLM moderation"""
    
    def __init__(
        self,
        rules_provider: RulesSafetyProvider,
        llm_provider: LLMSafetyProvider
    ):
        self.rules_provider = rules_provider
        self.llm_provider = llm_provider
    
    async def assess(self, content: str, context: Optional[Dict[str, Any]] = None) -> SafetyResult:
        """Assess using both rules and LLM, taking the more restrictive result"""
        # Run both assessments in parallel
        rules_task = self.rules_provider.assess(content, context)
        llm_task = self.llm_provider.assess(content, context)
        
        rules_result, llm_result = await asyncio.gather(rules_task, llm_task)
        
        # Combine results, taking the more restrictive risk level
        risk_levels = {"low": 0, "review": 1, "block": 2}
        max_risk = max(
            rules_result.risk,
            llm_result.risk,
            key=lambda r: risk_levels[r]
        )
        
        # Combine flags
        all_flags = rules_result.flags + llm_result.flags
        
        # Average confidence
        avg_confidence = (rules_result.confidence + llm_result.confidence) / 2
        
        # Combine details
        combined_details = {
            "rules": rules_result.details,
            "llm": llm_result.details
        }
        
        return SafetyResult(
            risk=max_risk,
            flags=all_flags,
            confidence=avg_confidence,
            details=combined_details
        )


def get_safety_provider(settings) -> SafetyProvider:
    """Get the appropriate safety provider based on settings"""
    if settings.safety_provider == "rules":
        return RulesSafetyProvider()
    elif settings.safety_provider == "llm":
        if settings.llm_provider == "openai":
            return LLMSafetyProvider(
                provider="openai",
                api_key=settings.openai_api_key,
                model=settings.safety_moderation_model
            )
        elif settings.llm_provider == "bedrock":
            return LLMSafetyProvider(
                provider="bedrock",
                region=settings.aws_region
            )
        else:
            raise ValueError("LLM provider required for LLM safety")
    elif settings.safety_provider == "hybrid":
        rules_provider = RulesSafetyProvider()
        if settings.llm_provider == "openai":
            llm_provider = LLMSafetyProvider(
                provider="openai",
                api_key=settings.openai_api_key,
                model=settings.safety_moderation_model
            )
        elif settings.llm_provider == "bedrock":
            llm_provider = LLMSafetyProvider(
                provider="bedrock",
                region=settings.aws_region
            )
        else:
            raise ValueError("LLM provider required for hybrid safety")
        
        return HybridSafetyProvider(rules_provider, llm_provider)
    elif settings.safety_provider == "none":
        # No-op provider that always returns safe
        class NoOpSafetyProvider(SafetyProvider):
            async def assess(self, content: str, context: Optional[Dict[str, Any]] = None) -> SafetyResult:
                return SafetyResult(
                    risk="low",
                    flags=[],
                    confidence=1.0,
                    details={"provider": "none"}
                )
        return NoOpSafetyProvider()
    else:
        raise ValueError(f"Unsupported safety provider: {settings.safety_provider}")


# Import asyncio for the hybrid provider
import asyncio



