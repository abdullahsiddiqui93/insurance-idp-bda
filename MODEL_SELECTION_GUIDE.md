# Amazon Bedrock Model Selection Guide

## Overview

This document explains the appropriate choice of Amazon Bedrock models for different tasks in the Insurance Claims IDP solution.

---

## 1. Document Understanding

### Recommended Model: **Bedrock Data Automation**

**Why This Choice:**

Bedrock Data Automation is purpose-built for document understanding and is the optimal choice for insurance claims processing.

**Note on Underlying Models:**
AWS does not publicly disclose which specific foundation models BDA uses internally. BDA is a managed service that orchestrates multiple AI models behind a unified API. AWS handles model selection, optimization, and updates automatically. This abstraction allows AWS to improve the service without breaking customer implementations.

#### Key Capabilities:
- **Native Document Processing**: Understands document structure, layouts, tables, and forms
- **Built-in OCR**: Automatically extracts text from scanned documents and images
- **Multi-format Support**: Handles PDF, TIFF, PNG, JPEG without preprocessing
- **Spatial Understanding**: Recognizes relationships between text elements (headers, values, labels)
- **Form Recognition**: Identifies key-value pairs in structured forms

#### Use Cases in Insurance Claims:
- ✅ Reading claim forms (structured and semi-structured)
- ✅ Processing scanned police reports
- ✅ Extracting data from medical records
- ✅ Understanding repair estimates and invoices
- ✅ Processing driver's license and ID documents

#### Performance Characteristics:
- **Accuracy**: 95%+ for printed text, 90%+ for handwritten text
- **Speed**: 2-5 seconds per page
- **Cost**: $0.015 per page (approximate)

#### Alternative Models (Not Recommended for Document Understanding):
- ❌ **Claude/GPT models**: Require pre-extracted text, no native OCR
- ❌ **Amazon Textract**: Good for OCR but lacks semantic understanding
- ❌ **Amazon Comprehend**: Text analysis only, not document-aware

---

## 2. Information Extraction

### Recommended Model: **Bedrock Data Automation with Schema**

**Why This Choice:**

Schema-based extraction ensures consistent, validated output across all documents.

#### Key Capabilities:
- **Schema-Driven**: Define exact fields, types, and validation rules
- **Structured Output**: Returns JSON with proper data types
- **Field Validation**: Automatic type checking (dates, numbers, enums)
- **Confidence Scores**: Provides confidence level for each extracted field
- **Context-Aware**: Understands field relationships and dependencies

#### Extraction Schema Example:

```json
{
  "claim_type": {
    "type": "string",
    "description": "Type of insurance claim",
    "enum": ["auto", "health", "property", "liability", "other"]
  },
  "policy_number": {
    "type": "string",
    "description": "Insurance policy number",
    "pattern": "^[A-Z]{2,4}-[0-9]{4}-[0-9]{6}$"
  },
  "claimed_amount": {
    "type": "number",
    "description": "Amount being claimed in USD",
    "minimum": 0,
    "maximum": 1000000
  },
  "incident_date": {
    "type": "string",
    "format": "date",
    "description": "Date when incident occurred (ISO 8601)"
  }
}
```

#### Extracted Fields for Insurance Claims:

**Primary Information:**
- Claim type (categorical)
- Policy number (string with pattern)
- Claimant name and contact (nested object)
- Incident date and location (date + string)

**Financial Information:**
- Claimed amount (number with validation)
- Deductible amount (number)
- Previous claims (array)

**Supporting Data:**
- Document references (array of strings)
- Witness information (array of objects)
- Risk indicators (categorical)

#### Alternative Approaches:

**Option A: Claude 3.5 Sonnet with Prompt Engineering**
- ⚠️ Requires careful prompt design
- ⚠️ Output format may vary
- ⚠️ Needs post-processing and validation
- ⚠️ Higher token costs
- ✅ Good for unstructured extraction
- ✅ Better for complex reasoning

**When to use:** Complex claims requiring interpretation and reasoning

**Option B: Amazon Textract + Amazon Comprehend**
- ⚠️ Two-step process (OCR + NER)
- ⚠️ Limited to predefined entity types
- ⚠️ No custom schema support
- ✅ Lower cost for simple extraction
- ✅ Fast processing

