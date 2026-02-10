# Implementation Guide

## Quick Reference

This guide helps you implement the Insurance Claims IDP solution based on the architectural decisions documented in [ARCHITECTURE_DECISIONS.md](ARCHITECTURE_DECISIONS.md).

---

## Model Configuration

### Summary Generation Model Selection

Based on your use case, configure the appropriate model in `.env`:

#### **Production (Recommended)**
```bash
# Best quality for customer-facing summaries
BEDROCK_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0
```

#### **High Volume / Cost-Optimized**
```bash
# 90% cost savings, good quality for internal use
BEDROCK_MODEL_ID=anthropic.claude-3-haiku-20240307-v1:0
```

#### **Complex Claims / Fraud Investigation**
```bash
# Maximum accuracy for high-stakes decisions
BEDROCK_MODEL_ID=anthropic.claude-3-opus-20240229-v1:0
```

See [MODEL_SELECTION_GUIDE.md](MODEL_SELECTION_GUIDE.md) for detailed comparison.

---

## Architecture Components

### 1. Document Processing (Bedrock Data Automation)
**Purpose:** Extract structured data from claim documents

**Configuration:**
- Automatically configured by `document_processor.py`
- No model selection needed (service-managed)
- Schema defined in code

**What it does:**
- OCR for scanned documents
- Layout understanding
- Schema-based extraction
- Data validation

### 2. Summary Generation (Claude Models)
**Purpose:** Create human-readable summaries

**Configuration:**
- Set via `BEDROCK_MODEL_ID` environment variable
- Choose based on use case (see above)

**What it does:**
- Analyzes extracted data
- Generates executive summary
- Provides recommendations
- Assesses risk level

### 3. Event Processing (Lambda)
**Purpose:** Orchestrate the workflow

**Configuration:**
- Deployed via `deploy.py`
- Triggered by S3 events
- Timeout: 5 minutes (configurable)

**What it does:**
- Receives S3 upload events
- Invokes Data Automation
- Generates summary
- Saves results

### 4. Storage (S3)
**Purpose:** Store documents and results

**Configuration:**
- Input bucket: `INPUT_BUCKET_NAME`
- Output bucket: `OUTPUT_BUCKET_NAME`

**Structure:**
```
input-bucket/
  └── claims/
      └── claim-12345.pdf

output-bucket/
  └── processed/
      └── claim-12345.pdf.json
```

---

## Deployment Steps

### 1. Prerequisites
```bash
# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials
aws configure

# Enable Bedrock models in AWS Console
# Navigate to: Bedrock → Model access → Enable models
```

### 2. Configure Environment
```bash
# Copy example configuration
cp .env.example .env

# Edit .env with your values
nano .env
```

Required values:
- `AWS_REGION`: Your AWS region (e.g., us-east-1)
- `AWS_ACCOUNT_ID`: Your AWS account ID
- `INPUT_BUCKET_NAME`: Unique bucket name for uploads
- `OUTPUT_BUCKET_NAME`: Unique bucket name for results
- `BEDROCK_MODEL_ID`: Choose based on use case

### 3. Deploy Infrastructure
```bash
# Deploy all components
python deploy.py
```

This creates:
- S3 input bucket
- S3 output bucket
- Lambda function
- IAM roles and policies
- S3 event trigger

### 4. Verify Deployment
```bash
# Check buckets
aws s3 ls | grep insurance-claims

# Check Lambda function
aws lambda get-function --function-name insurance-claims-processor

# Check IAM role
aws iam get-role --role-name insurance-claims-lambda-role
```

---

## Testing

### Test with Sample Document
```bash
# Process sample claim
python process_claim.py --file sample_claim.txt

# Check results
aws s3 ls s3://your-output-bucket/processed/
```

### Test Automatic Processing
```bash
# Upload to S3 (triggers automatic processing)
aws s3 cp sample_claim.txt s3://your-input-bucket/claims/

# Wait 30 seconds, then check results
aws s3 cp s3://your-output-bucket/processed/sample_claim.txt.json -
```

### Test Different Models
```bash
# Test with Haiku (fast, cheap)
BEDROCK_MODEL_ID=anthropic.claude-3-haiku-20240307-v1:0 \
  python process_claim.py --file sample_claim.txt

# Test with Sonnet (balanced)
BEDROCK_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0 \
  python process_claim.py --file sample_claim.txt

# Compare quality and speed
```

---

## Monitoring

### CloudWatch Metrics
```bash
# View Lambda invocations
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=insurance-claims-processor \
  --start-time 2026-02-06T00:00:00Z \
  --end-time 2026-02-06T23:59:59Z \
  --period 3600 \
  --statistics Sum

# View Lambda errors
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Errors \
  --dimensions Name=FunctionName,Value=insurance-claims-processor \
  --start-time 2026-02-06T00:00:00Z \
  --end-time 2026-02-06T23:59:59Z \
  --period 3600 \
  --statistics Sum
```

### CloudWatch Logs
```bash
# View Lambda logs
aws logs tail /aws/lambda/insurance-claims-processor --follow

# Search for errors
aws logs filter-log-events \
  --log-group-name /aws/lambda/insurance-claims-processor \
  --filter-pattern "ERROR"
```

### Cost Monitoring
```bash
# Check Bedrock usage
aws ce get-cost-and-usage \
  --time-period Start=2026-02-01,End=2026-02-28 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --filter file://bedrock-filter.json
```

---

## Optimization

### Cost Optimization

