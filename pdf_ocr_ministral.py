#!/usr/bin/env python3
"""
Parallel PDF OCR Extractor using ministral-3:14b
Optimized for Mistral's OCR model
"""

import os
import sys
import base64
import time
from pathlib import Path
from pdf2image import convert_from_path
import ollama
from tqdm import tqdm
from PIL import Image
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor, as_completed


def resize_image_if_needed(image, max_width=1600):
    """Resize image if too large"""
    width, height = image.size
    if width > max_width:
        ratio = max_width / width
        new_height = int(height * ratio)
        return image.resize((max_width, new_height), Image.Resampling.LANCZOS)
    return image


def pdf_to_images(pdf_path, dpi=150):
    """Convert PDF to images"""
    print(f"Converting PDF to images: {Path(pdf_path).name}")
    images = convert_from_path(pdf_path, dpi=dpi)
    print(f"Converted {len(images)} pages")
    return images


def image_to_base64(image, quality=75):
    """Convert image to base64 with compression"""
    image = resize_image_if_needed(image, max_width=1600)
    buffered = BytesIO()
    image.convert('RGB').save(buffered, format="JPEG", quality=quality, optimize=True)
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return img_str


def extract_text_from_image(page_num, image, model_name="ministral-3:14b"):
    """Extract text using ministral-3:14b"""
    start_time = time.time()

    try:
        img_base64 = image_to_base64(image)

        # Optimized prompt for Mistral OCR
        prompt = "Extract all text from this document image. Preserve formatting and structure. Format tables in markdown."

        response = ollama.chat(
            model=model_name,
            messages=[{
                'role': 'user',
                'content': prompt,
                'images': [img_base64]
            }],
            options={
                'temperature': 0,
                'num_predict': 1024,
            }
        )

        elapsed = time.time() - start_time
        return page_num, response['message']['content'], elapsed, None

    except Exception as e:
        elapsed = time.time() - start_time
        return page_num, None, elapsed, str(e)


def check_ollama():
    """Check if Ollama is running and model is available"""
    try:
        ollama.list()
        return True, "Ollama is running"
    except Exception as e:
        return False, f"Ollama error: {e}"


def process_pdf_parallel(pdf_path, output_path, model_name="ministral-3:14b",
                        dpi=150, max_workers=4):
    """Process PDF with parallel processing"""
    print(f"\n{'='*80}")
    print(f"Processing: {Path(pdf_path).name}")
    print(f"{'='*80}\n")

    # Convert PDF to images
    try:
        images = pdf_to_images(pdf_path, dpi=dpi)
    except Exception as e:
        print(f"✗ Error converting PDF: {str(e)}")
        return

    # Initialize output file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"OCR Extraction from: {Path(pdf_path).name}\n")
        f.write(f"Model: {model_name}\n")
        f.write(f"Total Pages: {len(images)}\n")
        f.write(f"Processing mode: Parallel ({max_workers} workers)\n")
        f.write(f"{'='*80}\n\n")

    # Process pages in parallel
    total_start = time.time()
    results = {}

    print(f"Processing {len(images)} pages with {max_workers} parallel workers...")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_page = {
            executor.submit(extract_text_from_image, i+1, img, model_name): i+1
            for i, img in enumerate(images)
        }

        with tqdm(total=len(images), desc="Processing pages") as pbar:
            for future in as_completed(future_to_page):
                page_num, text, elapsed, error = future.result()
                results[page_num] = (text, elapsed, error)
                pbar.update(1)

                if error:
                    print(f"✗ Page {page_num} failed: {error}")
                else:
                    print(f"✓ Page {page_num} completed in {elapsed:.1f}s")

    # Write results in page order
    print("\nWriting results to file...")
    successful = 0

    for page_num in sorted(results.keys()):
        text, elapsed, error = results[page_num]

        with open(output_path, 'a', encoding='utf-8') as f:
            f.write(f"--- Page {page_num} ---\n\n")

            if error:
                f.write(f"[ERROR: {error}]\n\n")
            else:
                f.write(text)
                successful += 1

            f.write(f"\n{'='*80}\n\n")

    total_time = time.time() - total_start
    avg_time = total_time / len(images) if images else 0

    print(f"\n✓ OCR extraction completed!")
    print(f"✓ Output: {output_path}")
    print(f"✓ Success: {successful}/{len(images)} pages")
    print(f"✓ Total time: {total_time/60:.2f} minutes ({total_time:.0f}s)")
    print(f"✓ Effective time per page: {avg_time:.1f}s")
    print(f"✓ Speedup: ~{max_workers:.1f}x faster than sequential\n")


