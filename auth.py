import hashlib
import os
import json

AUTH_FILE = ".vault_config.json"

def is_first_run():
    return not os.path.exists(AUTH_FILE)

def hash_password(password, salt=None):
    if salt is None:
        salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return salt.hex(), pwd_hash.hex()

def setup_password(password):
    salt_hex, hash_hex = hash_password(password)
    data = {
        "salt": salt_hex,
        "hash": hash_hex
    }
    with open(AUTH_FILE, "w") as f:
        json.dump(data, f)

def verify_password(password):
    if is_first_run():
        return False
    with open(AUTH_FILE, "r") as f:
        data = json.load(f)
    salt = bytes.fromhex(data["salt"])
    stored_hash = data["hash"]
    _, new_hash = hash_password(password, salt)
    return new_hash == stored_hash
