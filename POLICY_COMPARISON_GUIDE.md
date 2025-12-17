# Policy Comparison API - Complete Guide

## Overview

The Policy Comparison API uses AI (Llama 3.2 LLM via Ollama) to intelligently compare insurance policy documents based on user-specified parameters and provide recommendations.

---

## Features

✅ **Dynamic Parameters** - Compare any parameters you specify
✅ **LLM-Powered Analysis** - Uses Llama 3.2 for intelligent understanding
✅ **Detailed Reasoning** - Explains WHY one policy is better
✅ **Side-by-Side Comparison** - Extracted data for each parameter
✅ **Flexible** - Works with any OCR-extracted documents

---

## Prerequisites

### 1. Install Llama 3.2 Model

```bash
ollama pull llama3.2
```

Verify installation:
```bash
ollama list | grep llama3.2
```

### 2. Have OCR Documents Ready

Process your PDFs first:
```bash
curl -X POST "http://localhost:8000/process" \
  -F "files=@policy1.pdf" \
  -F "files=@policy2.pdf"
```

This creates OCR files in `ocr_outputs/` directory.

---

## Quick Start

### 1. Start the API Server

```bash
python3 api.py
```

### 2. Run Test Comparison

```bash
python3 test_comparison.py
```

This will compare the two BrightRock sample policies.

---

## API Usage

### Endpoint

```
POST /compare-policies
```

### Request Format

```json
{
  "document1": "OCR_policy1.txt",
  "document2": "OCR_policy2.txt",
  "parameters": [
    "Premium (monthly cost)",
    "Total coverage amount",
    "Maximum coverage age",
    "Accidental death cover",
    "Premium waiver on disability"
  ],
  "model_name": "llama3.2:latest"
}
```

### Response Format

```json
{
  "success": true,
  "document1": {
    "filename": "OCR_policy1.txt",
    "extracted_data": {
      "Premium (monthly cost)": "R2,096.93",
      "Total coverage amount": "R5,000,000",
      ...
    }
  },
  "document2": {
    "filename": "OCR_policy2.txt",
    "extracted_data": {
      "Premium (monthly cost)": "R2,664.51",
      "Total coverage amount": "R6,784,831",
      ...
    }
  },
  "comparison": {
    "recommended_document": "document1",
    "confidence": "high",
    "overall_reasoning": "Document 1 provides better value for money with lower premium while maintaining substantial coverage...",
    "detailed_analysis": {
      "Premium (monthly cost)": {
        "document1_value": "R2,096.93",
        "document2_value": "R2,664.51",
        "winner": "document1",
        "reason": "Document 1 has significantly lower monthly premium"
      },
      ...
    },
    "key_advantages": [
      "Lower monthly premium (R2,096 vs R2,664)",
      "Simpler policy structure",
      "Better value for money ratio"
    ],
    "considerations": [
      "Document 2 has higher total coverage",
      "Document 2 covers until age 69 vs 65"
    ]
  },
  "summary": "Formatted text summary",
  "parameters_analyzed": [...]
}
```

---

## Example Usage

### Example 1: Compare with curl

```bash
curl -X POST "http://65.2.125.223:8000/compare-policies" \
  -H "Content-Type: application/json" \
  -d '{
    "document1": "OCR_Ministral_BrightRock - Forrest Gorczany'"'"'s Cover Proposal - reference 109967710.txt",
    "document2": "OCR_Ministral_BrightRock - Leslie Runolfsdottir'"'"'s Cover Proposal - reference 123673303.txt",
    "parameters": [
      "Premium",
      "Coverage amount",
      "Maximum coverage age"
    ]
  }'
```

### Example 2: Compare with Python