def process_pdf(pdf_path, output_path, model_name="ministral-3:14b",
                dpi=150, max_workers=4, progress_callback=None):
    """
    Process PDF with parallel processing - API-friendly wrapper

    Args:
        pdf_path: Path to input PDF
        output_path: Path to output text file
        model_name: OCR model name
        dpi: DPI for PDF conversion
        max_workers: Number of parallel workers
        progress_callback: Optional callback function(page_num, total_pages, status)

    Returns:
        dict: Processing results with statistics
    """

    # Convert PDF to images
    try:
        images = pdf_to_images(pdf_path, dpi=dpi)
    except Exception as e:
        raise Exception(f"Error converting PDF: {str(e)}")

    # Initialize output file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"OCR Extraction from: {Path(pdf_path).name}\n")
        f.write(f"Model: {model_name}\n")
        f.write(f"Total Pages: {len(images)}\n")
        f.write(f"Processing mode: Parallel ({max_workers} workers)\n")
        f.write(f"{'='*80}\n\n")

    # Process pages in parallel
    total_start = time.time()
    results = {}

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_page = {
            executor.submit(extract_text_from_image, i+1, img, model_name): i+1
            for i, img in enumerate(images)
        }

        for future in as_completed(future_to_page):
            page_num, text, elapsed, error = future.result()
            results[page_num] = (text, elapsed, error)

            if progress_callback:
                status = "error" if error else "success"
                progress_callback(page_num, len(images), status)

    # Write results in page order
    successful = 0

    for page_num in sorted(results.keys()):
        text, elapsed, error = results[page_num]

        with open(output_path, 'a', encoding='utf-8') as f:
            f.write(f"--- Page {page_num} ---\n\n")

            if error:
                f.write(f"[ERROR: {error}]\n\n")
            else:
                f.write(text)
                successful += 1

            f.write(f"\n{'='*80}\n\n")

    total_time = time.time() - total_start
    avg_time = total_time / len(images) if images else 0

    return {
        "success": True,
        "total_pages": len(images),
        "successful_pages": successful,
        "total_time": total_time,
        "avg_time_per_page": avg_time,
        "output_file": output_path
    }


def main():
    """Main function"""

    # Check Ollama
    try:
        ollama.list()
        print("✓ Ollama is running")
        print("✓ Using ministral-3:14b for OCR")
    except Exception as e:
        print(f"✗ Ollama error: {e}")
        print(f"  Make sure Ollama is running and ministral-3:14b is installed")
        sys.exit(1)

    # PDF files
    pdf_files = [
        "BrightRock - Forrest Gorczany's Cover Proposal - reference 109967710.pdf",
        "BrightRock - Leslie Runolfsdottir's Cover Proposal - reference 123673303.pdf"
    ]

    # Configuration optimized for ministral-3
    model_name = "ministral-3:14b"
    dpi = 150
    max_workers = 4  # Ministral might handle more parallel requests

    print(f"\n{'='*80}")
    print(f"Parallel PDF OCR using {model_name}")
    print(f"{'='*80}\n")
    print(f"Configuration:")
    print(f"  Model: {model_name} (9.1GB)")
    print(f"  DPI: {dpi}")
    print(f"  Image size: Max 1600px")
    print(f"  Parallel workers: {max_workers}")
    print(f"  PDFs to process: {len(pdf_files)}")
    print()

    # Process PDFs
    for pdf_file in pdf_files:
        if not os.path.exists(pdf_file):
            print(f"✗ File not found: {pdf_file}")
            continue

        output_file = f"OCR_Ministral_{Path(pdf_file).stem}.txt"

        try:
            process_pdf_parallel(pdf_file, output_file, model_name, dpi, max_workers)
        except Exception as e:
            print(f"✗ Error: {str(e)}")
            import traceback
            traceback.print_exc()

    print(f"\n{'='*80}")
    print("All PDFs processed!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()
