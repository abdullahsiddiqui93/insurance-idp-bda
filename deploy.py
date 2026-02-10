#!/usr/bin/env python3
"""
Deploy the Insurance IDP solution to AWS
Creates S3 buckets and Lambda function with trigger
"""

import boto3
import json
import os
import zipfile
from dotenv import load_dotenv

load_dotenv()

def create_s3_buckets():
    """Create input and output S3 buckets"""
    s3_client = boto3.client('s3')
    region = os.getenv('AWS_REGION', 'us-east-1')
    
    input_bucket = os.getenv('INPUT_BUCKET_NAME')
    output_bucket = os.getenv('OUTPUT_BUCKET_NAME')
    
    for bucket_name in [input_bucket, output_bucket]:
        try:
            if region == 'us-east-1':
                s3_client.create_bucket(Bucket=bucket_name)
            else:
                s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': region}
                )
            print(f"✓ Created bucket: {bucket_name}")
        except s3_client.exceptions.BucketAlreadyOwnedByYou:
            print(f"✓ Bucket already exists: {bucket_name}")
        except Exception as e:
            print(f"✗ Error creating bucket {bucket_name}: {e}")

def create_lambda_package():
    """Create deployment package for Lambda"""
    print("\nCreating Lambda deployment package...")
    
    with zipfile.ZipFile('lambda_package.zip', 'w') as zipf:
        zipf.write('document_processor.py')
        zipf.write('lambda_handler.py')
    
    print("✓ Lambda package created: lambda_package.zip")

def deploy_lambda():
    """Deploy Lambda function"""
    lambda_client = boto3.client('lambda')
    iam_client = boto3.client('iam')
    
    function_name = 'insurance-claims-processor'
    role_name = 'insurance-claims-lambda-role'
    
    # Create IAM role
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "lambda.amazonaws.com"},
            "Action": "sts:AssumeRole"
        }]
    }
    
    try:
        role = iam_client.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy)
        )
        role_arn = role['Role']['Arn']
        print(f"✓ Created IAM role: {role_name}")
    except iam_client.exceptions.EntityAlreadyExistsException:
        role = iam_client.get_role(RoleName=role_name)
        role_arn = role['Role']['Arn']
        print(f"✓ Using existing IAM role: {role_name}")
    
    # Attach policies
    policies = [
        'arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole',
        'arn:aws:iam::aws:policy/AmazonS3FullAccess',
        'arn:aws:iam::aws:policy/AmazonBedrockFullAccess'
    ]
    
    # Add custom policy for Bedrock Data Automation
    custom_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": [
                    "bedrock:InvokeDataAutomation",
                    "bedrock:CreateDataAutomationProject",
                    "bedrock:GetDataAutomationProject",
                    "bedrock:ListDataAutomationProjects",
                    "bedrock:GetDataAutomationStatus"
                ],
                "Resource": "*"
            }
        ]
    }
    
    try:
        iam_client.put_role_policy(
            RoleName=role_name,
            PolicyName='BedrockDataAutomationPolicy',
            PolicyDocument=json.dumps(custom_policy)
        )
        print("✓ Added Bedrock Data Automation permissions")
    except Exception as e:
        print(f"Note: {e}")
    
    for policy_arn in policies:
        try:
            iam_client.attach_role_policy(RoleName=role_name, PolicyArn=policy_arn)
        except:
            pass
    
    # Create Lambda function
    with open('lambda_package.zip', 'rb') as f:
        zip_content = f.read()
    
    try:
        lambda_client.create_function(
            FunctionName=function_name,
            Runtime='python3.11',
            Role=role_arn,
            Handler='lambda_handler.lambda_handler',
            Code={'ZipFile': zip_content},
            Timeout=300,
            MemorySize=512,
            Environment={
                'Variables': {
                    'OUTPUT_BUCKET_NAME': os.getenv('OUTPUT_BUCKET_NAME'),
                    'AWS_REGION': os.getenv('AWS_REGION', 'us-east-1'),
                    'BEDROCK_MODEL_ID': os.getenv('BEDROCK_MODEL_ID')
                }
            }
        )
        print(f"✓ Created Lambda function: {function_name}")
    except lambda_client.exceptions.ResourceConflictException:
        lambda_client.update_function_code(
            FunctionName=function_name,
            ZipFile=zip_content
        )
        print(f"✓ Updated Lambda function: {function_name}")
    
    return function_name

def setup_s3_trigger(function_name: str):
    """Configure S3 to trigger Lambda on upload"""
    s3_client = boto3.client('s3')
    lambda_client = boto3.client('lambda')
    
    input_bucket = os.getenv('INPUT_BUCKET_NAME')
    account_id = os.getenv('AWS_ACCOUNT_ID')
    region = os.getenv('AWS_REGION', 'us-east-1')
    
    # Add Lambda permission for S3
    try:
        lambda_client.add_permission(
            FunctionName=function_name,
            StatementId='s3-trigger-permission',
            Action='lambda:InvokeFunction',
            Principal='s3.amazonaws.com',
            SourceArn=f'arn:aws:s3:::{input_bucket}'
        )
    except:
        pass
    
    # Configure S3 notification
    notification_config = {
        'LambdaFunctionConfigurations': [{
            'LambdaFunctionArn': f'arn:aws:lambda:{region}:{account_id}:function:{function_name}',
            'Events': ['s3:ObjectCreated:*'],
            'Filter': {
                'Key': {
                    'FilterRules': [
                        {'Name': 'prefix', 'Value': 'claims/'}
                    ]
                }
            }
        }]
    }
    
    s3_client.put_bucket_notification_configuration(
        Bucket=input_bucket,
        NotificationConfiguration=notification_config
    )
    
    print(f"✓ Configured S3 trigger on bucket: {input_bucket}")

def main():
    print("="*60)
    print("Deploying Insurance Claims IDP Solution")
    print("="*60)
    
    print("\n1. Creating S3 buckets...")
    create_s3_buckets()
    
    print("\n2. Creating Lambda package...")
    create_lambda_package()
    
    print("\n3. Deploying Lambda function...")
    function_name = deploy_lambda()
    
    print("\n4. Setting up S3 trigger...")
    setup_s3_trigger(function_name)
    
    print("\n" + "="*60)
    print("DEPLOYMENT COMPLETE!")
    print("="*60)
    print(f"\nUpload documents to: s3://{os.getenv('INPUT_BUCKET_NAME')}/claims/")
    print(f"Results will be saved to: s3://{os.getenv('OUTPUT_BUCKET_NAME')}/processed/")
    print("\nTest with: python process_claim.py --file sample_claim.txt")

if __name__ == '__main__':
    main()
