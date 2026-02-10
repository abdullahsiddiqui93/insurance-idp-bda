# Insurance Claims IDP Workflow

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Insurance Claims IDP                      │
└─────────────────────────────────────────────────────────────┘

1. DOCUMENT UPLOAD
   ┌──────────────┐
   │ Claims Agent │ ──► Upload document (PDF/TXT)
   └──────────────┘
          │
          ▼
   ┌──────────────────────────────┐
   │ S3 Input Bucket              │
   │ insurance-claims-input       │
   │   └── claims/                │
   └──────────────────────────────┘
          │
          │ (S3 Event Trigger)
          ▼

2. AUTOMATIC PROCESSING
   ┌──────────────────────────────┐
   │ Lambda Function              │
   │ insurance-claims-processor   │
   │                              │
   │ • Extract text               │
   │ • Validate format            │
   └──────────────────────────────┘
          │
          ▼

3. AI ANALYSIS
   ┌──────────────────────────────┐
   │ Bedrock Data Automation      │
   │                              │
   │ • OCR (if needed)            │
   │ • Schema-based extraction    │
   │ • Field identification       │
   │ • Data validation            │
   │ • Confidence scoring         │
   └──────────────────────────────┘
          │
          ▼
   ┌──────────────────────────────┐
   │ Bedrock Runtime              │
   │ (Claude 3 Sonnet)            │
   │                              │
   │ • Generate summary           │
   │ • Add recommendations        │
   └──────────────────────────────┘
          │
          ▼

4. RESULTS STORAGE
   ┌──────────────────────────────┐
   │ S3 Output Bucket             │
   │ insurance-claims-processed   │
   │   └── processed/             │
   │       └── claim.json         │
   └──────────────────────────────┘
          │
          ▼

5. REVIEW & ACTION
   ┌──────────────────────────────┐
   │ Claims Adjuster Dashboard    │
   │                              │
   │ • View summary               │
   │ • Review extracted data      │
   │ • Approve/Reject claim       │
   └──────────────────────────────┘
```

## Processing Steps

### Step 1: Document Upload
- Claims agent uploads document to S3 input bucket
- Supported formats: PDF, TXT, DOCX
- Documents stored in `claims/` prefix

### Step 2: Automatic Trigger
- S3 event triggers Lambda function
- Lambda receives document metadata
- Processing begins immediately

### Step 3: Data Automation Processing
- Lambda creates/uses Data Automation project
- Document sent to Bedrock Data Automation with extraction schema
- Service performs OCR if document is scanned/image
- Extracts structured data based on schema
- Returns validated JSON output

### Step 4: Bedrock Data Automation
Lambda invokes Data Automation with schema to extract:
- **Claim Type**: Auto, Health, Property, Liability
- **Claimant Info**: Name, policy number, contact
- **Incident Details**: Date, location, description
- **Financial**: Claimed amount, deductible
- **Documents**: List of supporting materials
- **Risk Assessment**: Low/Medium/High based on patterns

Data Automation automatically:
- Performs OCR if needed (scanned documents, images)
- Extracts text and understands document structure
- Identifies fields based on schema definitions
- Validates data types and formats
- Returns structured JSON with confidence scores

### Step 5: Summarization
Bedrock Runtime generates executive summary using the extracted structured data:
- Claim overview (2-3 sentences)
- Key facts
- Recommended action
- Priority level

### Step 6: Results Storage
Processed results saved as JSON:
```json
{
  "document_key": "claims/claim_12345.pdf",
  "processed_at": "2024-02-06T10:30:00Z",
  "extraction_method": "bedrock_data_automation",
  "extracted_data": {
    "claim_type": "auto",
    "claimant_name": "John Smith",
    "policy_number": "AUTO-2024-789456",
    "claimant_contact": {
      "email": "john.smith@email.com",
      "phone": "(555) 123-4567"
    },
    "incident_date": "2024-01-15",
    "incident_location": "Interstate 95, Exit 42, Miami, FL",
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
  },
  "summary": "Auto collision claim for $4,500...",
  "status": "completed"
}
```

## Benefits

1. **Speed**: Documents processed in seconds vs hours
2. **Consistency**: Schema-driven extraction ensures uniform data
3. **Accuracy**: Purpose-built models for document understanding
4. **Scalability**: Handles thousands of documents automatically
5. **Cost Reduction**: 70% reduction in manual processing time
6. **OCR Built-in**: No separate service needed for scanned documents
7. **Validation**: Automatic data type and format validation

## Usage Examples

### Automated Processing (Production)
```bash
# Upload to S3 - automatic processing
aws s3 cp claim.pdf s3://insurance-claims-input/claims/

# Check results
aws s3 ls s3://insurance-claims-processed/processed/
```

### Manual Processing (Testing)
```bash
# Process single document
python process_claim.py --file sample_claim.txt

# View results
cat results.json
```

## Next Steps

1. **Integration**: Connect to claims management system
2. **Dashboard**: Build web UI for viewing results
3. **Notifications**: Email alerts for high-priority claims
4. **Analytics**: Track processing metrics and patterns
5. **Multi-language**: Support for Spanish, French claims
