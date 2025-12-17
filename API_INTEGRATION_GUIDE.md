# PDF OCR API - Frontend Integration Guide

Complete guide for frontend developers to integrate with the PDF OCR API.

## Table of Contents
- [Quick Start](#quick-start)
- [API Overview](#api-overview)
- [Authentication](#authentication)
- [Endpoints](#endpoints)
- [Integration Examples](#integration-examples)
- [Error Handling](#error-handling)
- [CORS Configuration](#cors-configuration)

---

## Quick Start

### 1. Base URL
```
http://localhost:8000
```

**Production**: Replace with your production API URL

### 2. Minimal Example
```javascript
// Upload and process a PDF
const formData = new FormData();
formData.append('files', pdfFile); // File object from input

const response = await fetch('http://localhost:8000/process', {
  method: 'POST',
  body: formData
});

const results = await response.json();
console.log(results); // Array of OCR results
```

---

## API Overview

The PDF OCR API provides endpoints to:
- Upload and process PDF documents with OCR
- List all processed OCR output files
- Download OCR text results
- Check API health status

**Key Features:**
- Multiple file upload support
- Parallel OCR processing
- AI-powered text extraction using Mistral model
- RESTful JSON responses

---

## Authentication

**Current Status:** No authentication required

The API currently does not require authentication. All endpoints are publicly accessible.

**For Production:** Consider implementing:
- API keys
- JWT tokens
- OAuth 2.0

---

## Endpoints

### 1. Health Check

Check if API and OCR service are running.

**Endpoint:**
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "ollama": {
    "status": "running",
    "message": "Ollama is running"
  }
}
```

**Status Codes:**
- `200`: API is healthy
- `503`: Service unavailable

---

### 2. Process PDFs

Upload and process one or more PDF files with OCR.

**Endpoint:**
```
POST /process
```

**Content-Type:**
```
multipart/form-data
```

**Request Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| files | File[] | Yes | - | PDF files to process (one or more) |
| model_name | string | No | "ministral-3:14b" | OCR model to use |
| dpi | integer | No | 150 | DPI for PDF to image conversion |
| max_workers | integer | No | 4 | Number of parallel workers |

**Example Request (JavaScript):**
```javascript
const formData = new FormData();

// Single file
formData.append('files', file1);

// Multiple files
formData.append('files', file2);
formData.append('files', file3);

// Optional parameters
formData.append('dpi', '150');
formData.append('max_workers', '4');

const response = await fetch('http://localhost:8000/process', {
  method: 'POST',
  body: formData
});

const results = await response.json();
```

**Success Response (200):**
```json
[
  {
    "filename": "document.pdf",
    "status": "success",
    "message": "OCR completed successfully",
    "total_pages": 5,
    "successful_pages": 5,
    "total_time": 23.45,
    "output_file": "OCR_document_20231215_143022.txt"
  }
]
```

**Error Response (400/500):**
```json
[
  {
    "filename": "document.pdf",
    "status": "error",
    "message": "Error converting PDF: Invalid PDF format",
    "total_pages": 0,
    "successful_pages": 0,
    "total_time": 0,
    "output_file": null
  }
]
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| filename | string | Original PDF filename |
| status | string | "success" or "error" |
| message | string | Status message |
| total_pages | integer | Total pages in PDF |
| successful_pages | integer | Pages successfully processed |
| total_time | float | Processing time in seconds |
| output_file | string | OCR output filename (null if error) |

---

### 3. List OCR Files

Get list of all processed OCR output files.

**Endpoint:**
```
GET /files
```

**Response:**
```json
[
  {
    "filename": "OCR_document_20231215_143022.txt",
    "size": 12345,
    "created_at": "2023-12-15T14:30:22",
    "pdf_name": "document.pdf"
  }
]
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| filename | string | OCR output filename |
| size | integer | File size in bytes |
| created_at | string | ISO 8601 timestamp |
| pdf_name | string | Original PDF filename |

---

### 4. Download OCR File

Download the OCR text output file.

**Endpoint:**
```
GET /download/{filename}
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| filename | string | Yes | OCR output filename from /process response |

**Example:**
```
GET /download/OCR_document_20231215_143022.txt
```

**Response:**
- Content-Type: `text/plain`
- Body: OCR extracted text

**Example Request:**
```javascript
const filename = 'OCR_document_20231215_143022.txt';
const response = await fetch(`http://localhost:8000/download/${filename}`);
const ocrText = await response.text();
console.log(ocrText);
```

**Status Codes:**
- `200`: Success
- `404`: File not found

---

### 5. Delete OCR File

Delete a processed OCR output file.

**Endpoint:**
```
DELETE /files/{filename}
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| filename | string | Yes | OCR output filename to delete |

**Example:**
```javascript
const filename = 'OCR_document_20231215_143022.txt';
await fetch(`http://localhost:8000/files/${filename}`, {
  method: 'DELETE'
});
```

**Response:**
```json
{
  "message": "File OCR_document_20231215_143022.txt deleted successfully"
}
```

---

## Integration Examples

### Vanilla JavaScript (Fetch API)

```javascript
async function uploadAndProcessPDF(fileInput) {
  try {
    // Get files from input element
    const files = fileInput.files;

    if (files.length === 0) {
      alert('Please select files');
      return;
    }

    // Create form data
    const formData = new FormData();
    for (let file of files) {
      formData.append('files', file);
    }

    // Show loading state
    console.log('Processing...');

    // Upload and process
    const response = await fetch('http://localhost:8000/process', {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const results = await response.json();

    // Handle results
    results.forEach(result => {
      if (result.status === 'success') {
        console.log(`✓ ${result.filename}: Processed ${result.successful_pages} pages`);

        // Download OCR text
        downloadOCRText(result.output_file);
      } else {
        console.error(`✗ ${result.filename}: ${result.message}`);
      }
    });

  } catch (error) {
    console.error('Error:', error);
    alert('Failed to process PDFs');
  }
}

async function downloadOCRText(filename) {
  const response = await fetch(`http://localhost:8000/download/${filename}`);
  const text = await response.text();

  // Display or use the OCR text
  console.log('OCR Text:', text);
  document.getElementById('ocr-output').textContent = text;
}
```

### Using with HTML Form

```html
<!DOCTYPE html>
<html>
<head>
  <title>PDF OCR</title>
</head>
<body>
  <h1>PDF OCR Processor</h1>

  <input type="file" id="pdfInput" accept=".pdf" multiple>
  <button onclick="processPDFs()">Process PDFs</button>

  <div id="status"></div>
  <pre id="ocr-output"></pre>

  <script>
    async function processPDFs() {
      const fileInput = document.getElementById('pdfInput');
      const statusDiv = document.getElementById('status');
      const outputDiv = document.getElementById('ocr-output');

      const formData = new FormData();
      for (let file of fileInput.files) {
        formData.append('files', file);
      }

      statusDiv.textContent = 'Processing...';

      try {
        const response = await fetch('http://localhost:8000/process', {
          method: 'POST',
          body: formData
        });

        const results = await response.json();

        for (let result of results) {
          if (result.status === 'success') {
            statusDiv.textContent = `✓ Processed: ${result.filename}`;

            // Download and display OCR text
            const textResponse = await fetch(
              `http://localhost:8000/download/${result.output_file}`
            );
            const ocrText = await textResponse.text();
            outputDiv.textContent = ocrText;
          } else {
            statusDiv.textContent = `✗ Error: ${result.message}`;
          }
        }
      } catch (error) {
        statusDiv.textContent = `✗ Error: ${error.message}`;
      }
    }
  </script>
</body>
</html>
```

### React Example

```jsx
import React, { useState } from 'react';

function PDFOCRUploader() {
  const [files, setFiles] = useState([]);
  const [processing, setProcessing] = useState(false);
  const [results, setResults] = useState([]);
  const [ocrText, setOcrText] = useState('');

  const handleFileChange = (e) => {
    setFiles(Array.from(e.target.files));
  };

  const processFiles = async () => {
    if (files.length === 0) {
      alert('Please select files');
      return;
    }

    setProcessing(true);
    setResults([]);
    setOcrText('');

    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('files', file);
      });

      const response = await fetch('http://localhost:8000/process', {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setResults(data);

      // Download OCR text for first successful result
      const successResult = data.find(r => r.status === 'success');
      if (successResult) {
        const textResponse = await fetch(
          `http://localhost:8000/download/${successResult.output_file}`
        );
        const text = await textResponse.text();
        setOcrText(text);
      }

    } catch (error) {
      console.error('Error:', error);
      alert('Failed to process PDFs');
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div>
      <h1>PDF OCR Processor</h1>

      <input
        type="file"
        accept=".pdf"
        multiple
        onChange={handleFileChange}
        disabled={processing}
      />

      <button onClick={processFiles} disabled={processing}>
        {processing ? 'Processing...' : 'Process PDFs'}
      </button>

      {results.length > 0 && (
        <div>
          <h2>Results</h2>
          {results.map((result, index) => (
            <div key={index} style={{
              padding: '10px',
              margin: '10px 0',
              background: result.status === 'success' ? '#d4edda' : '#f8d7da'
            }}>
              <strong>{result.filename}</strong>: {result.message}
              {result.status === 'success' && (
                <div>
                  Pages: {result.successful_pages}/{result.total_pages} |
                  Time: {result.total_time.toFixed(1)}s
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {ocrText && (
        <div>
          <h2>OCR Text Output</h2>
          <pre style={{
            background: '#f5f5f5',
            padding: '20px',
            whiteSpace: 'pre-wrap'
          }}>
            {ocrText}
          </pre>
        </div>
      )}
    </div>
  );
}

export default PDFOCRUploader;
```

### Axios Example

```javascript
import axios from 'axios';

async function uploadPDFWithAxios(files) {
  try {
    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });

    // Upload and process
    const response = await axios.post(
      'http://localhost:8000/process',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data'
        },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          console.log(`Upload: ${percentCompleted}%`);
        }
      }
    );

    const results = response.data;

    // Download OCR text
    for (let result of results) {
      if (result.status === 'success') {
        const textResponse = await axios.get(
          `http://localhost:8000/download/${result.output_file}`,
          { responseType: 'text' }
        );

        console.log('OCR Text:', textResponse.data);
      }
    }

    return results;

  } catch (error) {
    if (error.response) {
      console.error('Server error:', error.response.status);
      console.error('Error data:', error.response.data);
    } else if (error.request) {
      console.error('No response from server');
    } else {
      console.error('Error:', error.message);
    }
    throw error;
  }
}
```

---

## Error Handling

### Common Error Scenarios

#### 1. Invalid File Type
```json
{
  "filename": "document.txt",
  "status": "error",
  "message": "Not a PDF file"
}
```

#### 2. PDF Processing Error
```json
{
  "filename": "corrupted.pdf",
  "status": "error",
  "message": "Error converting PDF: Unable to read PDF file"
}
```

#### 3. OCR Service Unavailable
**HTTP 503**
```json
{
  "detail": "Ollama error: Connection refused"
}
```

#### 4. File Not Found
**HTTP 404**
```json
{
  "detail": "File not found"
}
```

### Error Handling Best Practices

```javascript
async function robustPDFUpload(files) {
  try {
    // Validate files before upload
    for (let file of files) {
      if (!file.name.endsWith('.pdf')) {
        throw new Error(`${file.name} is not a PDF file`);
      }
      if (file.size > 50 * 1024 * 1024) { // 50MB limit
        throw new Error(`${file.name} is too large (max 50MB)`);
      }
    }

    // Check API health first
    const healthResponse = await fetch('http://localhost:8000/health');
    const health = await healthResponse.json();

    if (health.status !== 'healthy') {
      throw new Error('OCR service is not available');
    }

    // Process files
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));

    const response = await fetch('http://localhost:8000/process', {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error(`Server error: ${response.status}`);
    }

    const results = await response.json();

    // Handle partial failures
    const successful = results.filter(r => r.status === 'success');
    const failed = results.filter(r => r.status === 'error');

    if (failed.length > 0) {
      console.warn(`${failed.length} files failed to process:`, failed);
    }

    return { successful, failed };

  } catch (error) {
    console.error('Upload failed:', error);
    throw error;
  }
}
```

---

## CORS Configuration

### Current Settings

The API currently allows requests from **any origin** (`*`).

```python
# In api.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # All origins allowed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Frontend Implications

- ✅ You can call the API from any domain
- ✅ No CORS errors in development
- ✅ Works with `localhost`, `127.0.0.1`, and any other domain

### Production Considerations

For production, restrict to specific domains:

```python
allow_origins=[
    "https://yourdomain.com",
    "https://www.yourdomain.com"
]
```

---

## Complete Integration Flow

### Step-by-Step Process

1. **User selects PDF files** from file input
2. **Frontend creates FormData** and appends files
3. **POST to /process endpoint** with files
4. **API processes PDFs** with OCR (may take 10-30 seconds per page)
5. **API returns results** with `output_file` references
6. **Frontend receives results** and displays status
7. **Frontend fetches OCR text** using `/download/{filename}`
8. **Display OCR text** to user

### Timeline Expectations

- **Upload**: ~1-2 seconds per MB
- **OCR Processing**: ~2-5 seconds per page
- **Download**: ~1 second

**Example**: A 10-page PDF might take 20-50 seconds to process

### User Experience Tips

1. **Show progress indicators** during processing
2. **Display page counts** as feedback
3. **Handle timeouts** for large files
4. **Provide cancel option** for long operations
5. **Cache results** to avoid reprocessing

---

## Testing the API

### Quick Test with cURL

```bash
# Health check
curl http://localhost:8000/health

# Upload and process
curl -X POST "http://localhost:8000/process" \
  -F "files=@document.pdf"

# List files
curl http://localhost:8000/files

# Download OCR text
curl "http://localhost:8000/download/OCR_document_20231215_143022.txt"
```

### Using Browser Console

```javascript
// Test from browser console
async function testAPI() {
  const health = await fetch('http://localhost:8000/health').then(r => r.json());
  console.log('Health:', health);

  const files = await fetch('http://localhost:8000/files').then(r => r.json());
  console.log('Files:', files);
}

testAPI();
```

---

## Support and Resources

- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)
- **Example Frontend**: See `frontend.html` in project directory
- **Code Examples**: See `frontend_examples.js` in project directory

---

## FAQ

**Q: Can I upload multiple PDFs at once?**
A: Yes, the `/process` endpoint accepts multiple files in a single request.

**Q: What's the maximum file size?**
A: No hard limit currently, but large files (>50MB) may timeout. Recommended max: 20MB per file.

**Q: How long does OCR processing take?**
A: Approximately 2-5 seconds per page, depending on complexity and system resources.

**Q: Can I track processing progress?**
A: Not currently. The request blocks until processing completes. Consider implementing websockets for real-time progress.

**Q: What OCR languages are supported?**
A: The Mistral model supports multiple languages. Test with your specific use case.

**Q: Can I use this in production?**
A: Yes, but add authentication, restrict CORS origins, and implement rate limiting.

---

## Changelog

**v1.0.0** - Initial release
- Upload and process PDFs
- List and download OCR results
- Health check endpoint
- Full CORS support
