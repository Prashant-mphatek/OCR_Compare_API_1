# PDF OCR API

A FastAPI-based REST API for processing PDF documents with OCR using the Mistral AI model via Ollama.

## Features

- Upload one or multiple PDF files
- Process PDFs with AI-powered OCR using ministral-3:14b model
- Parallel processing for faster results
- List all processed OCR files
- Download OCR output files
- Delete processed files
- Beautiful web interface for easy interaction
- Health check endpoint for monitoring

## Project Structure

```
.
├── api.py                  # FastAPI application
├── pdf_ocr_ministral.py    # OCR processing module (used by API and standalone)
├── frontend.html           # Web interface
├── requirements.txt        # Python dependencies
├── uploads/               # Uploaded PDF files (created automatically)
└── ocr_outputs/           # OCR output text files (created automatically)
```

## Prerequisites

1. **Python 3.8+**
2. **Ollama** installed and running
3. **ministral-3:14b model** installed in Ollama

### Install Ollama and Model

```bash
# Install Ollama (visit https://ollama.ai for installation instructions)

# Pull the ministral-3 model
ollama pull ministral-3:14b

# Verify it's running
ollama list
```

## Installation

1. Clone or download this project

2. Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Start the API Server

```bash
python api.py
```

The API will start on `http://localhost:8000`

### Open the Web Interface

Open `frontend.html` in your web browser:

```bash
# On Linux/Mac
open frontend.html

# On Windows
start frontend.html
```

### Using the Web Interface

1. Click "Choose PDF Files" to select one or more PDFs
2. Click "Process PDFs" to start OCR processing
3. View processing status and results
4. Download or delete OCR output files from the list below

## For Frontend Developers

If you're integrating this API with your frontend application, we provide comprehensive documentation and examples:

### Quick Start Integration

```javascript
// Basic example: Upload and process PDFs
async function uploadPDFs(files) {
  const formData = new FormData();
  files.forEach(file => formData.append('files', file));

  const response = await fetch('http://localhost:8000/process', {
    method: 'POST',
    body: formData
  });

  const results = await response.json();

  // Download OCR text
  for (const result of results) {
    if (result.status === 'success') {
      const textResponse = await fetch(
        `http://localhost:8000/download/${result.output_file}`
      );
      const ocrText = await textResponse.text();
      console.log('OCR Text:', ocrText);
    }
  }
}
```

### Resources for Integration

1. **[API Integration Guide](API_INTEGRATION_GUIDE.md)** - Complete API documentation
   - Endpoint details with request/response formats
   - Authentication and CORS information
   - Error handling guide
   - Best practices

2. **[Frontend Examples](frontend_examples.js)** - Ready-to-use code examples
   - Vanilla JavaScript (Fetch API)
   - React hooks example
   - Axios implementation
   - jQuery example
   - Complete HTML + JS example

3. **[Postman Collection](OCR_API.postman_collection.json)** - API testing
   - Import into Postman for instant testing
   - Pre-configured requests with example responses
   - Easy endpoint exploration

### Key Integration Points

**Base URL:** `http://localhost:8000` (update for production)

**Main Endpoint:** `POST /process`
- Upload PDF files (multipart/form-data)
- Receives array of results with OCR filenames
- Download extracted text using `/download/{filename}`

**CORS:** Enabled for all origins (configure for production)

**Example Response:**
```json
[
  {
    "filename": "document.pdf",
    "status": "success",
    "total_pages": 5,
    "successful_pages": 5,
    "total_time": 23.45,
    "output_file": "OCR_document_20231215_143022.txt"
  }
]
```

### Interactive Documentation

Once the API is running, visit:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

## API Endpoints

### Health Check
```
GET /health
```
Check if API and Ollama are running.

### Upload Files
```
POST /upload
Content-Type: multipart/form-data

files: [PDF files]
```
Upload PDF files without processing.

### Process PDFs
```
POST /process
Content-Type: multipart/form-data

files: [PDF files]
model_name: ministral-3:14b (optional)
dpi: 150 (optional)
max_workers: 4 (optional)
```
Upload and process PDF files with OCR.

