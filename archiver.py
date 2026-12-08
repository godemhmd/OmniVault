import zipfile
import io
import os
from crypto_engine import encrypt_data, decrypt_data

def pack_files(file_paths: list, output_path: str, password: str = None):
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_path in file_paths:
            if os.path.exists(file_path):
                zf.write(file_path, arcname=os.path.basename(file_path))
                
    raw_data = zip_buffer.getvalue()
    if password:
        raw_data = encrypt_data(raw_data, password)
        
    with open(output_path, 'wb') as f:
        f.write(raw_data)

def unpack_files(archive_path: str, output_dir: str, password: str = None):
    with open(archive_path, 'rb') as f:
        raw_data = f.read()
        
    if password:
        raw_data = decrypt_data(raw_data, password)
        
    zip_buffer = io.BytesIO(raw_data)
    with zipfile.ZipFile(zip_buffer, 'r') as zf:
        zf.extractall(output_dir)
