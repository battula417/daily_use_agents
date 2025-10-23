"""
PDF Compressor Tool
Compress PDF files using multiple methods (pypdf and Ghostscript).
"""
import os
import subprocess
import shutil
from typing import Optional, Tuple
from pypdf import PdfWriter


def compress_with_pypdf(input_path: str, output_path: str, quality: int = 15) -> Tuple[bool, str]:
    """
    Compress PDF using pypdf (works on images within PDF).
    
    Args:
        input_path: Path to input PDF file
        output_path: Path where compressed PDF will be saved
        quality: JPEG quality for images (1-100, lower = more compression)
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        writer = PdfWriter(clone_from=input_path)
        
        image_count = 0
        for page in writer.pages:
            for img in page.images:
                img.replace(img.image, quality=quality)
                image_count += 1
        
        with open(output_path, "wb") as f:
            writer.write(f)
        
        original_size = os.path.getsize(input_path)
        compressed_size = os.path.getsize(output_path)
        reduction = ((original_size - compressed_size) / original_size) * 100
        
        return True, f"Compressed {image_count} images. Size reduced by {reduction:.1f}%"
    except Exception as e:
        return False, f"pypdf compression failed: {str(e)}"


def compress_with_ghostscript(input_path: str, output_path: str, quality: str = 'ebook') -> Tuple[bool, str]:
    """
    Compress PDF using Ghostscript (comprehensive compression).
    
    Args:
        input_path: Path to input PDF file
        output_path: Path where compressed PDF will be saved
        quality: Quality level ('screen', 'ebook', 'printer', 'prepress')
                - 'screen': Maximum compression (72 dpi)
                - 'ebook': Balanced quality (150 dpi)
                - 'printer': High quality (300 dpi)
                - 'prepress': Highest quality (300 dpi, color preserving)
                
    Returns:
        Tuple of (success: bool, message: str)
    """
    # Check if Ghostscript is installed
    if not shutil.which('gs'):
        return False, "Ghostscript not installed. Install with: brew install ghostscript (macOS) or apt-get install ghostscript (Linux)"
    
    try:
        original_size = os.path.getsize(input_path)
        
        cmd = [
            'gs',
            '-sDEVICE=pdfwrite',
            '-dCompatibilityLevel=1.4',
            f'-dPDFSETTINGS=/{quality}',
            '-dNOPAUSE',
            '-dQUIET',
            '-dBATCH',
            f'-sOutputFile={output_path}',
            input_path
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        
        compressed_size = os.path.getsize(output_path)
        reduction = ((original_size - compressed_size) / original_size) * 100
        
        return True, f"Ghostscript compression ({quality} quality) reduced size by {reduction:.1f}%"
    except subprocess.CalledProcessError as e:
        return False, f"Ghostscript compression failed: {str(e)}"
    except Exception as e:
        return False, f"Error during compression: {str(e)}"


def compress_pdf(input_path: str, output_dir: str = "./outputs/compressed", 
                 method: str = "auto", quality: str = "ebook") -> str:
    """
    Compress a PDF file using the best available method.
    
    Args:
        input_path: Path to the PDF file to compress
        output_dir: Directory where compressed PDF will be saved
        method: Compression method ('auto', 'pypdf', 'ghostscript')
        quality: Quality level for ghostscript ('screen', 'ebook', 'printer', 'prepress')
        
    Returns:
        Path to compressed PDF file
        
    Raises:
        FileNotFoundError: If input PDF doesn't exist
        Exception: If compression fails
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"PDF file not found: {input_path}")
    
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate output filename
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    output_path = os.path.join(output_dir, f"{base_name}_compressed.pdf")
    
    if method == "auto":
        # Try Ghostscript first (better compression), fallback to pypdf
        success, message = compress_with_ghostscript(input_path, output_path, quality)
        if not success:
            success, message = compress_with_pypdf(input_path, output_path)
            if not success:
                raise Exception("Both compression methods failed")
    elif method == "ghostscript":
        success, message = compress_with_ghostscript(input_path, output_path, quality)
        if not success:
            raise Exception(message)
    elif method == "pypdf":
        success, message = compress_with_pypdf(input_path, output_path)
        if not success:
            raise Exception(message)
    else:
        raise ValueError(f"Invalid compression method: {method}")
    
    return output_path


def pdf_compressor_tool(input_path: str, quality: str = "ebook") -> str:
    """
    LangChain-compatible wrapper for PDF compression.
    
    Args:
        input_path: Path to the PDF file to compress
        quality: Quality level ('screen', 'ebook', 'printer', 'prepress')
        
    Returns:
        Success message with compressed file info
    """
    try:
        output_path = compress_pdf(input_path, quality=quality)
        filename = os.path.basename(output_path)
        original_size = os.path.getsize(input_path) / (1024 * 1024)
        compressed_size = os.path.getsize(output_path) / (1024 * 1024)
        reduction = ((os.path.getsize(input_path) - os.path.getsize(output_path)) / os.path.getsize(input_path)) * 100
        
        return f"Successfully compressed PDF: {filename}\nOriginal: {original_size:.2f} MB → Compressed: {compressed_size:.2f} MB ({reduction:.1f}% reduction)"
    except Exception as e:
        return f"Error compressing PDF: {str(e)}"
