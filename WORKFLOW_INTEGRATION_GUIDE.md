# Workflow Integration Guide

Complete guide for integrating the PDF OCR and Policy Comparison API into your frontend application.

---

## Overview

The API now supports **TWO workflows** for processing and comparing insurance policies:

1. **Two-Step Workflow** - More control, process files separately
2. **One-Step Workflow** - Convenience, everything in one call

---

## Workflow 1: Two-Step Process (More Control)

**Use when:**
- You want to process PDFs separately from comparison
- You need to compare previously processed files
- You want to review OCR results before comparing
- You're building a file management system

### Step 1: Upload and Process PDFs

**Endpoint:** `POST /process`

**Request:**
```bash
curl -X POST "http://localhost:8000/process" \
  -F "files=@policy1.pdf" \
  -F "files=@policy2.pdf"
```

**Response:**
```json
[
  {
    "filename": "policy1.pdf",
    "status": "success",
    "message": "OCR completed successfully",
    "total_pages": 5,
    "successful_pages": 5,
    "total_time": 23.45,
    "output_file": "OCR_policy1_20231215_143022.txt",
    "output_file_path": "ocr_outputs/OCR_policy1_20231215_143022.txt"
  },
  {
    "filename": "policy2.pdf",
    "status": "success",
    "message": "OCR completed successfully",
    "total_pages": 4,
    "successful_pages": 4,
    "total_time": 19.2,
    "output_file": "OCR_policy2_20231215_143035.txt",
    "output_file_path": "ocr_outputs/OCR_policy2_20231215_143035.txt"
  }
]
```

**Frontend JavaScript Example:**
```javascript
async function uploadAndProcessPDFs(file1, file2) {
  const formData = new FormData();
  formData.append('files', file1);
  formData.append('files', file2);

  const response = await fetch('http://localhost:8000/process', {
    method: 'POST',
    body: formData
  });

  const results = await response.json();

  // Extract OCR file paths for next step
  return {
    doc1: results[0].output_file_path,  // "ocr_outputs/OCR_policy1_20231215_143022.txt"
    doc2: results[1].output_file_path   // "ocr_outputs/OCR_policy2_20231215_143035.txt"
  };
}
```

### Step 2: Compare Policies

**Endpoint:** `POST /compare-policies`

**Request:**
```bash
curl -X POST "http://localhost:8000/compare-policies" \
  -H "Content-Type: application/json" \
  -d '{
    "document1": "ocr_outputs/OCR_policy1_20231215_143022.txt",
    "document2": "ocr_outputs/OCR_policy2_20231215_143035.txt",
    "parameters": [
      "Premium (monthly cost)",
      "Total coverage amount",
      "Maximum coverage age"
    ],
    "model_name": "llama3.2:latest"
  }'
```

**Note:** The API accepts both formats:
- With path: `"ocr_outputs/OCR_policy1.txt"` ✅
- Without path: `"OCR_policy1.txt"` ✅

**Frontend JavaScript Example:**
```javascript
async function comparePolicies(doc1Path, doc2Path, parameters) {
  const response = await fetch('http://localhost:8000/compare-policies', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      document1: doc1Path,
      document2: doc2Path,
      parameters: parameters,
      model_name: 'llama3.2:latest'
    })
  });

  const result = await response.json();
  return result;
}
```

### Complete Two-Step Example

```javascript
async function twoStepWorkflow(file1, file2, parameters) {
  // Step 1: Upload and process PDFs
  console.log('Step 1: Processing PDFs...');
  const { doc1, doc2 } = await uploadAndProcessPDFs(file1, file2);

  // Optional: Display OCR results to user
  console.log('OCR completed:', doc1, doc2);

  // Step 2: Compare policies
  console.log('Step 2: Comparing policies...');
  const comparison = await comparePolicies(doc1, doc2, parameters);

  // Display recommendation
  console.log('Recommended:', comparison.comparison.recommended_document);
  console.log('Reasoning:', comparison.comparison.overall_reasoning);

  return comparison;
}

// Usage
const params = ["Premium", "Coverage", "Age limit"];
const result = await twoStepWorkflow(pdfFile1, pdfFile2, params);
```