#### 1. Choose Right Model for Use Case
```python
# Dynamic model selection based on claim value
def select_model(claim_value):
    if claim_value > 50000:
        return "anthropic.claude-3-5-sonnet-20241022-v2:0"  # Quality
    elif claim_value > 10000:
        return "anthropic.claude-3-haiku-20240307-v1:0"     # Balanced
    else:
        return "amazon.titan-text-express-v1"               # Cost
```

#### 2. Implement Caching
```python
# Cache extracted data to avoid re-processing
import hashlib

def get_cache_key(document):
    return hashlib.sha256(document).hexdigest()

# Check cache before processing
cache_key = get_cache_key(document)
if cache_exists(cache_key):
    return get_from_cache(cache_key)
```

#### 3. Batch Processing
```python
# Process multiple documents in single Lambda invocation
def process_batch(documents):
    results = []
    for doc in documents:
        result = process_claim(doc)
        results.append(result)
    return results
```

### Performance Optimization

#### 1. Use Provisioned Concurrency
```bash
# For predictable workloads
aws lambda put-provisioned-concurrency-config \
  --function-name insurance-claims-processor \
  --provisioned-concurrent-executions 10
```

#### 2. Optimize Lambda Memory
```bash
# Test different memory settings
for memory in 512 1024 2048; do
  aws lambda update-function-configuration \
    --function-name insurance-claims-processor \
    --memory-size $memory
  # Run tests and measure performance
done
```

#### 3. Parallel Processing
```python
# Process extraction and summary in parallel
import concurrent.futures

with concurrent.futures.ThreadPoolExecutor() as executor:
    extraction_future = executor.submit(extract_data, document)
    # Start summary as soon as extraction completes
    extraction_result = extraction_future.result()
    summary = generate_summary(extraction_result)
```

---

## Scaling

### Horizontal Scaling
- **Automatic**: Lambda scales automatically with load
- **Limit**: 1000 concurrent executions (default)
- **Increase**: Request limit increase via AWS Support

### Vertical Scaling
- **Lambda Memory**: 512 MB - 10 GB
- **Lambda Timeout**: 15 minutes max
- **Recommendation**: 1024 MB, 5 minutes for most claims

### Handling High Volume

#### Option 1: Add SQS Queue
```
S3 → SQS → Lambda → Bedrock
```
Benefits:
- Rate limiting
- Better error handling
- Dead letter queue

#### Option 2: Use Step Functions
```
S3 → Step Functions → [Extract → Summarize → Save]
```
Benefits:
- Visual workflow
- Better error handling
- Retry logic

---

## Troubleshooting

### Common Issues

#### 1. Lambda Timeout
**Symptom:** Function times out before completion

**Solution:**
```bash
# Increase timeout
aws lambda update-function-configuration \
  --function-name insurance-claims-processor \
  --timeout 300  # 5 minutes
```

#### 2. Bedrock Throttling
**Symptom:** `ThrottlingException` errors

**Solution:**
- Request quota increase
- Implement exponential backoff
- Add SQS queue for rate limiting

#### 3. Out of Memory
**Symptom:** Lambda runs out of memory

**Solution:**
```bash
# Increase memory
aws lambda update-function-configuration \
  --function-name insurance-claims-processor \
  --memory-size 2048
```

#### 4. Model Not Available
**Symptom:** `AccessDeniedException` for Bedrock model

**Solution:**
- Enable model access in Bedrock console
- Check region availability
- Verify IAM permissions

### Debug Mode

Enable detailed logging:
```python
# In document_processor.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## Security Best Practices

### 1. Encryption
```bash
# Enable S3 bucket encryption
aws s3api put-bucket-encryption \
  --bucket insurance-claims-input \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'
```

### 2. Access Control
```bash
# Restrict S3 bucket access
aws s3api put-bucket-policy \
  --bucket insurance-claims-input \
  --policy file://bucket-policy.json
```

### 3. Audit Logging
```bash
# Enable CloudTrail for Bedrock API calls
aws cloudtrail create-trail \
  --name bedrock-audit \
  --s3-bucket-name audit-logs-bucket
```

### 4. Secrets Management
```bash
# Store sensitive config in Secrets Manager
aws secretsmanager create-secret \
  --name insurance-idp-config \
  --secret-string file://config.json
```

---

## Production Checklist

- [ ] Enable Bedrock model access in target region
- [ ] Configure appropriate summary model for use case
- [ ] Set up CloudWatch alarms for errors and latency
- [ ] Enable S3 bucket encryption
- [ ] Configure S3 lifecycle policies
- [ ] Set up CloudTrail logging
- [ ] Implement cost monitoring
- [ ] Test with production-like documents
- [ ] Document runbook for operations team
- [ ] Set up backup and disaster recovery
- [ ] Configure auto-scaling limits
- [ ] Review and test IAM permissions
- [ ] Set up monitoring dashboard
- [ ] Create incident response plan

---

## Next Steps

1. **Review Architecture**: Read [ARCHITECTURE_DECISIONS.md](ARCHITECTURE_DECISIONS.md)
2. **Choose Models**: Review [MODEL_SELECTION_GUIDE.md](MODEL_SELECTION_GUIDE.md)
3. **Deploy**: Follow deployment steps above
4. **Test**: Process sample documents
5. **Monitor**: Set up CloudWatch dashboards
6. **Optimize**: Tune based on actual usage patterns

## Support

For issues or questions:
1. Check [WORKFLOW.md](WORKFLOW.md) for system overview
2. Review [BEDROCK_DATA_AUTOMATION.md](BEDROCK_DATA_AUTOMATION.md) for Data Automation details
3. Check CloudWatch logs for errors
4. Review AWS Bedrock documentation
