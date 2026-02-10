# Bedrock Data Automation Integration

This solution uses **Amazon Bedrock Data Automation** for intelligent document processing, which provides:

## Benefits of Bedrock Data Automation

### 1. **Purpose-Built for Document Processing**
- Optimized for extracting structured data from unstructured documents
- Handles various document formats (PDF, images, scanned documents)
- Built-in OCR and text extraction

### 2. **Schema-Based Extraction**
- Define extraction schema with field types and descriptions
- Automatic validation of extracted data
- Consistent output format across all documents

### 3. **Higher Accuracy**
- Specialized models trained on document understanding
- Better handling of tables, forms, and complex layouts
- Improved accuracy for financial data and dates

### 4. **Scalability**
- Asynchronous processing for large documents
- Batch processing capabilities
- Automatic retry and error handling

### 5. **Cost Efficiency**
- Pay only for documents processed
- No need for separate OCR or text extraction services
- Reduced token usage compared to general LLMs

## About Bedrock Data Automation

**What is it?**
Amazon Bedrock Data Automation (BDA) is a fully managed GenAI service that transforms unstructured multimodal content into structured insights.

**Underlying Technology:**
AWS does not publicly disclose the specific foundation models used by BDA. The service orchestrates multiple AI models behind a unified API, with AWS managing:
- Model selection and optimization
- Prompt engineering
- Multi-model orchestration
- Output validation and stitching

This managed approach allows AWS to continuously improve accuracy and performance without requiring changes to customer code.

**Key Capabilities:**

### 1. Create Data Automation Project
```python
project_arn = bedrock_data_automation.create_data_automation_project(
    projectName="insurance-claims-processor",
    projectDescription="Insurance claims document processing",
    projectStage="DEVELOPMENT"
)
```

### 2. Define Extraction Schema
```python
extraction_schema = {
    "claim_type": {
        "type": "string",
        "description": "Type of insurance claim",
        "enum": ["auto", "health", "property", "liability"]
    },
    "policy_number": {
        "type": "string",
        "description": "Insurance policy number"
    },
    "claimed_amount": {
        "type": "number",
        "description": "Amount being claimed in USD"
    },
    # ... more fields
}
```

### 3. Invoke Data Automation
```python
response = bedrock_data_automation.invoke_data_automation_async(
    dataAutomationProjectArn=project_arn,
    inputConfiguration={
        "s3Uri": f"s3://{bucket}/{key}"
    },
    outputConfiguration={
        "s3Uri": f"s3://{bucket}/output/"
    }
)
```

### 4. Get Results
The service automatically:
- Extracts text from document (including OCR if needed)
- Identifies and extracts fields based on schema
- Validates data types and formats
- Returns structured JSON output

## Architecture Comparison

### Before (Manual Bedrock Runtime)
```
Document → Extract Text → Prompt Engineering → LLM → Parse Response → Validate
```
- Multiple API calls
- Manual prompt engineering
- Inconsistent output format
- Higher token costs

### After (Bedrock Data Automation)
```
Document → Data Automation → Structured Output
```
- Single API call
- Schema-driven extraction
- Consistent JSON output
- Optimized for documents

## Extracted Data Structure

```json
{
  "claim_type": "auto",
  "policy_number": "AUTO-2024-789456",
  "claimant_name": "John Smith",
  "claimant_contact": {
    "email": "john.smith@email.com",
    "phone": "(555) 123-4567"
  },
  "incident_date": "2024-01-15",
  "incident_location": "Interstate 95, Exit 42, Miami, FL",
  "incident_description": "Collision with another vehicle...",
  "claimed_amount": 4500.00,
  "supporting_documents": [
    "Police Report #2024-001234",
    "Photos of vehicle damage",
    "Repair estimate"
  ],
  "risk_assessment": "low",
  "key_facts": [
    "Other driver admitted fault",
    "Police report filed",
    "No injuries reported"
  ]
}
```

## Use Cases

### Perfect For:
- ✅ Insurance claims forms
- ✅ Medical records
- ✅ Financial statements
- ✅ Legal documents
- ✅ Invoices and receipts
- ✅ Government forms

### Not Ideal For:
- ❌ Simple text analysis
- ❌ Conversational AI
- ❌ Creative content generation
- ❌ Code generation

## Configuration

### Environment Variables
```bash
AWS_REGION=us-east-1
INPUT_BUCKET_NAME=insurance-claims-input
OUTPUT_BUCKET_NAME=insurance-claims-processed

# Optional: For encryption
KMS_KEY_ID=your-kms-key-id

# Optional: For notifications
SNS_TOPIC_ARN=your-sns-topic-arn
```

### IAM Permissions Required
```json
{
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
```

## Processing Flow

```
┌─────────────────────────────────────────────────────────┐
│                  Document Upload                         │
│                  (S3 Input Bucket)                       │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Lambda Function Triggered                   │
│         (Creates Data Automation Project)                │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│         Bedrock Data Automation Processing               │
│                                                          │
│  1. OCR & Text Extraction                               │
│  2. Schema-Based Field Extraction                       │
│  3. Data Type Validation                                │
│  4. Confidence Scoring                                  │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│           Structured Data Output                         │
│         (JSON with extracted fields)                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│        Bedrock Runtime (Summary Generation)              │
│      (Uses extracted data to create summary)             │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Final Results Saved                         │
│            (S3 Output Bucket)                           │
└─────────────────────────────────────────────────────────┘
```

## Monitoring & Observability

### Check Processing Status
```python
response = bedrock_data_automation.get_data_automation_status(
    invocationArn=invocation_arn
)

print(f"Status: {response['status']}")
print(f"Progress: {response.get('progress', 0)}%")
```

### CloudWatch Metrics
- Document processing time
- Extraction accuracy
- Error rates
- Cost per document

## Best Practices

1. **Schema Design**
   - Be specific with field descriptions
   - Use enums for categorical data
   - Define proper data types

2. **Error Handling**
   - Implement retry logic
   - Handle partial extractions
   - Log failed documents

3. **Validation**
   - Verify extracted amounts
   - Check date formats
   - Validate required fields

4. **Cost Optimization**
   - Batch similar documents
   - Use appropriate project stages
   - Monitor usage patterns

## Next Steps

1. **Enhance Schema**: Add more fields specific to your claim types
2. **Add Validation**: Implement business rules validation
3. **Enable Notifications**: Set up SNS for processing alerts
4. **Add Analytics**: Track extraction accuracy and patterns
5. **Multi-Document**: Process supporting documents together
