#!/usr/bin/env python3
"""
FastAPI application for PDF OCR processing
"""

import os
import shutil
from pathlib import Path
from typing import List
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from pdf_ocr_ministral import process_pdf, check_ollama
from policy_comparer import PolicyComparer, check_llama_availability


# Initialize FastAPI app
app = FastAPI(
    title="PDF OCR API",
    description="API for processing PDF documents with OCR using Mistral model",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories for uploads and outputs
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("ocr_outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# Models
class OCRStatus(BaseModel):
    filename: str
    status: str
    message: str
    total_pages: int = 0
    successful_pages: int = 0
    total_time: float = 0
    output_file: str = None
    output_file_path: str = None  # Full path relative to project root (e.g., "ocr_outputs/OCR_file.txt")


class OCRFileInfo(BaseModel):
    filename: str
    size: int
    created_at: str
    pdf_name: str


class ComparisonRequest(BaseModel):
    document1: str
    document2: str
    parameters: List[str]
    model_name: str = "llama3.2:latest"


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "PDF OCR API with Policy Comparison",
        "version": "2.0.0",
        "endpoints": {
            "health": "/health",
            "upload": "/upload",
            "process": "/process",
            "files": "/files",
            "download": "/download/{filename}",
            "compare_policies": "/compare-policies",
            "process_and_compare": "/process-and-compare (NEW - one-step workflow)"
        },
        "workflows": {
            "two_step": "1. POST /process (upload PDFs) → 2. POST /compare-policies (compare OCR files)",
            "one_step": "POST /process-and-compare (upload PDFs + parameters, get comparison immediately)"
        }
    }


@app.get("/health")
async def health_check():
    """Check API and Ollama health"""
    ollama_ok, ollama_msg = check_ollama()

    return {
        "status": "healthy" if ollama_ok else "degraded",
        "ollama": {
            "status": "running" if ollama_ok else "error",
            "message": ollama_msg
        }
    }


@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    Upload one or more PDF files
    """
    uploaded_files = []

    for file in files:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} is not a PDF"
            )

        # Save uploaded file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        uploaded_files.append({
            "filename": file.filename,
            "path": str(file_path),
            "size": os.path.getsize(file_path)
        })

    return {
        "message": f"Successfully uploaded {len(uploaded_files)} file(s)",
        "files": uploaded_files
    }


@app.post("/process", response_model=List[OCRStatus])
async def process_pdfs(
    files: List[UploadFile] = File(...),
    model_name: str = "ministral-3:14b",
    dpi: int = 150,
    max_workers: int = 4
):
    """
    Upload and process PDF files with OCR
    Returns OCR results for all files
    """

    # Check Ollama first
    ollama_ok, ollama_msg = check_ollama()
    if not ollama_ok:
        raise HTTPException(status_code=503, detail=ollama_msg)

    results = []

    for file in files:
        if not file.filename.endswith('.pdf'):
            results.append(OCRStatus(
                filename=file.filename,
                status="error",
                message="Not a PDF file"
            ))
            continue

        try:
            # Save uploaded file
            pdf_path = UPLOAD_DIR / file.filename
            with open(pdf_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Generate output filename
            output_filename = f"OCR_{Path(file.filename).stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            output_path = OUTPUT_DIR / output_filename

            # Process PDF
            result = process_pdf(
                str(pdf_path),
                str(output_path),
                model_name=model_name,
                dpi=dpi,
                max_workers=max_workers
            )

            results.append(OCRStatus(
                filename=file.filename,
                status="success",
                message="OCR completed successfully",
                total_pages=result["total_pages"],
                successful_pages=result["successful_pages"],
                total_time=result["total_time"],
                output_file=output_filename,
                output_file_path=f"ocr_outputs/{output_filename}"
            ))

        except Exception as e:
            results.append(OCRStatus(
                filename=file.filename,
                status="error",
                message=str(e)
            ))

    return results


@app.get("/files", response_model=List[OCRFileInfo])
async def list_ocr_files():
    """
    List all OCR output files
    """
    files = []

    for file_path in OUTPUT_DIR.glob("*.txt"):
        stat = file_path.stat()

        # Extract original PDF name from filename
        filename = file_path.name
        if filename.startswith("OCR_"):
            pdf_name = filename[4:].rsplit('_', 2)[0] + ".pdf"
        else:
            pdf_name = "Unknown"

        files.append(OCRFileInfo(
            filename=filename,
            size=stat.st_size,
            created_at=datetime.fromtimestamp(stat.st_mtime).isoformat(),
            pdf_name=pdf_name
        ))

    # Sort by creation time (newest first)
    files.sort(key=lambda x: x.created_at, reverse=True)

    return files


@app.get("/download/{filename}")
async def download_file(filename: str):
    """
    Download an OCR output file
    """
    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="text/plain"
    )


@app.delete("/files/{filename}")
async def delete_file(filename: str):
    """
    Delete an OCR output file
    """
    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    try:
        file_path.unlink()
        return {"message": f"File {filename} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/compare-policies")
async def compare_policies(request: ComparisonRequest):
    """
    Compare two insurance policy documents using LLM analysis

    Returns detailed comparison with recommendation and reasoning
    """

    # Check if Llama model is available
    if not check_llama_availability(request.model_name):
        raise HTTPException(
            status_code=503,
            detail=f"LLM model '{request.model_name}' not available. Please install it with: ollama pull {request.model_name}"
        )

    # Validate that documents exist
    ocr_dir = Path("ocr_outputs")

    # Handle both "filename.txt" and "ocr_outputs/filename.txt" formats
    doc1_name = request.document1.replace("ocr_outputs/", "") if request.document1.startswith("ocr_outputs/") else request.document1
    doc2_name = request.document2.replace("ocr_outputs/", "") if request.document2.startswith("ocr_outputs/") else request.document2

    doc1_path = ocr_dir / doc1_name
    doc2_path = ocr_dir / doc2_name

    if not doc1_path.exists():
        raise HTTPException(status_code=404, detail=f"Document not found: {request.document1}")

    if not doc2_path.exists():
        raise HTTPException(status_code=404, detail=f"Document not found: {request.document2}")

    try:
        # Initialize comparer
        comparer = PolicyComparer(model_name=request.model_name)

        # Perform comparison
        result = comparer.compare_policies(
            doc1_name,
            doc2_name,
            request.parameters
        )

        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Comparison failed"))

        # Add summary to result
        result["summary"] = comparer.get_recommendation_summary(result)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during comparison: {str(e)}")


@app.post("/process-and-compare")
async def process_and_compare(
    files: List[UploadFile] = File(...),
    parameters: str = None,  # JSON string of parameters list
    model_name: str = "llama3.2:latest",
    dpi: int = 150,
    max_workers: int = 4
):
    """
    Upload 2 PDF files, process with OCR, and compare them in one step

    Parameters:
        - files: Exactly 2 PDF files to process and compare
        - parameters: JSON string array of comparison parameters (e.g., '["Premium", "Coverage"]')
        - model_name: LLM model for comparison (default: llama3.2:latest)
        - dpi: DPI for OCR processing (default: 150)
        - max_workers: Parallel workers for OCR (default: 4)

    Returns:
        - ocr_results: OCR processing results for both files
        - comparison: Detailed comparison with recommendation
    """

    # Validate exactly 2 files
    if len(files) != 2:
        raise HTTPException(
            status_code=400,
            detail=f"Expected exactly 2 PDF files, got {len(files)}"
        )

    # Validate parameters
    if not parameters:
        raise HTTPException(
            status_code=400,
            detail="Comparison parameters required (e.g., '[\"Premium\", \"Coverage\"]')"
        )

    try:
        import json
        params_list = json.loads(parameters)
        if not isinstance(params_list, list) or len(params_list) == 0:
            raise ValueError("Parameters must be a non-empty array")
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid parameters format: {str(e)}. Expected JSON array like '[\"Premium\", \"Coverage\"]'"
        )

    # Check Ollama and LLM model
    ollama_ok, ollama_msg = check_ollama()
    if not ollama_ok:
        raise HTTPException(status_code=503, detail=ollama_msg)

    if not check_llama_availability(model_name):
        raise HTTPException(
            status_code=503,
            detail=f"LLM model '{model_name}' not available. Please install it with: ollama pull {model_name}"
        )

    # Step 1: Process both PDFs with OCR
    ocr_results = []
    ocr_filenames = []

    for file in files:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} is not a PDF"
            )

        try:
            # Save uploaded file
            pdf_path = UPLOAD_DIR / file.filename
            with open(pdf_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Generate output filename
            output_filename = f"OCR_{Path(file.filename).stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            output_path = OUTPUT_DIR / output_filename

            # Process PDF
            result = process_pdf(
                str(pdf_path),
                str(output_path),
                model_name="ministral-3:14b",  # OCR model
                dpi=dpi,
                max_workers=max_workers
            )

            ocr_results.append({
                "filename": file.filename,
                "status": "success",
                "total_pages": result["total_pages"],
                "successful_pages": result["successful_pages"],
                "total_time": result["total_time"],
                "output_file": output_filename,
                "output_file_path": f"ocr_outputs/{output_filename}"
            })

            ocr_filenames.append(output_filename)

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"OCR processing failed for {file.filename}: {str(e)}"
            )

    # Step 2: Compare the two OCR files
    try:
        comparer = PolicyComparer(model_name=model_name)

        comparison_result = comparer.compare_policies(
            ocr_filenames[0],
            ocr_filenames[1],
            params_list
        )

        if not comparison_result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=comparison_result.get("error", "Comparison failed")
            )

        # Add summary
        comparison_result["summary"] = comparer.get_recommendation_summary(comparison_result)

        # Return combined result
        return {
            "success": True,
            "workflow": "process-and-compare",
            "ocr_results": ocr_results,
            "comparison": comparison_result.get("comparison"),
            "summary": comparison_result.get("summary"),
            "parameters_analyzed": params_list,
            "documents_compared": {
                "document1": {
                    "pdf_name": files[0].filename,
                    "ocr_file": ocr_filenames[0],
                    "ocr_file_path": f"ocr_outputs/{ocr_filenames[0]}",
                    "extracted_data": comparison_result.get("document1", {}).get("extracted_data", {})
                },
                "document2": {
                    "pdf_name": files[1].filename,
                    "ocr_file": ocr_filenames[1],
                    "ocr_file_path": f"ocr_outputs/{ocr_filenames[1]}",
                    "extracted_data": comparison_result.get("document2", {}).get("extracted_data", {})
                }
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Comparison failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
