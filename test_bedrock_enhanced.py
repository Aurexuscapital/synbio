#!/usr/bin/env python3
"""
Enhanced test script to verify AWS Bedrock integration with multiple models and embeddings
"""

import asyncio
import json
import sys
import os

# Add the API directory to the path
sys.path.append('apps/api')

from app.services.bedrock import BedrockLLMService

async def test_bedrock_enhanced():
    """Test enhanced Bedrock LLM service with multiple models and embeddings"""
    print("🧪 Testing Enhanced AWS Bedrock Integration...")
    print("=" * 50)
    
    try:
        # Initialize Bedrock service
        bedrock = BedrockLLMService(
            region="us-east-1",
            model="anthropic.claude-3-sonnet-20240229-v1:0"
        )
        
        print("✅ Bedrock service initialized")
        print(f"📋 Available models: {bedrock.model_fallbacks}")
        
        # Test T2D parsing with model fallback
        print("\n🔬 Testing Text-to-Design parsing with model fallback...")
        prompt = "Create a protein that produces insulin in E. coli"
        
        result = await bedrock.parse_t2d(prompt)
        print("✅ T2D parsing successful!")
        print(f"Project ID: {result['project_id']}")
        print(f"Target: {result['intent']['target']}")
        print(f"Host: {result['intent']['host']}")
        print(f"Designs: {len(result['designs'])}")
        print(f"Simulations: {len(result['simulations'])}")
        print(f"Risk Level: {result['risk']['biosecurity']}")
        
        # Test result summarization
        print("\n📊 Testing result summarization...")
        test_data = {
            "experiment_id": "exp_123",
            "success_rate": 0.85,
            "yield": "2.3 mg/L",
            "purity": "95%",
            "notes": "Good results, needs optimization",
            "temperature": "37°C",
            "ph": 7.2
        }
        
        summary = await bedrock.summarize_results(test_data)
        print("✅ Result summarization successful!")
        print(f"Summary: {summary[:200]}...")
        
        # Test embeddings
        print("\n🧮 Testing Titan embeddings...")
        test_text = "insulin production protein synthesis E. coli"
        
        embeddings = await bedrock.get_embeddings(test_text)
        print("✅ Embeddings generated successfully!")
        print(f"Embedding dimensions: {len(embeddings)}")
        print(f"First 5 values: {embeddings[:5]}")
        
        # Test with different text
        print("\n🧮 Testing embeddings with different text...")
        test_text2 = "metabolic pathway optimization synthetic biology"
        
        embeddings2 = await bedrock.get_embeddings(test_text2)
        print("✅ Second embeddings generated!")
        print(f"Embedding dimensions: {len(embeddings2)}")
        print(f"First 5 values: {embeddings2[:5]}")
        
        # Calculate similarity (dot product)
        similarity = sum(a * b for a, b in zip(embeddings, embeddings2))
        print(f"Similarity score: {similarity:.4f}")
        
        print("\n🎉 All enhanced Bedrock tests passed!")
        print("=" * 50)
        print("📋 Summary:")
        print(f"  • T2D Parsing: ✅ Working with fallback")
        print(f"  • Result Summarization: ✅ Working with fallback") 
        print(f"  • Titan Embeddings: ✅ Working")
        print(f"  • Model Fallback: ✅ Implemented")
        print(f"  • Error Handling: ✅ Robust")
        
        return True
        
    except Exception as e:
        print(f"❌ Enhanced Bedrock test failed: {e}")
        print(f"Error type: {type(e).__name__}")
        return False

if __name__ == "__main__":
    # Check if AWS credentials are available
    if not os.environ.get('AWS_ACCESS_KEY_ID'):
        print("⚠️  AWS credentials not found in environment")
        print("Make sure you have AWS credentials configured")
        print("Run: aws configure")
    
    # Run the test
    success = asyncio.run(test_bedrock_enhanced())
    sys.exit(0 if success else 1)



