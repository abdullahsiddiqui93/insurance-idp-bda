import json
import os
from document_processor import InsuranceDocumentProcessor

def lambda_handler(event, context):
    """
    Lambda function triggered by S3 upload
    Processes insurance claim documents automatically
    """
    
    processor = InsuranceDocumentProcessor()
    
    output_bucket = os.environ['OUTPUT_BUCKET_NAME']
    
    try:
        # Get S3 event details
        for record in event['Records']:
            bucket = record['s3']['bucket']['name']
            key = record['s3']['object']['key']
            
            # Skip if already processed
            if key.startswith('processed/'):
                continue
            
            # Process the document
            results = processor.process_claim(bucket, key, output_bucket)
            
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'message': 'Document processed successfully',
                    'document': key,
                    'results': results
                })
            }
    
    except Exception as e:
        print(f"Error processing document: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'Error processing document',
                'error': str(e)
            })
        }
