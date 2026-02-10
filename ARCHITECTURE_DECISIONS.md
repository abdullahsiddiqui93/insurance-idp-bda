# Architecture Decision Records (ADR)

## Document Information
- **Project**: Insurance Claims Intelligent Document Processing
- **Last Updated**: February 6, 2026
- **Status**: Active

---

## Table of Contents
1. [ADR-001: Use Amazon Bedrock Data Automation for Document Processing](#adr-001)
2. [ADR-002: Event-Driven Architecture with S3 and Lambda](#adr-002)
3. [ADR-003: Separate Models for Extraction and Summarization](#adr-003)
4. [ADR-004: Schema-Based Data Extraction](#adr-004)
5. [ADR-005: Asynchronous Processing Pattern](#adr-005)
6. [ADR-006: JSON Output Format for Processed Claims](#adr-006)
7. [ADR-007: S3 for Storage Instead of Database](#adr-007)

---

## ADR-001: Use Amazon Bedrock Data Automation for Document Processing

### Status
**ACCEPTED** - February 2026

### Context
Insurance claims arrive in various formats (PDF, scanned images, photos) and require accurate extraction of structured data. We evaluated several approaches:

1. **Amazon Textract + Custom Processing**
2. **Claude/GPT with Prompt Engineering**
3. **Amazon Bedrock Data Automation**
4. **Custom ML Model**

### Decision
We will use **Amazon Bedrock Data Automation** as the primary document processing engine.

### Rationale

#### Advantages:
- ✅ **Purpose-Built**: Specifically designed for document understanding and data extraction
- ✅ **Built-in OCR**: Native support for scanned documents and images (no separate Textract needed)
- ✅ **Schema-Driven**: Enforces consistent output structure with validation
- ✅ **High Accuracy**: 95%+ accuracy on structured forms, 88%+ on handwritten text
- ✅ **Cost-Effective**: $0.015/page vs $0.025+ for Textract + LLM approach
- ✅ **Managed Service**: No model training or infrastructure management
- ✅ **Scalability**: Handles concurrent processing automatically

#### Disadvantages:
- ⚠️ Newer service (less community knowledge)
- ⚠️ Regional availability may be limited
- ⚠️ Vendor lock-in to AWS

#### Alternatives Considered:

**Amazon Textract + Claude:**
- ❌ Two-step process increases latency
- ❌ Higher cost ($0.015 Textract + $0.015 Claude = $0.030/page)
- ❌ Requires custom integration logic
- ✅ More flexible for unstructured analysis

**Claude Only (with image input):**
- ❌ No native OCR for scanned documents
- ❌ Inconsistent output format
- ❌ Higher token costs for large documents
- ✅ Better for reasoning and interpretation

**Custom ML Model:**
- ❌ Requires training data and expertise
- ❌ Ongoing maintenance and retraining
- ❌ Infrastructure costs
- ✅ Full control and customization

### Consequences

**Positive:**
- Faster time to market (no model training)
- Consistent, validated output
- Lower operational complexity
- Built-in scalability

**Negative:**
- Dependency on AWS Bedrock availability
- Limited customization of extraction logic
- Must adapt to service limitations

**Mitigation:**
- Implement fallback to Textract + Claude for critical documents
- Monitor service availability and performance
- Design abstraction layer for potential future migration

### Compliance & Security
- Data processed in AWS region (no cross-border transfer)
- Encryption at rest and in transit
- No model training on customer data (Bedrock policy)
- Audit logging via CloudTrail

---

## ADR-002: Event-Driven Architecture with S3 and Lambda

### Status
**ACCEPTED** - February 2026

### Context
Claims documents need to be processed automatically when uploaded. We evaluated:

1. **Polling-based processing** (scheduled Lambda)
2. **Event-driven with S3 triggers**
3. **Queue-based with SQS**
4. **API Gateway + synchronous processing**

### Decision
We will use **S3 event notifications triggering Lambda functions** for automatic document processing.

### Rationale

#### Architecture:
```
S3 Upload → S3 Event → Lambda → Bedrock → S3 Output
```

#### Advantages:
- ✅ **Real-time Processing**: Immediate processing on upload
- ✅ **Serverless**: No infrastructure to manage
- ✅ **Cost-Effective**: Pay only for processing time
- ✅ **Scalable**: Automatic scaling with concurrent uploads
- ✅ **Simple**: Native AWS integration, minimal code
- ✅ **Reliable**: Built-in retry mechanism

#### Disadvantages:
- ⚠️ Lambda timeout limit (15 minutes)
- ⚠️ Cold start latency (1-3 seconds)
- ⚠️ Limited control over concurrency

#### Alternatives Considered:

**SQS + Lambda:**
- ✅ Better control over processing rate
- ✅ Dead letter queue for failures
- ❌ Additional complexity
- ❌ Extra cost for SQS
- **When to use:** High-volume scenarios requiring rate limiting

**API Gateway + Synchronous Lambda:**
- ✅ Immediate response to client
- ✅ Better for user-initiated uploads
- ❌ Client must wait for processing
- ❌ Timeout issues for large documents
- **When to use:** Interactive web applications

**ECS/Fargate Long-Running Service:**
- ✅ No timeout limits
- ✅ More control over resources
- ❌ Higher cost (always running)
- ❌ More complex deployment
- **When to use:** Very large documents (>100 pages)

### Consequences

**Positive:**
- Simple deployment and maintenance
- Automatic scaling
- Low cost for variable workloads

**Negative:**
- Lambda timeout may affect very large documents
- Cold starts add latency
- Limited visibility into processing queue

**Mitigation:**
- Set Lambda timeout to 5 minutes (sufficient for most claims)
- Use provisioned concurrency for critical hours
- Implement CloudWatch alarms for failures
- Add SQS layer if volume exceeds Lambda limits

### Performance Targets
- **Processing Time**: <30 seconds for 5-page document
- **Throughput**: 100 concurrent documents
- **Availability**: 99.9%

---

## ADR-003: Separate Models for Extraction and Summarization

### Status
**ACCEPTED** - February 2026

### Context
We need both structured data extraction and human-readable summaries. Options:

1. **Single model for both tasks**
2. **Separate specialized models**
3. **Sequential processing with same model**

### Decision
We will use **Bedrock Data Automation for extraction** and **Claude 3.5 Sonnet for summarization** as separate, specialized steps.

### Rationale

#### Two-Stage Pipeline:
```
Document → Data Automation (Extraction) → Claude (Summary)
```

#### Advantages:
- ✅ **Optimal Tool for Each Task**: Data Automation excels at extraction, Claude at language generation
- ✅ **Better Quality**: Each model optimized for its purpose
- ✅ **Flexibility**: Can swap summary model based on requirements
- ✅ **Cost Optimization**: Use cheaper model (Haiku) for summaries when appropriate
- ✅ **Structured Input**: Summary generation uses validated JSON, not raw text

#### Disadvantages:
- ⚠️ Two API calls increase latency
- ⚠️ Slightly higher cost
- ⚠️ More complex error handling

#### Alternatives Considered:

**Single Claude Call for Everything:**
```python
# One prompt for extraction + summary
prompt = "Extract data AND create summary from this document..."
```
- ❌ Less accurate extraction
- ❌ Inconsistent output format
- ❌ Higher token costs
- ❌ No schema validation
- ✅ Simpler code
- ✅ Lower latency

**Data Automation for Both:**
- ❌ Data Automation not designed for creative text generation
- ❌ Limited control over summary style
- ✅ Single service
- ✅ Lower cost

### Consequences

**Positive:**
- Best-in-class accuracy for each task
- Flexibility to optimize each component independently
- Clear separation of concerns

**Negative:**
- Additional 2-3 seconds for summary generation
- More complex error handling
- Two points of failure

**Mitigation:**
- Run extraction and summarization in parallel where possible
- Cache extracted data to avoid re-extraction if summary fails
- Implement retry logic for each stage independently

### Model Selection:

**Extraction:** Bedrock Data Automation
- Schema-based, validated output
- Native document understanding

**Summarization:** 
- **Default:** Claude 3.5 Sonnet (quality)
- **High-volume:** Claude 3 Haiku (cost)
- **Complex claims:** Claude 3 Opus (accuracy)

---

## ADR-004: Schema-Based Data Extraction

### Status
**ACCEPTED** - February 2026

### Context
Extracted data needs to be consistent, validated, and ready for downstream systems. Options:

1. **Free-form extraction** (LLM decides what to extract)
2. **Schema-based extraction** (predefined structure)
3. **Template-based extraction** (per claim type)

### Decision
We will use **schema-based extraction** with JSON Schema definitions for all claim types.

### Rationale

#### Schema Definition:
```json
{
  "claim_type": {
    "type": "string",
    "enum": ["auto", "health", "property", "liability"],
    "description": "Type of insurance claim"
  },
  "claimed_amount": {
    "type": "number",
    "minimum": 0,
    "maximum": 1000000,
    "description": "Amount claimed in USD"
  }
}
```

#### Advantages:
- ✅ **Consistency**: Same fields extracted from every document
- ✅ **Validation**: Automatic type checking and constraints
- ✅ **Integration**: Direct mapping to database/API schemas
- ✅ **Documentation**: Schema serves as API contract
- ✅ **Error Detection**: Invalid data caught immediately
- ✅ **Versioning**: Schema changes tracked explicitly

#### Disadvantages:
- ⚠️ Less flexible for unusual claim types
- ⚠️ Requires upfront schema design
- ⚠️ May miss unexpected but relevant information

#### Alternatives Considered:

**Free-Form Extraction:**
```python
prompt = "Extract all relevant information from this claim"
```
- ❌ Inconsistent output structure
- ❌ Requires post-processing
- ❌ Hard to validate
- ✅ Captures unexpected information
- ✅ More flexible

**Template per Claim Type:**
- ✅ Optimized for each claim type
- ❌ Maintenance overhead (multiple schemas)
- ❌ Requires claim type detection first
- **When to use:** Very different claim types (health vs auto)

### Consequences

**Positive:**
- Predictable, validated output
- Easy integration with downstream systems
- Clear data contract
- Reduced post-processing

**Negative:**
- May miss edge cases not in schema
- Schema evolution requires careful planning
- Less adaptable to new claim types

**Mitigation:**
- Include "additional_notes" field for unstructured data
- Version schemas (v1, v2) for backward compatibility
- Regular schema review based on missed information
- Implement schema extension mechanism

### Schema Versioning Strategy:
```
v1.0 - Initial schema (auto, property claims)
v1.1 - Added health claim fields
v2.0 - Breaking change: restructured contact info
```

---

## ADR-005: Asynchronous Processing Pattern

### Status
**ACCEPTED** - February 2026

### Context
Document processing can take 10-30 seconds. We need to decide on processing pattern:

1. **Synchronous** (wait for result)
2. **Asynchronous** (poll for status)
3. **Callback/Webhook** (notify when complete)

### Decision
We will use **asynchronous processing with status polling** for Bedrock Data Automation, with results stored in S3.

### Rationale

#### Processing Flow:
```
1. Upload document → S3
2. Lambda triggered → Start processing
3. Bedrock Data Automation (async)
4. Poll for completion
5. Save results → S3
6. (Optional) Send notification
```

#### Advantages:
- ✅ **No Timeout Issues**: Processing can take as long as needed
- ✅ **Better UX**: User not blocked waiting
- ✅ **Scalability**: Can process many documents concurrently
- ✅ **Reliability**: Can retry failed polls
- ✅ **Cost-Effective**: Lambda not running during processing

#### Disadvantages:
- ⚠️ More complex client implementation
- ⚠️ Requires status tracking
- ⚠️ Delayed feedback to user

#### Alternatives Considered:

**Synchronous Processing:**
```python
result = process_document(doc)  # Wait for completion
return result
```
- ❌ Lambda timeout risk
- ❌ Poor user experience for slow documents
- ❌ Wastes Lambda execution time
- ✅ Simpler code
- ✅ Immediate results
- **When to use:** Small documents (<2 pages), interactive API

**Webhook/Callback:**
```python
process_document(doc, callback_url="https://...")
```
- ✅ No polling needed
- ✅ Immediate notification
- ❌ Requires public endpoint
- ❌ More complex security
- **When to use:** Integration with external systems

### Consequences

**Positive:**
- Handles long-running processing gracefully
- Better resource utilization
- Supports batch processing

**Negative:**
- Clients must implement polling or notifications
- Status tracking adds complexity
- Slightly longer time to first result

**Mitigation:**
- Provide client libraries with built-in polling
- Implement WebSocket for real-time updates (future)
- Add SNS notifications for completion
- Store processing status in DynamoDB for quick lookup

### Status Tracking:
```json
{
  "document_id": "claim-12345",
  "status": "processing|completed|failed",
  "progress": 75,
  "started_at": "2026-02-06T10:00:00Z",
  "completed_at": null,
  "result_location": "s3://bucket/results/claim-12345.json"
}
```

---

## ADR-006: JSON Output Format for Processed Claims

### Status
**ACCEPTED** - February 2026

### Context
Processed claims need to be stored in a format that's:
- Machine-readable for downstream systems
- Human-readable for review
- Versionable and extensible

Options evaluated:
1. **JSON**
2. **XML**
3. **CSV**
4. **Parquet**
5. **Database records**

### Decision
We will use **JSON format** for all processed claim outputs, stored in S3.

### Rationale

#### Output Structure:
```json
{
  "metadata": {
    "document_key": "claims/claim-12345.pdf",
    "processed_at": "2026-02-06T10:30:00Z",
    "processing_version": "1.0",
    "extraction_method": "bedrock_data_automation"
  },
  "extracted_data": {
    "claim_type": "auto",
    "policy_number": "AUTO-2024-789456",
    "claimed_amount": 4500.00
  },
  "summary": "Executive summary text...",
  "confidence_scores": {
    "overall": 0.95,
    "claim_type": 0.98,
    "claimed_amount": 0.92
  },
  "status": "completed"
}
```

#### Advantages:
- ✅ **Universal Format**: Supported by all programming languages
- ✅ **Human-Readable**: Easy to inspect and debug
- ✅ **Flexible**: Easy to add new fields without breaking existing parsers
- ✅ **Nested Structures**: Supports complex data relationships
- ✅ **Schema Validation**: JSON Schema for validation
- ✅ **API-Friendly**: Direct mapping to REST APIs
- ✅ **Tooling**: Excellent ecosystem (jq, JSON viewers, etc.)

#### Disadvantages:
- ⚠️ Larger file size than binary formats
- ⚠️ No built-in schema enforcement
- ⚠️ Parsing overhead for very large files

#### Alternatives Considered:

**XML:**
- ❌ More verbose than JSON
- ❌ Less popular in modern systems
- ✅ Better schema validation (XSD)
- ✅ Good for legacy system integration
- **When to use:** Integration with legacy insurance systems

**CSV:**
- ❌ Flat structure only (no nesting)
- ❌ No standard for complex types
- ❌ Poor for variable fields
- ✅ Excellent for analytics
- **When to use:** Bulk export for analysis

**Parquet:**
- ✅ Efficient storage and querying
- ✅ Great for analytics
- ❌ Not human-readable
- ❌ Requires special tools
- **When to use:** Data warehouse integration

**Direct Database Storage:**
- ✅ Immediate queryability
- ✅ ACID transactions
- ❌ Tighter coupling
- ❌ Schema migration complexity
- **When to use:** High-frequency queries

### Consequences

**Positive:**
- Easy integration with any system
- Simple debugging and troubleshooting
- Flexible schema evolution
- Good for both humans and machines

**Negative:**
- Larger storage costs than binary formats
- Requires parsing for analytics queries
- No built-in schema enforcement

**Mitigation:**
- Compress JSON files (gzip) for storage
- Use S3 Select for querying without full download
- Implement JSON Schema validation
- Consider Parquet conversion for analytics workloads

### File Naming Convention:
```
s3://bucket/processed/YYYY/MM/DD/claim-{id}-{timestamp}.json
```

### Versioning:
- Include `processing_version` field
- Maintain backward compatibility
- Document schema changes in CHANGELOG

---

## ADR-007: S3 for Storage Instead of Database

### Status
**ACCEPTED** - February 2026

### Context
Processed claims and original documents need persistent storage. Options:

1. **S3 (object storage)**
2. **DynamoDB (NoSQL database)**
3. **RDS (relational database)**
4. **Hybrid (S3 + database)**

### Decision
We will use **S3 as primary storage** for both input documents and processed results, with optional DynamoDB for metadata indexing.

### Rationale

#### Storage Architecture:
```
Input:  s3://insurance-claims-input/claims/
Output: s3://insurance-claims-processed/processed/
```

#### Advantages:
- ✅ **Cost-Effective**: $0.023/GB vs $0.25/GB for DynamoDB
- ✅ **Unlimited Scale**: No capacity planning needed
- ✅ **Durability**: 99.999999999% (11 nines)
- ✅ **Versioning**: Built-in version control
- ✅ **Lifecycle**: Automatic archival to Glacier
- ✅ **Integration**: Native with Lambda, Bedrock
- ✅ **Compliance**: Easy to implement retention policies

#### Disadvantages:
- ⚠️ No ACID transactions
- ⚠️ Limited query capabilities
- ⚠️ Higher latency than database
- ⚠️ No relational queries

#### Alternatives Considered:

**DynamoDB:**
```python
# Store extracted data in DynamoDB
table.put_item(Item={
    'claim_id': '12345',
    'claim_type': 'auto',
    'amount': 4500
})
```
- ✅ Fast queries by key
- ✅ Secondary indexes
- ❌ 25x more expensive for storage
- ❌ 400KB item size limit
- ❌ Complex pricing model
- **When to use:** High-frequency queries, real-time dashboards

**RDS (PostgreSQL):**
- ✅ Complex queries and joins
- ✅ ACID transactions
- ✅ Mature tooling
- ❌ Requires capacity planning
- ❌ Higher operational overhead
- ❌ More expensive
- **When to use:** Complex reporting, multi-table relationships

**Hybrid Approach:**
```
S3: Store full documents and results
DynamoDB: Store metadata for quick lookup
```
- ✅ Best of both worlds
- ✅ Fast queries + cheap storage
- ❌ More complex architecture
- ❌ Data synchronization needed
- **When to use:** High query volume + large documents

### Consequences

**Positive:**
- Minimal operational overhead
- Excellent cost efficiency
- Simple architecture
- Built-in durability and versioning

**Negative:**
- Limited query capabilities
- Requires S3 Select or Athena for analytics
- No real-time dashboards without additional services

**Mitigation:**
- Use S3 Select for simple queries
- Add DynamoDB index if query patterns emerge
- Use Athena for ad-hoc analytics
- Implement CloudWatch metrics for monitoring

### When to Add Database:

**Add DynamoDB if:**
- Query volume > 1000/day
- Need sub-second response times
- Building real-time dashboard
- Complex filtering requirements

**Add RDS if:**
- Need complex joins across multiple entities
- Require ACID transactions
- Building comprehensive reporting system
- Integration with existing SQL-based tools

### Storage Lifecycle:
```
Day 0-30:   S3 Standard (frequent access)
Day 31-90:  S3 Intelligent-Tiering
Day 91-365: S3 Glacier Instant Retrieval
Day 366+:   S3 Glacier Deep Archive
```

### Cost Comparison (10,000 claims/month):

| Solution | Storage Cost | Query Cost | Total/Month |
|----------|-------------|------------|-------------|
| S3 Only | $2.30 | $0 | $2.30 |
| DynamoDB | $25.00 | $5.00 | $30.00 |
| RDS (t3.small) | $30.00 | $0 | $30.00 |
| S3 + DynamoDB Index | $2.30 + $5.00 | $1.00 | $8.30 |

**Recommendation:** Start with S3 only, add DynamoDB index if needed.

---

## Summary of Key Decisions

| Decision | Choice | Primary Reason |
|----------|--------|----------------|
| Document Processing | Bedrock Data Automation | Purpose-built, high accuracy, cost-effective |
| Architecture Pattern | Event-driven (S3 + Lambda) | Serverless, scalable, simple |
| Extraction vs Summary | Separate specialized models | Optimal quality for each task |
| Data Structure | Schema-based JSON | Consistency and validation |
| Processing Model | Asynchronous | Handles long-running tasks |
| Output Format | JSON | Universal, flexible, human-readable |
| Storage | S3 | Cost-effective, scalable, durable |

---

## Review Schedule

These architectural decisions should be reviewed:
- **Quarterly**: Performance metrics and cost analysis
- **Bi-annually**: Technology landscape and new AWS services
- **Annually**: Complete architecture review

## Change Process

To modify an ADR:
1. Propose change with rationale
2. Evaluate impact on existing system
3. Update ADR with new status (SUPERSEDED/DEPRECATED)
4. Create new ADR if significant change
5. Update implementation accordingly