**Response:**
```json
[
  {
    "filename": "document.pdf",
    "status": "success",
    "message": "OCR completed successfully",
    "total_pages": 5,
    "successful_pages": 5,
    "total_time": 23.45,
    "output_file": "OCR_document_20231215_143022.txt",
    "output_file_path": "ocr_outputs/OCR_document_20231215_143022.txt"
  }
]
```

### List OCR Files
```
GET /files
```
Get list of all processed OCR files.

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

### Download File
```
GET /download/{filename}
```
Download an OCR output file.

### Delete File
```
DELETE /files/{filename}
```
Delete an OCR output file.

### Compare Policies (NEW!)
```
POST /compare-policies
Content-Type: application/json
```

Compare two insurance policy documents using LLM analysis and get intelligent recommendations.

**Request Body:**
```json
{
  "document1": "OCR_file1.txt",
  "document2": "OCR_file2.txt",
  "parameters": [
    "Premium",
    "Coverage amount",
    "Maximum coverage age",
    "Accidental cover",
    "Premium waiver on disability"
  ],
  "model_name": "llama3.2:latest"
}
```

**Response:**
```json
{
  "success": true,
  "document1": {
    "filename": "OCR_file1.txt",
    "extracted_data": {...}
  },
  "document2": {
    "filename": "OCR_file2.txt",
    "extracted_data": {...}
  },
  "comparison": {
    "recommended_document": "document1",
    "confidence": "high",
    "overall_reasoning": "Document 1 offers better value...",
    "detailed_analysis": {...},
    "key_advantages": ["Higher coverage", "Lower premium"],
    "considerations": ["Age limit is lower"]
  },
  "summary": "Formatted recommendation summary",
  "parameters_analyzed": [...]
}
```

**Example Usage:**
```bash
curl -X POST "http://localhost:8000/compare-policies" \
  -H "Content-Type: application/json" \
  -d '{
    "document1": "policy1.txt",
    "document2": "policy2.txt",
    "parameters": ["Premium", "Coverage", "Age limit"]
  }'
```

**Requirements:**
- Llama 3.2 model installed: `ollama pull llama3.2`
- OCR documents must exist in `ocr_outputs/` directory

**Test the comparison:**
```bash
python3 test_comparison.py
```

### Process and Compare (One-Step Workflow)
```
POST /process-and-compare
Content-Type: multipart/form-data
```

**NEW!** Upload 2 PDFs, process with OCR, and compare them in a single API call.

**Request:**
```
files: [Exactly 2 PDF files]
parameters: '["Premium", "Coverage", "Age limit"]' (JSON string array)
model_name: llama3.2:latest (optional)
dpi: 150 (optional)
max_workers: 4 (optional)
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
    "overall_reasoning": "Document 1 offers better value...",
    "detailed_analysis": {...},
    "key_advantages": ["Lower premium", "Higher coverage"],
    "considerations": ["Age limit is lower"]
  },
  "summary": "Formatted recommendation summary",
  "parameters_analyzed": ["Premium", "Coverage", "Age limit"],
  "documents_compared": {
    "document1": {
      "pdf_name": "policy1.pdf",
      "ocr_file": "OCR_policy1_20231215_143022.txt",
      "ocr_file_path": "ocr_outputs/OCR_policy1_20231215_143022.txt",
      "extracted_data": {...}
    },
    "document2": {
      "pdf_name": "policy2.pdf",
      "ocr_file": "OCR_policy2_20231215_143035.txt",
      "ocr_file_path": "ocr_outputs/OCR_policy2_20231215_143035.txt",
      "extracted_data": {...}
    }
  }
}
```

**Example Usage:**
```bash
curl -X POST "http://localhost:8000/process-and-compare" \
  -F "files=@policy1.pdf" \
  -F "files=@policy2.pdf" \
  -F 'parameters=["Premium", "Coverage", "Age limit"]'
```

**Advantages:**
- ✅ Single API call for both OCR and comparison
- ✅ Automatic file path management
- ✅ Returns both OCR results and comparison
- ✅ Perfect for frontend integration

