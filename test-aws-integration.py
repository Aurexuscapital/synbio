#!/usr/bin/env python3
"""
Test AWS integration for SynBio Cloud
"""

import boto3
import json
import os
from botocore.exceptions import ClientError

def test_s3_integration():
    """Test S3 bucket access"""
    print("🪣 Testing S3 Integration...")
    
    try:
        s3 = boto3.client('s3', region_name='us-east-1')
        bucket_name = 'synbio-cloud-dev-d3jyyq7i'
        
        # Test bucket access
        response = s3.head_bucket(Bucket=bucket_name)
        print(f"✅ S3 bucket '{bucket_name}' is accessible")
        
        # Upload a test file
        test_data = {
            "test": "SynBio Cloud AWS Integration",
            "timestamp": "2025-09-17T15:00:00Z",
            "service": "s3-test"
        }
        
        s3.put_object(
            Bucket=bucket_name,
            Key='test/synbio-cloud-integration.json',
            Body=json.dumps(test_data, indent=2),
            ContentType='application/json'
        )
        print(f"✅ Test file uploaded to s3://{bucket_name}/test/synbio-cloud-integration.json")
        
        # List objects
        response = s3.list_objects_v2(Bucket=bucket_name, Prefix='test/')
        print(f"✅ Found {response.get('KeyCount', 0)} objects in test/ prefix")
        
        return True
        
    except ClientError as e:
        print(f"❌ S3 Error: {e}")
        return False
    except Exception as e:
        print(f"❌ S3 Error: {e}")
        return False

def test_bedrock_integration():
    """Test Bedrock integration"""
    print("\n🧠 Testing Bedrock Integration...")
    
    try:
        bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        
        # Test with Claude 3 Haiku
        model_id = 'anthropic.claude-3-haiku-20240307-v1:0'
        
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 100,
            "messages": [
                {
                    "role": "user",
                    "content": "Hello! This is a test of SynBio Cloud AWS integration. Please respond with a short confirmation."
                }
            ]
        }
        
        response = bedrock.invoke_model(
            modelId=model_id,
            body=json.dumps(body),
            contentType="application/json",
            accept="application/json"
        )
        
        response_body = json.loads(response['body'].read())
        content = response_body['content'][0]['text']
        
        print(f"✅ Bedrock Claude response: {content[:100]}...")
        return True
        
    except ClientError as e:
        print(f"❌ Bedrock Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Bedrock Error: {e}")
        return False

def test_rds_integration():
    """Test RDS connection"""
    print("\n🗄️ Testing RDS Integration...")
    
    try:
        import psycopg2
        
        # RDS connection details
        host = 'synbio-cloud-dev-db.c2xsus2osc4g.us-east-1.rds.amazonaws.com'
        port = 5432
        database = 'synbio'
        user = 'synbio'
        password = 'password'
        
        # Test connection
        conn = psycopg2.connect(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password,
            connect_timeout=10
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT 1 as test")
        result = cursor.fetchone()
        
        if result[0] == 1:
            print("✅ RDS connection successful")
            cursor.close()
            conn.close()
            return True
        else:
            print("❌ RDS connection test failed")
            return False
            
    except Exception as e:
        print(f"❌ RDS Error: {e}")
        return False

def main():
    """Run all AWS integration tests"""
    print("🚀 SynBio Cloud AWS Integration Test")
    print("=" * 50)
    
    # Test S3
    s3_success = test_s3_integration()
    
    # Test Bedrock
    bedrock_success = test_bedrock_integration()
    
    # Test RDS
    rds_success = test_rds_integration()
    
    # Summary
    print("\n📊 Integration Summary:")
    print(f"  S3 (Object Storage): {'✅ Working' if s3_success else '❌ Failed'}")
    print(f"  Bedrock (AI/LLM): {'✅ Working' if bedrock_success else '❌ Failed'}")
    print(f"  RDS (Database): {'✅ Working' if rds_success else '❌ Failed'}")
    
    if s3_success and bedrock_success:
        print("\n🎉 Core AWS services are working! You can now use:")
        print("  - S3 for storing experiment results and artifacts")
        print("  - Bedrock for AI-powered biological design generation")
        print("  - RDS for persistent data storage (when connection is fixed)")
    else:
        print("\n⚠️  Some AWS services need configuration. Check the errors above.")

if __name__ == "__main__":
    main()