```python
import requests

url = "http://localhost:8000/compare-policies"

data = {
    "document1": "policy1.txt",
    "document2": "policy2.txt",
    "parameters": [
        "Premium",
        "Coverage",
        "Age limit",
        "Accidental cover"
    ]
}

response = requests.post(url, json=data, timeout=120)
result = response.json()

print("Recommended:", result["comparison"]["recommended_document"])
print("\nReasoning:")
print(result["comparison"]["overall_reasoning"])
```

### Example 3: Using Postman

1. **Method:** POST
2. **URL:** `http://65.2.125.223:8000/compare-policies`
3. **Headers:**
   - Content-Type: `application/json`
4. **Body (JSON):**
```json
{
  "document1": "policy1.txt",
  "document2": "policy2.txt",
  "parameters": ["Premium", "Coverage"]
}
```

---

## Supported Parameters

You can compare ANY parameters you want! The LLM will intelligently extract them. Common parameters for insurance policies:

### Coverage Parameters
- Premium (monthly cost)
- Total coverage amount
- Coverage for permanent disability
- Coverage for death
- Accidental death cover
- Critical illness cover

### Policy Terms
- Maximum coverage age
- Minimum coverage age
- Policy term duration
- Premium payment options
- Grace period

### Benefits & Features
- Premium waiver on disability
- Premium waiver on critical illness
- Money back benefits
- Maturity benefits
- Free health benefits
- Loyalty bonuses

### Claims
- Claim settlement ratio
- Claim settlement time
- No-claim bonus

### Flexibility
- Option to delay premium payment
- Policy loan facility
- Surrender value
- Revival period

**Pro Tip:** Be specific with parameter names for better extraction:
- ✅ "Premium (monthly cost)"
- ✅ "Maximum coverage age (retirement age)"
- ❌ "Cost" (too vague)

---

## Advanced Usage

### 1. Compare with Custom Model

If you have a different Llama model:

```json
{
  "document1": "policy1.txt",
  "document2": "policy2.txt",
  "parameters": ["Premium"],
  "model_name": "llama3:70b"
}
```

### 2. Compare Many Parameters

The more parameters, the longer it takes (30-120 seconds):

```python
parameters = [
    "Premium",
    "Coverage",
    "Age limit",
    "Accidental cover",
    "Critical illness",
    "Disability waiver",
    "Money back",
    "Claim ratio",
    "Free benefits",
    "Payment options"
]
```

### 3. Quick Comparison (3 parameters)

For faster results, compare fewer parameters:

```bash
python3 test_comparison.py --quick
```

---

## Performance Tips

### Processing Time

| Parameters | Expected Time |
|------------|---------------|
| 1-3        | 20-30 seconds |
| 4-6        | 40-60 seconds |
| 7-10       | 60-90 seconds |
| 11+        | 90-120 seconds |

### Optimization

1. **Start with fewer parameters** for quick tests
2. **Use specific parameter names** for better extraction
3. **Increase timeout** for many parameters
4. **Use better models** (llama3:70b) for more accurate analysis

---

## Troubleshooting

### Error: Model not available

```
LLM model 'llama3.2:latest' not available
```

**Solution:**
```bash
ollama pull llama3.2
```

### Error: Document not found

```
Document not found: policy1.txt
```

**Solution:** Make sure the OCR file exists:
```bash
ls ocr_outputs/
```

### Error: Request timeout

**Solution:** Increase timeout or reduce parameters:
```python
response = requests.post(url, json=data, timeout=180)  # 3 minutes
```

### LLM Returns Unexpected Results

**Solution:**
1. Be more specific with parameter names
2. Check if document contains the information
3. Try a different model (llama3:70b is more capable)

---

## Integration with Frontend

### JavaScript Example

```javascript
async function comparePolicies(doc1, doc2, parameters) {
  const response = await fetch('http://65.2.125.223:8000/compare-policies', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      document1: doc1,
      document2: doc2,
      parameters: parameters
    })
  });

  const result = await response.json();

  // Display recommendation
  console.log('Recommended:', result.comparison.recommended_document);
  console.log('Reasoning:', result.comparison.overall_reasoning);

  // Display to user
  displayRecommendation(result);
}
```

