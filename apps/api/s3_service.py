"""
AWS S3 Service for SynBio Cloud
"""

import boto3
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
import structlog

logger = structlog.get_logger()

class S3Service:
    def __init__(self):
        self.bucket_name = os.getenv('S3_BUCKET', 'synbio-cloud-dev-d3jyyq7i')
        self.region = os.getenv('S3_REGION', 'us-east-1')
        
        try:
            self.s3_client = boto3.client('s3', region_name=self.region)
            logger.info(f"S3 service initialized with bucket: {self.bucket_name}")
        except Exception as e:
            logger.error(f"Failed to initialize S3 service: {e}")
            raise

    def store_design(self, design_id: str, design_data: Dict[str, Any]) -> str:
        """Store design data in S3"""
        try:
            key = f"designs/{design_id}/design.json"
            
            # Add metadata
            design_data['stored_at'] = datetime.utcnow().isoformat()
            design_data['s3_key'] = key
            
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=json.dumps(design_data, indent=2),
                ContentType='application/json',
                Metadata={
                    'design_id': design_id,
                    'type': 'design',
                    'service': 'synbio-cloud'
                }
            )
            
            logger.info(f"Design {design_id} stored in S3: s3://{self.bucket_name}/{key}")
            return f"s3://{self.bucket_name}/{key}"
            
        except Exception as e:
            logger.error(f"Failed to store design {design_id}: {e}")
            raise

    def store_simulation_result(self, simulation_id: str, result_data: Dict[str, Any]) -> str:
        """Store simulation results in S3"""
        try:
            key = f"simulations/{simulation_id}/results.json"
            
            result_data['stored_at'] = datetime.utcnow().isoformat()
            result_data['s3_key'] = key
            
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=json.dumps(result_data, indent=2),
                ContentType='application/json',
                Metadata={
                    'simulation_id': simulation_id,
                    'type': 'simulation_result',
                    'service': 'synbio-cloud'
                }
            )
            
            logger.info(f"Simulation {simulation_id} results stored in S3: s3://{self.bucket_name}/{key}")
            return f"s3://{self.bucket_name}/{key}"
            
        except Exception as e:
            logger.error(f"Failed to store simulation {simulation_id}: {e}")
            raise

    def store_experiment_result(self, experiment_id: str, result_data: Dict[str, Any]) -> str:
        """Store experiment results in S3"""
        try:
            key = f"experiments/{experiment_id}/results.json"
            
            result_data['stored_at'] = datetime.utcnow().isoformat()
            result_data['s3_key'] = key
            
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=json.dumps(result_data, indent=2),
                ContentType='application/json',
                Metadata={
                    'experiment_id': experiment_id,
                    'type': 'experiment_result',
                    'service': 'synbio-cloud'
                }
            )
            
            logger.info(f"Experiment {experiment_id} results stored in S3: s3://{self.bucket_name}/{key}")
            return f"s3://{self.bucket_name}/{key}"
            
        except Exception as e:
            logger.error(f"Failed to store experiment {experiment_id}: {e}")
            raise

    def get_design(self, design_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve design data from S3"""
        try:
            key = f"designs/{design_id}/design.json"
            
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=key
            )
            
            data = json.loads(response['Body'].read())
            logger.info(f"Design {design_id} retrieved from S3")
            return data
            
        except self.s3_client.exceptions.NoSuchKey:
            logger.warning(f"Design {design_id} not found in S3")
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve design {design_id}: {e}")
            return None

    def list_designs(self) -> list:
        """List all designs in S3"""
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix='designs/',
                Delimiter='/'
            )
            
            designs = []
            for obj in response.get('Contents', []):
                if obj['Key'].endswith('/design.json'):
                    design_id = obj['Key'].split('/')[1]
                    designs.append({
                        'design_id': design_id,
                        's3_key': obj['Key'],
                        'last_modified': obj['LastModified'].isoformat(),
                        'size': obj['Size']
                    })
            
            logger.info(f"Found {len(designs)} designs in S3")
            return designs
            
        except Exception as e:
            logger.error(f"Failed to list designs: {e}")
            return []

    def test_connection(self) -> bool:
        """Test S3 connection"""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            logger.info("S3 connection test successful")
            return True
        except Exception as e:
            logger.error(f"S3 connection test failed: {e}")
            return False

# Global instance
s3_service = S3Service()



