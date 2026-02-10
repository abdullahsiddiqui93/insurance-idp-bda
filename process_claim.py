#!/usr/bin/env python3
"""
Standalone script to process insurance claims documents
Usage: python process_claim.py --file path/to/document.pdf
"""

import argparse
import os
from dotenv import load_dotenv
from document_processor import InsuranceDocumentProcessor
import boto3

load_dotenv()

def upload_and_process(file_path: str):
    """Upload document to S3 and process it"""
    
    input_bucket = os.getenv('INPUT_BUCKET_NAME')
    output_bucket = os.getenv('OUTPUT_BUCKET_NAME')
    
    if not input_bucket or not output_bucket:
        raise ValueError("Please set INPUT_BUCKET_NAME and OUTPUT_BUCKET_NAME in .env")
    
    # Upload to S3
    s3_client = boto3.client('s3')
    file_name = os.path.basename(file_path)
    key = f"claims/{file_name}"
    
    print(f"Uploading {file_path} to s3://{input_bucket}/{key}")
    s3_client.upload_file(file_path, input_bucket, key)
    
    # Process document
    processor = InsuranceDocumentProcessor()
    results = processor.process_claim(input_bucket, key, output_bucket)
    
    print("\n" + "="*60)
    print("PROCESSING COMPLETE")
    print("="*60)
    print(f"\nSummary:\n{results['summary']}")
    print(f"\nFull analysis saved to: s3://{output_bucket}/processed/{file_name}.json")
    
    return results

def main():
    parser = argparse.ArgumentParser(description='Process insurance claim documents')
    parser.add_argument('--file', required=True, help='Path to claim document')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.file):
        print(f"Error: File not found: {args.file}")
        return
    
    upload_and_process(args.file)

if __name__ == '__main__':
    main()
