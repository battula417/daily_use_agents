"""
PDF Editor Tool
Split PDF documents into multiple smaller PDF documents.
"""
import os
from typing import List
from PyPDF2 import PdfReader, PdfWriter


def split_pdf(input_path: str, split_pages: List[int], output_dir: str = "./outputs/split") -> List[str]:
    """
    Split a PDF file into multiple PDFs based on specified page numbers.
    
    Args:
        input_path: Path to the input PDF file
        split_pages: List of page numbers where to split (1-indexed)
        output_dir: Directory where split PDFs will be saved
        
    Returns:
        List of output file paths created
        
    Raises:
        FileNotFoundError: If input PDF doesn't exist
        ValueError: If split_pages are invalid
    """
    # Check if input file exists
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"PDF file not found: {input_path}")
    
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Read the PDF
    pdf_reader = PdfReader(input_path)
    total_pages = len(pdf_reader.pages)
    
    # Validate split pages
    split_pages = sorted(set(split_pages))  # Remove duplicates and sort
    split_pages = [p for p in split_pages if 1 <= p <= total_pages]
    
    if not split_pages:
        raise ValueError("No valid split pages provided")
    
    # Create split points (0-indexed for internal use)
    split_points = [0] + split_pages + [total_pages]
    
    # Remove duplicates and ensure we don't have total_pages twice
    split_points = sorted(set(split_points))
    
    # Get base name for output files
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    
    output_files = []
    
    # Split the PDF
    for i in range(len(split_points) - 1):
        start_page = split_points[i]
        end_page = split_points[i + 1]
        
        # Create a new PDF writer
        pdf_writer = PdfWriter()
        
        # Add pages to the writer
        for page_num in range(start_page, end_page):
            pdf_writer.add_page(pdf_reader.pages[page_num])
        
        # Create output filename
        output_filename = f"{base_name}_part{i + 1}_pages{start_page + 1}-{end_page}.pdf"
        output_path = os.path.join(output_dir, output_filename)
        
        # Write the output PDF
        with open(output_path, 'wb') as output_file:
            pdf_writer.write(output_file)
        
        output_files.append(output_path)
    
    return output_files


def pdf_splitter_tool(input_path: str, split_pages_str: str) -> str:
    """
    LangChain-compatible wrapper for PDF splitting.
    
    Args:
        input_path: Path to the PDF file to split
        split_pages_str: Comma-separated page numbers (e.g., "3,7,10")
        
    Returns:
        Success message with filenames of split PDFs
    """
    try:
        # Parse split pages from string
        split_pages = []
        for item in split_pages_str.split(','):
            try:
                page_num = int(item.strip())
                split_pages.append(page_num)
            except ValueError:
                pass
        
        if not split_pages:
            return "Error: No valid page numbers provided. Please provide comma-separated page numbers (e.g., '3,7,10')"
        
        output_files = split_pdf(input_path, split_pages)
        
        result = f"Successfully split PDF into {len(output_files)} files:\n"
        for i, file_path in enumerate(output_files, 1):
            result += f"{i}. {os.path.basename(file_path)}\n"
        
        return result
    except Exception as e:
        return f"Error splitting PDF: {str(e)}"


def extract_pages_tool(input_path: str, page_range: str) -> str:
    """
    Extract specific pages from a PDF and save as a new PDF.
    
    Args:
        input_path: Path to the PDF file
        page_range: Page range (e.g., "1-5" or "1,3,5-7")
        
    Returns:
        Success message with path to extracted PDF
    """
    try:
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"PDF file not found: {input_path}")
        
        pdf_reader = PdfReader(input_path)
        total_pages = len(pdf_reader.pages)
        
        # Parse page range
        pages_to_extract = set()
        for part in page_range.split(','):
            part = part.strip()
            if '-' in part:
                start, end = part.split('-')
                start = int(start.strip())
                end = int(end.strip())
                pages_to_extract.update(range(start, end + 1))
            else:
                pages_to_extract.add(int(part))
        
        # Validate pages
        pages_to_extract = sorted([p for p in pages_to_extract if 1 <= p <= total_pages])
        
        if not pages_to_extract:
            return "Error: No valid pages to extract"
        
        # Create output PDF
        pdf_writer = PdfWriter()
        for page_num in pages_to_extract:
            pdf_writer.add_page(pdf_reader.pages[page_num - 1])
        
        # Save output
        output_dir = "./outputs/extracted"
        os.makedirs(output_dir, exist_ok=True)
        
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_filename = f"{base_name}_extracted_pages.pdf"
        output_path = os.path.join(output_dir, output_filename)
        
        with open(output_path, 'wb') as output_file:
            pdf_writer.write(output_file)
        
        return f"Successfully extracted {len(pages_to_extract)} pages: {os.path.basename(output_path)}"
    except Exception as e:
        return f"Error extracting pages: {str(e)}"
