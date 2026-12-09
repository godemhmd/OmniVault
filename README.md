# OmniVault - Universal Encryption & Steganography Tool

**OmniVault** is an all-in-one desktop security tool built with Python and CustomTkinter, featuring a bilingual interface (Arabic / English) for data encryption, smart auto-decoding, encrypted archiving, and multi-format steganography.

![OmniVault Preview](preview.png)

## Key Features

* **Personal Master Password:** Prompts the user to create and save an encrypted master password (PBKDF2-SHA256) on first launch.
* **Bilingual Interface (AR / EN):** Instant language switching with proper Arabic text reshaping.
* **Text & Hex Engine:** Supports Hexadecimal, Base64, and AES-256-GCM encryption/decryption.
* **Smart Auto-Decoder:** Automatically detects and decodes multi-layered encoded strings (Hex, Base64, Base32, URL, Binary).
* **Encrypted Archiver (RAR Mode):** Packs and compresses multiple files into a single password-protected `.vault` archive.
* **Media & APK Steganography:**
  * **EOF Injection:** Hide any file inside Images, PDFs, or APK packages with optional AES encryption.
  * **LSB Steganography:** Conceal secret text directly inside PNG image pixels.
* **Web Wrapper:** Embed encrypted files inside an interactive HTML image viewer with optional URL redirection.

## Installation & Usage (Kali Linux / Linux)

1. Install system dependencies:
```bash
sudo apt update && sudo apt install -y python3-tk python3-venv zenity
```

2. Clone the repository and run the quick launcher:
```bash
git clone https://github.com
cd OmniVault
chmod +x run.sh
./run.sh
```

## Disclaimer

This tool is developed for educational purposes and personal data privacy. The author is not responsible for any misuse.
