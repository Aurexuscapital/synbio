import json
import logging
from typing import Dict, Any, Optional
import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)

class BedrockLLMProvider:
    def __init__(self, region_name: str = "us-east-1"):
        self.client = boto3.client('bedrock-runtime', region_name=region_name)
        self.model_fallbacks = [
            "anthropic.claude-3-5-sonnet-20241022-v2:0",
            "anthropic.claude-3-sonnet-20240229-v1:0",
            "anthropic.claude-3-haiku-20240307-v1:0",
            "anthropic.claude-3-5-haiku-20241022-v1:0"
        ]

    def _call_bedrock(self, model_id: str, body: Dict[str, Any]) -> str:
        for model_to_try in [model_id] + self.model_fallbacks:
            try:
                logger.info(f"Attempting Bedrock invoke with model: {model_to_try}")
                response = self.client.invoke_model(
                    modelId=model_to_try,
                    body=json.dumps(body),
                    contentType="application/json",
                    accept="application/json"
                )
                response_body = json.loads(response['body'].read())
                if "claude" in model_to_try:
                    return response_body['content'][0]['text']
                return json.dumps(response_body)
            except ClientError as e:
                logger.warning(f"Bedrock model {model_to_try} failed: {e}. Trying next fallback.")
            except Exception as e:
                logger.warning(f"Error with Bedrock model {model_to_try}: {e}. Trying next fallback.")
        raise ValueError("All Bedrock models failed to respond.")

    def parse_t2d(self, prompt: str) -> Dict[str, Any]:
        """Parse text-to-design using Bedrock Claude"""
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4000,
            "messages": [
                {
                    "role": "user", 
                    "content": f"""You are an AI assistant that converts natural language biological goals into structured JSON format.

Convert the following biological goal into JSON with this structure:
{{
    "design_id": "design_123",
    "goal": "original goal text",
    "target_protein": "protein name",
    "host_organism": "E. coli",
    "expression_system": "T7 promoter system",
    "purification_tags": ["His6", "GST"],
    "safety_level": "BSL-1",
    "estimated_yield": "50-100 mg/L",
    "complexity_score": 7.2,
    "design_notes": ["note1", "note2"]
}}

Biological goal: {prompt}"""
                }
            ]
        }
        
        try:
            json_str = self._call_bedrock(self.model_fallbacks[0], body)
            data = json.loads(json_str)
            return data
        except Exception as e:
            logger.error(f"Error in Bedrock T2D parsing: {e}")
            # Return a more intelligent fallback based on the prompt
            return self._generate_fallback_design(prompt)
    
    def _generate_fallback_design(self, prompt: str) -> Dict[str, Any]:
        """Generate a fallback design based on prompt analysis"""
        prompt_lower = prompt.lower()
        
        # Analyze prompt for protein type and choose appropriate expression system
        if "epo" in prompt_lower or "erythropoietin" in prompt_lower or "glycoprotein" in prompt_lower:
            target_protein = "Erythropoietin"
            host_organism = "CHO cells"
            expression_system = "CMV promoter"
            estimated_yield = "20-50 mg/L"
            complexity_score = 9.0
            design_notes = [
                "Requires mammalian cells for proper glycosylation",
                "CHO cells provide post-translational modifications",
                "Consider protein folding and stability"
            ]
        elif "antibody" in prompt_lower or "immunoglobulin" in prompt_lower or "hormone" in prompt_lower:
            target_protein = "Antibody/Hormone"
            host_organism = "CHO cells"
            expression_system = "CMV promoter"
            estimated_yield = "20-50 mg/L"
            complexity_score = 9.2
            design_notes = [
                "Mammalian expression required for glycosylation",
                "Consider heavy/light chain assembly for antibodies",
                "Optimize for proper folding and activity"
            ]
        elif "dna" in prompt_lower or "gene" in prompt_lower or "transcription" in prompt_lower:
            target_protein = "DNA-binding protein"
            host_organism = "E. coli"
            expression_system = "T7 promoter"
            estimated_yield = "50-100 mg/L"
            complexity_score = 8.5
            design_notes = [
                "E. coli suitable for non-glycosylated proteins",
                "Consider solubility and folding",
                "May need refolding optimization"
            ]
        elif "enzyme" in prompt_lower or "catalytic" in prompt_lower:
            target_protein = "Enzymatic protein"
            host_organism = "E. coli"
            expression_system = "T7 promoter"
            estimated_yield = "50-100 mg/L"
            complexity_score = 7.8
            design_notes = [
                "E. coli suitable for most enzymes",
                "Consider cofactor requirements",
                "Optimize for activity and stability"
            ]
        elif "membrane" in prompt_lower or "receptor" in prompt_lower:
            target_protein = "Membrane protein"
            host_organism = "S. cerevisiae"
            expression_system = "GAL1 promoter"
            estimated_yield = "10-30 mg/L"
            complexity_score = 8.8
            design_notes = [
                "Yeast system for membrane protein expression",
                "Consider membrane insertion and folding",
                "May need detergent solubilization"
            ]
        else:
            target_protein = "Custom protein"
            host_organism = "E. coli"
            expression_system = "T7 promoter"
            estimated_yield = "50-100 mg/L"
            complexity_score = 7.0
            design_notes = [
                f"AI-generated design for: {prompt}",
                "E. coli expression system",
                "Consider protein requirements"
            ]
        
        # Analyze for safety level
        if "toxin" in prompt_lower or "pathogen" in prompt_lower or "virus" in prompt_lower:
            safety_level = "BSL-2"
        else:
            safety_level = "BSL-1"
        
        return {
            "design_id": "design_fallback",
            "goal": prompt,
            "target_protein": target_protein,
            "host_organism": host_organism,
            "expression_system": expression_system,
            "purification_tags": ["His6", "GST"],
            "safety_level": safety_level,
            "estimated_yield": estimated_yield,
            "complexity_score": complexity_score,
            "design_notes": design_notes
        }

    def summarize_results(self, payload: Dict[str, Any]) -> str:
        """Summarize results using Bedrock Claude"""
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 2000,
            "messages": [
                {
                    "role": "user", 
                    "content": f"Summarize the following biological experiment results into concise, plain-English:\n{json.dumps(payload, indent=2)}"
                }
            ]
        }
        return self._call_bedrock(self.model_fallbacks[0], body)