---

## Workflow 2: One-Step Process (Convenience)

**Use when:**
- You want to upload and compare new PDFs immediately
- You want to minimize API calls
- You're building a simple comparison tool
- Frontend only needs to provide comparison parameters

### Upload, Process, and Compare in One Call

**Endpoint:** `POST /process-and-compare`

**Request:**
```bash
curl -X POST "http://localhost:8000/process-and-compare" \
  -F "files=@policy1.pdf" \
  -F "files=@policy2.pdf" \
  -F 'parameters=["Premium (monthly cost)", "Total coverage amount", "Maximum coverage age"]' \
  -F "model_name=llama3.2:latest"
```

**Response:**
```json
{
  "success": true,
  "workflow": "process-and-compare",
  "ocr_results": [
    {
      "filename": "policy1.pdf",
      "status": "success",
      "total_pages": 5,
      "successful_pages": 5,
      "total_time": 23.5,
      "output_file": "OCR_policy1_20231215_143022.txt",
      "output_file_path": "ocr_outputs/OCR_policy1_20231215_143022.txt"
    },
    {
      "filename": "policy2.pdf",
      "status": "success",
      "total_pages": 4,
      "successful_pages": 4,
      "total_time": 19.2,
      "output_file": "OCR_policy2_20231215_143035.txt",
      "output_file_path": "ocr_outputs/OCR_policy2_20231215_143035.txt"
    }
  ],
  "comparison": {
    "recommended_document": "document1",
    "confidence": "high",
    "overall_reasoning": "Document 1 offers better value with lower premium...",
    "detailed_analysis": {
      "Premium (monthly cost)": {
        "document1_value": "R2,096.93",
        "document2_value": "R2,664.51",
        "winner": "document1",
        "reason": "Document 1 has significantly lower monthly premium"
      }
    },
    "key_advantages": [
      "Lower monthly premium (R2,096 vs R2,664)",
      "Better value for money ratio"
    ],
    "considerations": [
      "Document 2 has higher total coverage"
    ]
  },
  "summary": "Formatted recommendation text...",
  "parameters_analyzed": ["Premium (monthly cost)", "Total coverage amount", "Maximum coverage age"],
  "documents_compared": {
    "document1": {
      "pdf_name": "policy1.pdf",
      "ocr_file": "OCR_policy1_20231215_143022.txt",
      "ocr_file_path": "ocr_outputs/OCR_policy1_20231215_143022.txt",
      "extracted_data": {
        "Premium (monthly cost)": "R2,096.93",
        "Total coverage amount": "R5,000,000",
        "Maximum coverage age": "65"
      }
    },
    "document2": {
      "pdf_name": "policy2.pdf",
      "ocr_file": "OCR_policy2_20231215_143035.txt",
      "ocr_file_path": "ocr_outputs/OCR_policy2_20231215_143035.txt",
      "extracted_data": {
        "Premium (monthly cost)": "R2,664.51",
        "Total coverage amount": "R6,784,831",
        "Maximum coverage age": "69"
      }
    }
  }
}
```

### Frontend JavaScript Example

```javascript
async function oneStepWorkflow(file1, file2, parameters) {
  const formData = new FormData();
  formData.append('files', file1);
  formData.append('files', file2);
  formData.append('parameters', JSON.stringify(parameters));
  formData.append('model_name', 'llama3.2:latest');

  const response = await fetch('http://localhost:8000/process-and-compare', {
    method: 'POST',
    body: formData
  });

  const result = await response.json();

  // Everything is done! Display results
  console.log('OCR Results:', result.ocr_results);
  console.log('Recommended:', result.comparison.recommended_document);
  console.log('Summary:', result.summary);

  return result;
}

// Usage
const params = ["Premium", "Coverage", "Age limit"];
const result = await oneStepWorkflow(pdfFile1, pdfFile2, params);
```

