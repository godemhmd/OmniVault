import base64
import urllib.parse
import re

def detect_and_decode(text: str) -> list:
    results = []
    current = text.strip()
    
    for step in range(5):
        decoded = None
        method = ""
        
        if re.fullmatch(r'([01]{8}\s*)+', current):
            try:
                bits = current.replace(" ", "")
                decoded = ''.join(chr(int(bits[i:i+8], 2)) for i in range(0, len(bits), 8))
                method = "Binary (ASCII)"
            except Exception:
                pass
                
        elif re.fullmatch(r'[0-9a-fA-F]+', current) and len(current) % 2 == 0:
            try:
                decoded = bytes.fromhex(current).decode('utf-8')
                method = "Hexadecimal (Hex)"
            except Exception:
                pass
                
        elif '%' in current and urllib.parse.unquote(current) != current:
            try:
                decoded = urllib.parse.unquote(current)
                method = "URL Encoding"
            except Exception:
                pass
                
        elif re.fullmatch(r'[A-Za-z0-9+/]+={0,2}', current) and len(current) % 4 == 0:
            try:
                decoded = base64.b64decode(current).decode('utf-8')
                method = "Base64"
            except Exception:
                pass
                
        elif re.fullmatch(r'[A-Z2-7]+={0,6}', current) and len(current) % 8 == 0:
            try:
                decoded = base64.b32decode(current).decode('utf-8')
                method = "Base32"
            except Exception:
                pass

        if decoded and decoded != current and decoded.isprintable():
            results.append((method, decoded))
            current = decoded
        else:
            break
            
    return results
