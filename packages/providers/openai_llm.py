import json
import logging
from typing import Dict, Any
import openai

logger = logging.getLogger(__name__)

class OpenAILLMProvider:
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)

    def parse_t2d(self, prompt: str) -> Dict[str, Any]:
        """Parse text-to-design using OpenAI GPT"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert synthetic biologist that converts natural language biological goals into structured JSON format.

IMPORTANT BIOLOGICAL RULES:
- Glycoproteins (like EPO, antibodies, hormones) require mammalian cells (CHO, HEK293) for proper glycosylation
- Simple proteins without post-translational modifications can use E. coli
- Membrane proteins often need mammalian or yeast systems
- Enzymes can often use E. coli or yeast
- Consider the protein's biological function when choosing expression system

Convert the following biological goal into JSON with this structure:
{
    "design_id": "design_123",
    "goal": "original goal text",
    "target_protein": "protein name",
    "host_organism": "CHO cells" or "E. coli" or "S. cerevisiae" based on protein type,
    "expression_system": "CMV promoter" for mammalian, "T7 promoter" for E. coli, "GAL1 promoter" for yeast,
    "purification_tags": ["His6", "GST"],
    "safety_level": "BSL-1" or "BSL-2" based on toxicity,
    "estimated_yield": "20-50 mg/L" for mammalian, "50-100 mg/L" for E. coli, "10-30 mg/L" for yeast,
    "complexity_score": 7.2,
    "design_notes": ["note1", "note2"]
}

Return only valid JSON, no other text."""
                    },
                    {
                        "role": "user",
                        "content": f"Biological goal: {prompt}"
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            content = response.choices[0].message.content.strip()
            # Remove any markdown formatting
            if content.startswith("```json"):
                content = content[7:]
            if content.endswith("```"):
                content = content[:-3]
            
            data = json.loads(content)
            return data
            
        except Exception as e:
            logger.error(f"Error in OpenAI T2D parsing: {e}")
            raise

    def summarize_results(self, payload: Dict[str, Any]) -> str:
        """Summarize results using OpenAI GPT"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "Summarize the following biological experiment results into concise, plain-English. Focus on key findings and implications."
                    },
                    {
                        "role": "user",
                        "content": json.dumps(payload, indent=2)
                    }
                ],
                temperature=0.5,
                max_tokens=500
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error in OpenAI summarization: {e}")
            raise
