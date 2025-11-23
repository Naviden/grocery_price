from PIL import Image, ImageDraw, ImageFont
import ocr_engine
import database
import os
import io

def create_dummy_receipt():
    # Create a white image
    img = Image.new('RGB', (400, 600), color='white')
    d = ImageDraw.Draw(img)
    
    # Try to load a font, fallback to default
    try:
        font = ImageFont.truetype("Arial.ttf", 15)
    except IOError:
        font = ImageFont.load_default()
        
    text = """
    ESSELUNGA
    Via Roma 1, Milano
    23/11/2025
    
    LATTE PARMALAT 1L   1.50
    PASTA BARILLA 500G  0.99
    PANE INTEGRALE      2.00
    
    TOTALE              4.49
    """
    
    d.text((10, 10), text, fill=(0, 0, 0), font=font)
    
    # Save to bytes
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    return img_byte_arr.getvalue()

def test_flow():
    print("1. Creating dummy receipt...")
    image_bytes = create_dummy_receipt()
    
    print("2. Extracting text (OCR)...")
    text = ocr_engine.extract_text(image_bytes)
    print(f"   Extracted {len(text)} chars.")
    print("-" * 20)
    print(text.strip())
    print("-" * 20)
    
    print("3. Parsing text...")
    parsed = ocr_engine.parse_receipt(text)
    print(f"   Parsed: {parsed}")
    
    # Verify parsing
    assert parsed['supermarket'] == 'ESSELUNGA', f"Expected ESSELUNGA, got {parsed['supermarket']}"
    assert parsed['date'] == '23/11/2025', f"Expected 23/11/2025, got {parsed['date']}"
    assert len(parsed['items']) >= 3, f"Expected at least 3 items, got {len(parsed['items'])}"
    
    print("4. Saving to DB...")
    success, msg = database.save_receipt(
        parsed['supermarket'],
        parsed['date'],
        text,
        parsed['items'],
        image_hash="test_hash_123"
    )
    print(f"   Save result: {success} - {msg}")
    
    print("5. Searching for 'Latte'...")
    results = database.find_cheapest("Latte")
    print(f"   Found {len(results)} results.")
    print(results)
    
    assert len(results) > 0, "Should find Latte"
    assert results[0]['price'] == 1.50, "Latte price should be 1.50"
    
    print("\n✅ TEST PASSED!")

if __name__ == "__main__":
    # Initialize DB just in case
    database.init_db()
    test_flow()
