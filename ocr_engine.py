import pytesseract
from PIL import Image
import io

def extract_text(image_bytes):
    """Extracts text from an image byte stream."""
    image = Image.open(io.BytesIO(image_bytes))
    text = pytesseract.image_to_string(image)
    return text

import re
from datetime import datetime

def parse_receipt(text):
    """Parses raw text into structured data."""
    lines = text.split('\n')
    
    # Basic heuristics
    supermarket = "Unknown Supermarket"
    date = None
    items = []
    
    # Common supermarkets (expand this list)
    supermarkets = ["ESSELUNGA", "COOP", "CARREFOUR", "LIDL", "CONAD"]
    
    # Regex for price (e.g., 1.99 or 1,99)
    # Looking for number at end of line
    price_pattern = re.compile(r'(\d+[.,]\d{2})\s*$')
    
    # Regex for date (e.g., 23/11/2025 or 23-11-25)
    date_pattern = re.compile(r'(\d{2}[/-]\d{2}[/-]\d{2,4})')

    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Detect Supermarket (very naive)
        if supermarket == "Unknown Supermarket":
            for s in supermarkets:
                if s in line.upper():
                    supermarket = s
                    break
        
        # Detect Date
        if not date:
            date_match = date_pattern.search(line)
            if date_match:
                date = date_match.group(1)
        
        # Detect Items and Prices
        price_match = price_pattern.search(line)
        if price_match:
            price_str = price_match.group(1).replace(',', '.')
            try:
                price = float(price_str)
                # Assume everything before the price is the product name
                # This is noisy but a start
                product_name = line[:price_match.start()].strip()
                
                # Filter out likely noise (too short, or just numbers)
                if len(product_name) > 2 and not product_name.replace('.','').isdigit():
                     items.append({"name": product_name, "price": price})
            except ValueError:
                pass

    return {
        "supermarket": supermarket,
        "date": date,
        "items": items
    }