**When to use:** Simple forms with standard fields

---

## 3. Summary Generation

### Recommended Model: **Claude 3.5 Sonnet** or **Claude 3 Haiku**

**Why This Choice:**

Summary generation requires natural language understanding and generation - a task where foundation models excel.

### Model Comparison:

#### **Claude 3.5 Sonnet** (Recommended for Production)

**Model ID:** `anthropic.claude-3-5-sonnet-20241022-v2:0`

**Strengths:**
- ✅ Superior language quality and coherence
- ✅ Better context understanding
- ✅ More nuanced risk assessment
- ✅ Professional tone and clarity
- ✅ Handles complex claims with multiple factors

**Performance:**
- **Quality**: Excellent (9/10)
- **Speed**: 2-3 seconds
- **Cost**: ~$0.003 per summary (150 tokens)
- **Context Window**: 200K tokens

**Use Cases:**
- Executive summaries for adjusters
- Complex multi-party claims
- High-value claims requiring detailed analysis
- Customer-facing communications

**Example Prompt:**
```python
prompt = f"""Create a professional executive summary of this insurance claim.

Extracted Data:
{json.dumps(extracted_data, indent=2)}

Requirements:
- 100-150 words
- Include claim type, key facts, and amount
- Assess risk level and provide recommendation
- Use professional insurance industry language
- Highlight any red flags or concerns

Format: Paragraph style, suitable for claims adjuster review."""
```

#### **Claude 3 Haiku** (Recommended for Cost Optimization)

**Model ID:** `anthropic.claude-3-haiku-20240307-v1:0`

**Strengths:**
- ✅ Fast processing (sub-second)
- ✅ 90% lower cost than Sonnet
- ✅ Good quality for straightforward summaries
- ✅ Consistent output format

**Performance:**
- **Quality**: Good (7/10)
- **Speed**: <1 second
- **Cost**: ~$0.0003 per summary
- **Context Window**: 200K tokens

**Use Cases:**
- High-volume batch processing
- Simple, routine claims
- Internal notes and logs
- Quick triage summaries

**When to Choose Haiku:**
- Processing >1000 claims/day
- Budget constraints
- Simple claim types (standard auto, property)
- Internal use only (not customer-facing)

#### **Alternative Models:**

**Amazon Titan Text G1 - Express**
- ✅ Lowest cost ($0.0002 per summary)
- ⚠️ Lower quality than Claude
- ⚠️ Less nuanced understanding
- **Use case:** Very high volume, cost-sensitive scenarios

**Claude 3 Opus**
- ✅ Highest quality
- ⚠️ 5x cost of Sonnet
- ⚠️ Slower processing
- **Use case:** Legal disputes, fraud investigation, complex liability claims

---

## Model Selection Decision Tree

```
┌─────────────────────────────────────┐
│   What task are you performing?    │
└─────────────────┬───────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
        ▼                   ▼
┌───────────────┐   ┌──────────────┐
│   Document    │   │   Summary    │
│ Understanding │   │  Generation  │
│      +        │   │              │
│  Information  │   │              │
│  Extraction   │   │              │
└───────┬───────┘   └──────┬───────┘
        │                  │
        ▼                  ▼
┌───────────────┐   ┌──────────────────┐
│   Bedrock     │   │  High Volume?    │
│     Data      │   │                  │
│  Automation   │   └────┬─────────┬───┘
│               │        │         │
│ • OCR         │       Yes       No
│ • Schema      │        │         │
│ • Validation  │        ▼         ▼
└───────────────┘   ┌────────┐ ┌─────────┐
                    │ Haiku  │ │ Sonnet  │
                    │        │ │         │
                    │ Fast   │ │ Quality │
                    │ Cheap  │ │ Better  │
                    └────────┘ └─────────┘
```

---

## Cost Analysis

### Per Document Processing Cost

**Scenario: 5-page insurance claim with summary**

| Component | Model | Cost |
|-----------|-------|------|
| Document Understanding + Extraction | Bedrock Data Automation | $0.075 (5 pages × $0.015) |
| Summary Generation | Claude 3.5 Sonnet | $0.003 (150 tokens) |
| **Total per Document** | | **$0.078** |

