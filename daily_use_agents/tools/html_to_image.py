"""
HTML to Image Converter Tool
Converts HTML files to PNG images with dynamic sizing.
"""
import os
import time
import base64
from pathlib import Path
from typing import Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait


def convert_html_to_image(html_file_path: str, output_path: str = "./outputs/images") -> str:
    """
    Convert an HTML file to a PNG image with dynamic sizing based on content.
    
    Args:
        html_file_path: Path to the HTML file to convert
        output_path: Directory where the output image will be saved
        
    Returns:
        Path to the generated PNG image
        
    Raises:
        FileNotFoundError: If the HTML file doesn't exist
        Exception: If conversion fails
    """
    # Ensure output directory exists
    os.makedirs(output_path, exist_ok=True)
    
    # Convert to absolute path
    html_path = os.path.abspath(html_file_path)
    
    if not os.path.exists(html_path):
        raise FileNotFoundError(f"HTML file not found: {html_file_path}")
    
    # Setup Chrome options for headless operation
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--hide-scrollbars')
    chrome_options.add_argument('--window-size=1400,1200')
    
    try:
        # Create WebDriver instance
        driver = webdriver.Chrome(options=chrome_options)
        
        # Load the HTML file
        driver.get(f'file://{html_path}')
        
        # Wait for page to load and JavaScript to execute
        time.sleep(3)
        
        # Try to wait for dynamic content (charts, etc.)
        try:
            WebDriverWait(driver, 5).until(
                lambda d: d.execute_script('return document.readyState') == 'complete'
            )
        except:
            pass
        
        # Get actual content dimensions dynamically
        dimensions = driver.execute_script("""
            // Find the main content element or use body
            const mainElement = document.body.firstElementChild || document.body;
            
            // Get bounding box of content
            const rect = mainElement.getBoundingClientRect();
            
            return {
                width: Math.ceil(rect.width),
                height: Math.ceil(Math.max(
                    rect.height,
                    document.body.scrollHeight,
                    document.documentElement.scrollHeight
                ))
            };
        """)
        
        # Add padding
        width = dimensions['width'] + 40  # 20px padding on each side
        height = dimensions['height'] + 150  # Extra padding for bottom
        
        # Set window size to content dimensions
        driver.set_window_size(width, height)
        
        # Wait a bit for resize
        time.sleep(2)
        
        # Generate output filename
        base_name = Path(html_file_path).stem
        output_filename = f"{base_name}_{int(time.time())}.png"
        output_file_path = os.path.join(output_path, output_filename)
        
        # Take screenshot
        driver.save_screenshot(output_file_path)
        
        driver.quit()
        
        return output_file_path
        
    except Exception as e:
        if 'driver' in locals():
            driver.quit()
        raise Exception(f"Failed to convert HTML to image: {str(e)}")


def html_to_image_tool(html_file_path: str) -> str:
    """
    LangChain-compatible wrapper for HTML to Image conversion.
    
    Args:
        html_file_path: Path to the HTML file to convert
        
    Returns:
        Success message with filename of generated image
    """
    try:
        output_path = convert_html_to_image(html_file_path)
        filename = os.path.basename(output_path)
        return f"Successfully converted HTML to PNG image: {filename}"
    except Exception as e:
        return f"Error converting HTML to image: {str(e)}"