## Workflow Options

### Option 1: Two-Step Workflow (More Control)
1. **Upload PDFs** → `POST /process` → Get OCR file paths
2. **Compare policies** → `POST /compare-policies` with file paths + parameters

**Use when:** You want to process files separately, or compare previously processed files.

### Option 2: One-Step Workflow (Convenience)
1. **Upload and compare** → `POST /process-and-compare` with PDFs + parameters → Get everything

**Use when:** You want to upload new PDFs and compare them immediately.

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Using the Standalone Script

The `pdf_ocr_ministral.py` module serves dual purposes:
1. **API usage**: The API imports `process_pdf()` and `check_ollama()` functions from this module
2. **Standalone usage**: You can run it directly as a script for batch processing

To use as a standalone script:

```bash
python pdf_ocr_ministral.py
```

Edit the `pdf_files` list in the `main()` function to specify which PDFs to process.

**Note**: Both the API and standalone script use the same OCR processing logic, ensuring consistent results.

## Deployment on AWS Ubuntu

If you've deployed this API on AWS Ubuntu server, see the comprehensive deployment guide.

### Quick Start on AWS

```bash
# 1. Navigate to repository
cd /path/to/repository

# 2. Install dependencies
pip3 install -r requirements.txt

# 3. Verify Ollama is running
ollama list

# 4. Start the API
python3 api.py
```

The API will start on `http://0.0.0.0:8000`

### Testing on AWS

**Test locally on server:**
```bash
curl http://localhost:8000/health
```

**Test from external machine:**
```bash
# Replace with your AWS public IP
curl http://YOUR-AWS-IP:8000/health
```

**Run automated tests:**
```bash
python3 test_api.py
```

### Important AWS Configuration

1. **Security Group**: Open port 8000 in EC2 Security Group
2. **Firewall**: Allow port 8000 with `sudo ufw allow 8000/tcp`
3. **Host Binding**: API binds to `0.0.0.0` (accepts external connections)

### Production Deployment

Run as systemd service:

```bash
sudo nano /etc/systemd/system/pdf-ocr-api.service
```

See **[AWS Deployment Guide](AWS_DEPLOYMENT_GUIDE.md)** for:
- Complete installation instructions
- Testing procedures with curl and Python
- Production deployment with systemd
- AWS Security Group configuration
- Troubleshooting common issues
- Performance tuning

## Configuration

### API Settings

Edit `api.py` to change:
- `UPLOAD_DIR`: Directory for uploaded PDFs (default: "uploads")
- `OUTPUT_DIR`: Directory for OCR outputs (default: "ocr_outputs")

### OCR Settings

When calling `/process` endpoint, you can configure:
- `model_name`: OCR model (default: "ministral-3:14b")
- `dpi`: PDF to image DPI (default: 150)
- `max_workers`: Parallel processing threads (default: 4)

## Example with cURL

### Process a PDF
```bash
curl -X POST "http://localhost:8000/process" \
  -F "files=@document.pdf" \
  -F "dpi=150" \
  -F "max_workers=4"
```

### List files
```bash
curl "http://localhost:8000/files"
```

### Download file
```bash
curl "http://localhost:8000/download/OCR_document_20231215_143022.txt" \
  -o output.txt
```

## Troubleshooting

### Ollama Not Running
If you get an Ollama error:
1. Make sure Ollama is installed and running
2. Verify the model is installed: `ollama list`
3. Check the health endpoint: `http://localhost:8000/health`

### Port Already in Use
If port 8000 is already in use, modify `api.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # Change port
```

### Permission Errors
Make sure the application has write permissions for:
- `uploads/` directory
- `ocr_outputs/` directory

## Performance

- Processing time depends on:
  - Number of pages
  - PDF complexity
  - Available CPU/GPU resources
  - Number of parallel workers

- Typical processing time: 2-5 seconds per page
- Parallel processing provides ~4x speedup with 4 workers

## License

This project uses the Mistral AI model via Ollama for OCR processing.