**Alternative with Haiku:**
| Component | Model | Cost |
|-----------|-------|------|
| Document Understanding + Extraction | Bedrock Data Automation | $0.075 |
| Summary Generation | Claude 3 Haiku | $0.0003 |
| **Total per Document** | | **$0.0753** |

**Savings with Haiku:** ~4% per document

**At Scale (10,000 claims/month):**
- Sonnet: $780/month
- Haiku: $753/month
- **Savings: $27/month** (minimal - quality difference may not be worth it)

---

## Recommended Configuration by Use Case

### 1. **High-Volume, Standard Claims** (Auto, Property)
```python
DOCUMENT_PROCESSING = "bedrock-data-automation"
SUMMARY_MODEL = "anthropic.claude-3-haiku-20240307-v1:0"
```
**Rationale:** Cost optimization for routine claims

### 2. **Complex Claims** (Liability, Multi-party)
```python
DOCUMENT_PROCESSING = "bedrock-data-automation"
SUMMARY_MODEL = "anthropic.claude-3-5-sonnet-20241022-v2:0"
```
**Rationale:** Quality and nuance for complex scenarios

### 3. **Fraud Investigation**
```python
DOCUMENT_PROCESSING = "bedrock-data-automation"
SUMMARY_MODEL = "anthropic.claude-3-opus-20240229-v1:0"
ADDITIONAL_ANALYSIS = "anthropic.claude-3-5-sonnet-20241022-v2:0"
```
**Rationale:** Maximum accuracy for high-stakes decisions

### 4. **Customer-Facing Summaries**
```python
DOCUMENT_PROCESSING = "bedrock-data-automation"
SUMMARY_MODEL = "anthropic.claude-3-5-sonnet-20241022-v2:0"
TONE = "empathetic and professional"
```
**Rationale:** Quality matters for customer experience

---

## Performance Benchmarks

### Document Understanding & Extraction

| Metric | Bedrock Data Automation | Textract + Claude | Claude Only |
|--------|------------------------|-------------------|-------------|
| Accuracy (Structured Forms) | 95% | 90% | 75% |
| Accuracy (Handwritten) | 88% | 85% | N/A |
| Processing Time (5 pages) | 8-12 sec | 15-20 sec | 5-8 sec |
| Cost per Document | $0.075 | $0.065 | $0.015 |
| Setup Complexity | Low | Medium | High |
| Output Consistency | Excellent | Good | Variable |

### Summary Generation

| Metric | Claude 3.5 Sonnet | Claude 3 Haiku | Titan Express |
|--------|-------------------|----------------|---------------|
| Quality Score | 9/10 | 7/10 | 6/10 |
| Processing Time | 2-3 sec | <1 sec | 1-2 sec |
| Cost per Summary | $0.003 | $0.0003 | $0.0002 |
| Consistency | Excellent | Good | Fair |
| Tone Control | Excellent | Good | Fair |

---

## Best Practices

### 1. **Use Data Automation for All Document Tasks**
- Don't try to use Claude for OCR or layout understanding
- Let Data Automation handle the heavy lifting
- Use schema to enforce data quality

### 2. **Choose Summary Model Based on Audience**
- **Internal use**: Haiku is sufficient
- **Customer-facing**: Use Sonnet
- **Legal/Compliance**: Consider Opus

### 3. **Implement Fallback Logic**
```python
def generate_summary(data, claim_value):
    if claim_value > 50000:
        model = "claude-3-5-sonnet"  # High-value claims
    elif claim_value > 10000:
        model = "claude-3-haiku"     # Medium claims
    else:
        model = "titan-express"      # Low-value claims
    
    return invoke_model(model, data)
```

### 4. **Monitor and Optimize**
- Track accuracy by claim type
- Measure customer satisfaction with summaries
- A/B test different models
- Adjust based on cost vs. quality tradeoffs

---

## Future Considerations

### Upcoming Models to Watch:

1. **Claude 4** (Expected 2024)
   - Improved reasoning
   - Better cost/performance ratio

2. **Bedrock Data Automation V2**
   - Enhanced handwriting recognition
   - Multi-language support
   - Real-time processing

3. **Amazon Nova Models**
   - Competitive pricing
   - AWS-native optimization

### Migration Strategy:
- Start with recommended models
- Benchmark performance
- Test new models in parallel
- Gradual rollout based on results
