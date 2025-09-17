#!/usr/bin/env python3
"""
Test script to verify AWS Bedrock integration
"""

import asyncio
import json
import sys
import os

# Add the API directory to the path
sys.path.append('apps/api')

from app.services.bedrock import BedrockLLMService

async def test_bedrock():
    """Test Bedrock LLM service"""
    print("🧪 Testing AWS Bedrock Integration...")
    
    try:
        # Initialize Bedrock service
        bedrock = BedrockLLMService(
            region="us-east-1",
            model="anthropic.claude-3-sonnet-20240229-v1:0"
        )
        
        print("✅ Bedrock service initialized")
        
        # Test T2D parsing
        print("\n🔬 Testing Text-to-Design parsing...")
        prompt = "Create a protein that produces insulin"
        
        result = await bedrock.parse_t2d(prompt)
        print("✅ T2D parsing successful!")
        print(f"Project ID: {result['project_id']}")
        print(f"Target: {result['intent']['target']}")
        print(f"Host: {result['intent']['host']}")
        print(f"Designs: {len(result['designs'])}")
        print(f"Simulations: {len(result['simulations'])}")
        
        # Test result summarization
        print("\n📊 Testing result summarization...")
        test_data = {
            "experiment_id": "exp_123",
            "success_rate": 0.85,
            "yield": "2.3 mg/L",
            "purity": "95%",
            "notes": "Good results, needs optimization"
        }
        
        summary = await bedrock.summarize_results(test_data)
        print("✅ Result summarization successful!")
        print(f"Summary: {summary[:200]}...")
        
        print("\n🎉 All Bedrock tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Bedrock test failed: {e}")
        print(f"Error type: {type(e).__name__}")
        return False

if __name__ == "__main__":
    # Check if AWS credentials are available
    if not os.environ.get('AWS_ACCESS_KEY_ID'):
        print("⚠️  AWS credentials not found in environment")
        print("Make sure you have AWS credentials configured")
        print("Run: aws configure")
    
    # Run the test
    success = asyncio.run(test_bedrock())
    sys.exit(0 if success else 1)