---

## React Integration Examples

### Two-Step Workflow (React)

```jsx
import { useState } from 'react';

function PolicyComparison() {
  const [ocrResults, setOcrResults] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleUploadAndProcess = async (file1, file2) => {
    setLoading(true);

    const formData = new FormData();
    formData.append('files', file1);
    formData.append('files', file2);

    const response = await fetch('http://localhost:8000/process', {
      method: 'POST',
      body: formData
    });

    const results = await response.json();
    setOcrResults(results);
    setLoading(false);

    return results;
  };

  const handleCompare = async (params) => {
    if (!ocrResults || ocrResults.length < 2) return;

    setLoading(true);

    const response = await fetch('http://localhost:8000/compare-policies', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        document1: ocrResults[0].output_file_path,
        document2: ocrResults[1].output_file_path,
        parameters: params,
        model_name: 'llama3.2:latest'
      })
    });

    const result = await response.json();
    setComparison(result);
    setLoading(false);
  };

  return (
    <div>
      {/* Your UI here */}
      {ocrResults && (
        <div>
          <h3>OCR Results</h3>
          {ocrResults.map((r, i) => (
            <div key={i}>{r.filename} - {r.status}</div>
          ))}
          <button onClick={() => handleCompare(['Premium', 'Coverage'])}>
            Compare Policies
          </button>
        </div>
      )}
      {comparison && (
        <div>
          <h3>Recommendation</h3>
          <p>{comparison.comparison.overall_reasoning}</p>
        </div>
      )}
    </div>
  );
}
```

### One-Step Workflow (React)

```jsx
import { useState } from 'react';

function QuickComparison() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleProcessAndCompare = async (file1, file2, parameters) => {
    setLoading(true);

    const formData = new FormData();
    formData.append('files', file1);
    formData.append('files', file2);
    formData.append('parameters', JSON.stringify(parameters));
    formData.append('model_name', 'llama3.2:latest');

    const response = await fetch('http://localhost:8000/process-and-compare', {
      method: 'POST',
      body: formData
    });

    const data = await response.json();
    setResult(data);
    setLoading(false);
  };

  return (
    <div>
      {/* Single button to do everything */}
      <button onClick={() => handleProcessAndCompare(
        file1,
        file2,
        ['Premium', 'Coverage', 'Age limit']
      )}>
        Upload and Compare
      </button>

      {loading && <div>Processing... (30-90 seconds)</div>}

      {result && (
        <div>
          <h3>OCR Processing</h3>
          {result.ocr_results.map((r, i) => (
            <div key={i}>
              {r.filename}: {r.successful_pages} pages processed in {r.total_time.toFixed(1)}s
            </div>
          ))}

          <h3>Recommendation</h3>
          <h4>Best Policy: {result.comparison.recommended_document}</h4>
          <p>{result.comparison.overall_reasoning}</p>

          <h4>Key Advantages:</h4>
          <ul>
            {result.comparison.key_advantages.map((adv, i) => (
              <li key={i}>{adv}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
```

---

## Performance Considerations

### Two-Step Workflow
- **Total Time:** OCR time + Comparison time
- **Flexibility:** Can process files anytime, compare later
- **API Calls:** 2 calls
- **Best for:** Large applications with file management

### One-Step Workflow
- **Total Time:** OCR time + Comparison time (same total, but single request)
- **Simplicity:** Everything in one call
- **API Calls:** 1 call
- **Best for:** Simple comparison tools, quick demos

### Expected Processing Times

| Operation | Time |
|-----------|------|
| OCR (per page) | 2-5 seconds |
| Comparison (3 params) | 20-30 seconds |
| Comparison (10 params) | 60-90 seconds |

**Example:** 2 PDFs (5 pages each) + 5 parameters
- OCR: ~50 seconds (2 × 5 pages × 5 sec/page)
- Comparison: ~45 seconds
- **Total: ~95 seconds**

