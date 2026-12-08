import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def derive_key(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000, dklen=32)

def encrypt_data(data: bytes, password: str) -> bytes:
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = derive_key(password, salt)
    aesgcm = AESGCM(key)
    encrypted = aesgcm.encrypt(nonce, data, None)
    return salt + nonce + encrypted

def decrypt_data(encrypted_blob: bytes, password: str) -> bytes:
    salt = encrypted_blob[:16]
    nonce = encrypted_blob[16:28]
    ciphertext = encrypted_blob[28:]
    key = derive_key(password, salt)
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ciphertext, None)

def to_hex(data: bytes) -> str:
    return data.hex()

def from_hex(hex_str: str) -> bytes:
    return bytes.fromhex(hex_str.strip())

def to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode('utf-8')

def from_base64(b64_str: str) -> bytes:
    return base64.b64decode(b64_str.strip())
