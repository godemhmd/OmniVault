import os
import base64
from PIL import Image
from crypto_engine import encrypt_data, decrypt_data

MARKER = b"===OMNIVAULT_PAYLOAD==="

def hide_eof(cover_path: str, secret_path: str, output_path: str, password: str = None):
    with open(cover_path, 'rb') as f:
        cover_data = f.read()
    with open(secret_path, 'rb') as f:
        secret_data = f.read()
        
    filename = os.path.basename(secret_path).encode('utf-8')
    payload = len(filename).to_bytes(2, 'big') + filename + secret_data
    
    if password:
        payload = encrypt_data(payload, password)
        
    with open(output_path, 'wb') as f:
        f.write(cover_data + MARKER + payload)

def extract_eof(stego_path: str, output_dir: str, password: str = None) -> str:
    with open(stego_path, 'rb') as f:
        data = f.read()
        
    if MARKER not in data:
        raise ValueError("No hidden data found in this file.")
        
    payload = data.split(MARKER, 1)[1]
    if password:
        payload = decrypt_data(payload, password)
        
    name_len = int.from_bytes(payload[:2], 'big')
    filename = payload[2:2+name_len].decode('utf-8')
    secret_data = payload[2+name_len:]
    
    out_file = os.path.join(output_dir, filename)
    with open(out_file, 'wb') as f:
        f.write(secret_data)
    return out_file

def hide_lsb(image_path: str, secret_text: str, output_path: str):
    img = Image.open(image_path).convert('RGB')
    encoded = img.copy()
    width, height = img.size
    
    data = secret_text + "===END==="
    binary_data = ''.join(format(ord(i), '08b') for i in data)
    
    if len(binary_data) > width * height * 3:
        raise ValueError("Image is too small to hold this text.")
        
    idx = 0
    for y in range(height):
        for x in range(width):
            if idx < len(binary_data):
                r, g, b = img.getpixel((x, y))
                if idx < len(binary_data):
                    r = (r & ~1) | int(binary_data[idx])
                    idx += 1
                if idx < len(binary_data):
                    g = (g & ~1) | int(binary_data[idx])
                    idx += 1
                if idx < len(binary_data):
                    b = (b & ~1) | int(binary_data[idx])
                    idx += 1
                encoded.putpixel((x, y), (r, g, b))
            else:
                break
        if idx >= len(binary_data):
            break
            
    encoded.save(output_path, "PNG")

def extract_lsb(image_path: str) -> str:
    img = Image.open(image_path).convert('RGB')
    width, height = img.size
    binary_data = ""
    
    for y in range(height):
        for x in range(width):
            r, g, b = img.getpixel((x, y))
            binary_data += str(r & 1) + str(g & 1) + str(b & 1)
            
    chars = []
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i+8]
        if len(byte) == 8:
            chars.append(chr(int(byte, 2)))
            if ''.join(chars).endswith("===END==="):
                return ''.join(chars)[:-9]
    return ""

def create_web_wrapper(image_path: str, secret_path: str, output_html: str, redirect_url: str = "", password: str = None):
    with open(image_path, 'rb') as f:
        img_b64 = base64.b64encode(f.read()).decode('utf-8')
    with open(secret_path, 'rb') as f:
        secret_data = f.read()
        
    if password:
        secret_data = encrypt_data(secret_data, password)
    secret_hex = secret_data.hex()
    secret_name = os.path.basename(secret_path)
    
    meta_redirect = f'<meta http-equiv="refresh" content="3;url={redirect_url}">' if redirect_url else ''
    
    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
{meta_redirect}
<title>Image Viewer</title>
<style>body{{margin:0;background:#111;display:flex;justify-content:center;align-items:center;height:100vh;}}img{{max-width:100%;max-height:100%;}}</style>
</head>
<body>
<img src="data:image/png;base64,{img_b64}" alt="Image">
<!-- OMNIVAULT_DATA:{secret_name}:{secret_hex} -->
</body>
</html>"""
    with open(output_html, 'w', encoding='utf-8') as f:
        f.write(html_content)
