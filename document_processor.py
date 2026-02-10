import boto3
import json
import os
from datetime import datetime
from typing import Dict, Any
import time

class InsuranceDocumentProcessor:
    """Process insurance claims documents using Amazon Bedrock Data Automation"""
    
    def __init__(self, region: str = None):
        self.region = region or os.getenv('AWS_REGION', 'us-east-1')
        
        self.s3_client = boto3.client('s3', region_name=self.region)
        self.bedrock_data_automation = boto3.client('bedrock-data-automation', region_name=self.region)
        self.bedrock_runtime = boto3.client('bedrock-runtime', region_name=self.region)
    
    def create_data_automation_project(self, project_name: str) -> str:
        """Create a Bedrock Data Automation project for insurance claims"""
        
        try:
            response = self.bedrock_data_automation.create_data_automation_project(
                projectName=project_name,
                projectDescription="Insurance claims document processing and analysis",
                projectStage="DEVELOPMENT"
            )
            project_arn = response['projectArn']
            print(f"Created Data Automation project: {project_arn}")
            return project_arn
        except self.bedrock_data_automation.exceptions.ConflictException:
            # Project already exists, list and return
            projects = self.bedrock_data_automation.list_data_automation_projects()
            for project in projects.get('projects', []):
                if project['projectName'] == project_name:
                    return project['projectArn']
            raise
    
    def invoke_data_automation(self, bucket: str, key: str, project_arn: str) -> Dict[str, Any]:
        """Process document using Bedrock Data Automation"""
        
        # Define the schema for extraction
        extraction_schema = {
            "claim_type": {
                "type": "string",
                "description": "Type of insurance claim (auto, health, property, liability)",
                "enum": ["auto", "health", "property", "liability", "other"]
            },
            "policy_number": {
                "type": "string",
                "description": "Insurance policy number"
            },
            "claimant_name": {
                "type": "string",
                "description": "Name of the person filing the claim"
            },
            "claimant_contact": {
                "type": "object",
                "properties": {
                    "email": {"type": "string"},
                    "phone": {"type": "string"}
                }
            },
            "incident_date": {
                "type": "string",
                "description": "Date when the incident occurred (ISO format)"
            },
            "incident_location": {
                "type": "string",
                "description": "Location where the incident occurred"
            },
            "incident_description": {
                "type": "string",
                "description": "Detailed description of the incident"
            },
            "claimed_amount": {
                "type": "number",
                "description": "Amount being claimed in USD"
            },
            "supporting_documents": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of supporting documents mentioned"
            },
            "risk_assessment": {
                "type": "string",
                "description": "Risk level assessment",
                "enum": ["low", "medium", "high"]
            },
            "key_facts": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Key facts extracted from the claim"
            }
        }
        
        # Invoke Data Automation
        response = self.bedrock_data_automation.invoke_data_automation_async(
            dataAutomationProjectArn=project_arn,
            inputConfiguration={
                "s3Uri": f"s3://{bucket}/{key}"
            },
            outputConfiguration={
                "s3Uri": f"s3://{bucket}/data-automation-output/"
            },
            dataAutomationConfiguration={
                "dataAutomationArn": project_arn,
                "stage": "DEVELOPMENT"
            },
            encryptionConfiguration={
                "kmsKeyId": os.getenv('KMS_KEY_ID', '')
            } if os.getenv('KMS_KEY_ID') else {},
            notificationConfiguration={} if not os.getenv('SNS_TOPIC_ARN') else {
                "eventBridgeConfiguration": {
                    "eventBridgeEnabled": True
                }
            }
        )
        
        invocation_arn = response['invocationArn']
        
        # Poll for completion
        return self._wait_for_completion(invocation_arn, extraction_schema)
    
    def _wait_for_completion(self, invocation_arn: str, schema: Dict) -> Dict[str, Any]:
        """Wait for Data Automation job to complete"""
        
        max_attempts = 60
        attempt = 0
        
        while attempt < max_attempts:
            try:
                response = self.bedrock_data_automation.get_data_automation_status(
                    invocationArn=invocation_arn
                )
                
                status = response['status']
                
                if status == 'Completed':
                    # Extract results from output S3 location
                    output_uri = response.get('outputConfiguration', {}).get('s3Uri', '')
                    return self._parse_output(output_uri, schema)
                elif status in ['Failed', 'Stopped']:
                    raise Exception(f"Data Automation job failed: {response.get('statusMessage', 'Unknown error')}")
                
                time.sleep(5)
                attempt += 1
                
            except Exception as e:
                print(f"Error checking status: {e}")
                time.sleep(5)
                attempt += 1
        
        raise TimeoutError("Data Automation job timed out")
    
    def _parse_output(self, output_uri: str, schema: Dict) -> Dict[str, Any]:
        """Parse the output from Data Automation"""
        
        # Extract bucket and key from S3 URI
        parts = output_uri.replace('s3://', '').split('/', 1)
        bucket = parts[0]
        key = parts[1] if len(parts) > 1 else ''
        
        try:
            response = self.s3_client.get_object(Bucket=bucket, Key=key)
            content = response['Body'].read().decode('utf-8')
            return json.loads(content)
        except Exception as e:
            print(f"Error parsing output: {e}")
            return {"error": str(e)}

    
    def generate_summary(self, extracted_data: Dict[str, Any]) -> str:
        """Generate executive summary using Bedrock Runtime"""
        
        model_id = os.getenv('BEDROCK_MODEL_ID', 'anthropic.claude-3-sonnet-20240229-v1:0')
        
        prompt = f"""Create a concise executive summary of this insurance claim. 
Include: claim type, key details, amount, and recommendation.
Keep it under 150 words.

Claim Data:
{json.dumps(extracted_data, indent=2)}"""

        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 500,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        response = self.bedrock_runtime.invoke_model(
            modelId=model_id,
            body=json.dumps(request_body)
        )
        
        response_body = json.loads(response['body'].read())
        return response_body['content'][0]['text']
    
    def process_claim(self, input_bucket: str, document_key: str, output_bucket: str) -> Dict[str, Any]:
        """Complete processing pipeline using Bedrock Data Automation"""
        
        print(f"Processing document with Bedrock Data Automation: {document_key}")
        
        # Create or get Data Automation project
        project_name = "insurance-claims-processor"
        project_arn = self.create_data_automation_project(project_name)
        
        # Process document with Data Automation
        extracted_data = self.invoke_data_automation(input_bucket, document_key, project_arn)
        
        # Generate summary using Bedrock Runtime
        summary = self.generate_summary(extracted_data)
        
        # Prepare results
        results = {
            "document_key": document_key,
            "processed_at": datetime.utcnow().isoformat(),
            "extraction_method": "bedrock_data_automation",
            "extracted_data": extracted_data,
            "summary": summary,
            "status": "completed"
        }
        
        # Save results to S3
        output_key = f"processed/{document_key.split('/')[-1]}.json"
        self.s3_client.put_object(
            Bucket=output_bucket,
            Key=output_key,
            Body=json.dumps(results, indent=2),
            ContentType='application/json'
        )
        
        print(f"Results saved to: s3://{output_bucket}/{output_key}")
        
        return results