---

## Error Handling

### Two-Step Workflow
```javascript
try {
  // Step 1
  const ocrResults = await uploadAndProcessPDFs(file1, file2);

  if (ocrResults.some(r => r.status !== 'success')) {
    throw new Error('OCR processing failed');
  }

  // Step 2
  const comparison = await comparePolicies(
    ocrResults[0].output_file_path,
    ocrResults[1].output_file_path,
    parameters
  );

  if (!comparison.success) {
    throw new Error(comparison.error);
  }

  return comparison;

} catch (error) {
  console.error('Comparison failed:', error.message);
  // Show error to user
}
```

### One-Step Workflow
```javascript
try {
  const result = await oneStepWorkflow(file1, file2, parameters);

  if (!result.success) {
    throw new Error('Processing failed');
  }

  // Check OCR results
  const ocrFailed = result.ocr_results.filter(r => r.status !== 'success');
  if (ocrFailed.length > 0) {
    throw new Error(`OCR failed for: ${ocrFailed.map(r => r.filename).join(', ')}`);
  }

  return result;

} catch (error) {
  console.error('Process and compare failed:', error.message);
  // Show error to user
}
```

---

## Timeout Configuration

Both workflows require longer timeouts due to OCR and LLM processing:

```javascript
// Fetch API with timeout
const controller = new AbortController();
const timeout = setTimeout(() => controller.abort(), 180000); // 3 minutes

try {
  const response = await fetch(url, {
    method: 'POST',
    body: formData,
    signal: controller.signal
  });
  clearTimeout(timeout);
  return await response.json();
} catch (error) {
  if (error.name === 'AbortError') {
    console.error('Request timed out');
  }
}
```

```javascript
// Axios with timeout
const response = await axios.post(url, formData, {
  timeout: 180000  // 3 minutes
});
```

---

## Testing

### Test Two-Step Workflow
```bash
# Step 1: Process PDFs
curl -X POST "http://localhost:8000/process" \
  -F "files=@policy1.pdf" \
  -F "files=@policy2.pdf"

# Step 2: Compare (use output_file_path from step 1)
curl -X POST "http://localhost:8000/compare-policies" \
  -H "Content-Type: application/json" \
  -d '{
    "document1": "ocr_outputs/OCR_policy1_20231215_143022.txt",
    "document2": "ocr_outputs/OCR_policy2_20231215_143035.txt",
    "parameters": ["Premium", "Coverage"]
  }'
```

### Test One-Step Workflow
```bash
curl -X POST "http://localhost:8000/process-and-compare" \
  -F "files=@policy1.pdf" \
  -F "files=@policy2.pdf" \
  -F 'parameters=["Premium", "Coverage", "Age limit"]'
```

### Test Scripts
```bash
# Two-step workflow (existing test)
python3 test_comparison.py

# One-step workflow (new test)
python3 test_process_and_compare.py policy1.pdf policy2.pdf
```

---

## Which Workflow Should You Use?

### Use Two-Step Workflow if:
- ✅ You need to review OCR results before comparing
- ✅ You want to compare the same files with different parameters
- ✅ You're building a document management system
- ✅ Users might upload files at different times
- ✅ You want more control over the process

### Use One-Step Workflow if:
- ✅ You want simplicity and convenience
- ✅ Users always compare immediately after upload
- ✅ You're building a simple comparison tool
- ✅ You want to minimize API calls
- ✅ You don't need to review OCR before comparing

---

## Summary

**Two-Step Workflow:**
```
Upload PDFs → /process → Get file paths → /compare-policies → Get recommendation
```

**One-Step Workflow:**
```
Upload PDFs + parameters → /process-and-compare → Get everything
```

Both workflows provide the same functionality. Choose based on your application's needs!

---

## Support

- **API Documentation:** `http://localhost:8000/docs`
- **Test Scripts:** `test_comparison.py`, `test_process_and_compare.py`
- **More Examples:** See `API_INTEGRATION_GUIDE.md`