### React Example

```jsx
const [comparing, setComparing] = useState(false);
const [result, setResult] = useState(null);

const handleCompare = async () => {
  setComparing(true);

  const response = await fetch('http://api.example.com/compare-policies', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      document1: 'policy1.txt',
      document2: 'policy2.txt',
      parameters: selectedParameters
    })
  });

  const data = await response.json();
  setResult(data);
  setComparing(false);
};
```

---

## Best Practices

### 1. Parameter Selection

✅ **DO:**
- Use specific, descriptive parameter names
- Include units (e.g., "Premium (monthly cost in Rands)")
- Be consistent across requests

❌ **DON'T:**
- Use vague names ("Cost", "Amount")
- Mix languages or formats
- Use too many parameters (>15)

### 2. Error Handling

Always handle errors gracefully:

```python
try:
    response = requests.post(url, json=data, timeout=120)
    response.raise_for_status()
    result = response.json()

    if result.get("success"):
        # Process result
        pass
    else:
        print("Comparison failed:", result.get("error"))

except requests.exceptions.Timeout:
    print("Request timed out - try fewer parameters")
except requests.exceptions.ConnectionError:
    print("Cannot connect to API server")
```

### 3. Caching Results

For production, cache comparison results:

```python
import hashlib

def get_cache_key(doc1, doc2, params):
    data = f"{doc1}|{doc2}|{','.join(sorted(params))}"
    return hashlib.md5(data.encode()).hexdigest()

# Check cache before API call
cache_key = get_cache_key(doc1, doc2, parameters)
if cache_key in cache:
    return cache[cache_key]
```

---

## Production Deployment

### 1. Add Authentication

Protect the endpoint with API keys or JWT.

### 2. Rate Limiting

Limit requests to prevent abuse (LLM calls are expensive).

### 3. Async Processing

For production, consider:
- Job queue (Celery, RQ)
- WebSocket for real-time updates
- Progress notifications

### 4. Monitoring

Track:
- Average processing time
- Success/failure rate
- Model performance
- User satisfaction

---

## Examples with Your Documents

### Compare BrightRock Policies

```bash
curl -X POST "http://65.2.125.223:8000/compare-policies" \
  -H "Content-Type: application/json" \
  -d '{
    "document1": "OCR_Ministral_BrightRock - Forrest Gorczany'"'"'s Cover Proposal - reference 109967710.txt",
    "document2": "OCR_Ministral_BrightRock - Leslie Runolfsdottir'"'"'s Cover Proposal - reference 123673303.txt",
    "parameters": [
      "Premium (monthly cost)",
      "Coverage for permanent disability",
      "Coverage for death",
      "Maximum coverage age",
      "Premium waiver on disability or critical illness"
    ]
  }'
```

---

## FAQ

**Q: How accurate is the LLM extraction?**
A: Llama 3.2 is quite accurate for structured data. For critical decisions, always verify extracted values.

**Q: Can I compare more than 2 documents?**
A: Currently supports 2 documents. For multiple comparisons, make separate API calls.

**Q: What if a parameter isn't in the document?**
A: The LLM will return "Not specified in document" for that parameter.

**Q: Can I use this for non-insurance documents?**
A: Yes! The API works for any document comparison. Just adjust your parameters.

**Q: How much does it cost?**
A: If self-hosted with Ollama, it's free! Only costs are compute resources.

---

## Support

- **API Documentation:** http://65.2.125.223:8000/docs
- **Test Script:** `python3 test_comparison.py`
- **Issues:** Check API logs for detailed error messages

---

## Next Steps

1. ✅ Test with sample policies: `python3 test_comparison.py`
2. ✅ Try your own parameters
3. ✅ Integrate with your frontend
4. ✅ Deploy to production with authentication

Happy comparing! 🎯
