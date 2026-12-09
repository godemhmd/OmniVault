# OmniVault - أداة التشفير والإخفاء الشاملة
### Universal Encryption, Archiving & Steganography Tool

![OmniVault Preview](preview.png)

---

## نظرة عامة (Overview)

**OmniVault** هي أداة أمنية متكاملة بواجهة رسومية تفاعلية ثنائية اللغة (عربي / إنجليزي) مبنية بلغة بايثون، مصممة لحماية الخصوصية، تشفير البيانات، فك التشفير التلقائي، أرشفة الملفات، وإخفاء البيانات داخل الوسائط وحاويات الويب.

**OmniVault** is an all-in-one desktop security tool with a bilingual GUI (Arabic / English) built with Python, designed for data privacy, encryption, smart auto-decoding, file archiving, and multi-format steganography.

---

## المميزات الرئيسية | Key Features

* **كلمة مرور رئيسية شخصية (Personal Master Password):**
  تطلب الأداة عند التشغيل لأول مرة إنشاء كلمة مرور خاصة بالمستخدم وتخزينها بصيغة مشفرة (PBKDF2-SHA256) لحماية الوصول إلى الأداة.
  *(Prompts the user to create and save an encrypted master password on first launch).*

* **واجهة ثنائية اللغة (Bilingual Interface - AR / EN):**
  زر تبديل فوري بين العربية والإنجليزية مع دعم كامل لاتصال الحروف العربية على لينكس.
  *(Instant language toggle between Arabic and English with proper Arabic text reshaping).*

* **محرك تشفير وترميـز النصوص (Text & Hex Engine):**
  دعم التحويل للنظام السداسي (Hex) و (Base64)، بالإضافة إلى التشفير القوي بخوارزمية AES-256-GCM.
  *(Supports Hexadecimal, Base64, and AES-256-GCM encryption/decryption).*

* **المحلل الذكي لفك التشفير (Smart Auto-Decoder):**
  التعرف التلقائي على نوع الترميز في أي نص (Hex, Base64, Base32, URL, Binary) وفك الطبقات المتعددة بضغطة زر.
  *(Automatically detects and decodes multi-layered encoded strings).*

* **الدمج الأرشيفي (Encrypted Archiver - RAR Mode):**
  تجميع وضغط عدة ملفات في أرشيف واحد بصيغة `.vault` محمي بكلمة مرور.
  *(Packs and compresses multiple files into a single password-protected archive).*

* **الإخفاء في الوسائط والتطبيقات (Media & APK Steganography):**
  * **حقن النهاية (EOF):** إخفاء أي ملف داخل الصور، مستندات PDF، أو حزم APK مع تشفير اختياري.
  * **إخفاء البكسلات (LSB):** إخفاء النصوص السرية داخل نقاط ألوان صور PNG دون تغيير حجمها.
  *(Hide files inside Images/PDF/APK via EOF injection, or conceal secret text inside PNG pixels via LSB).*

* **حاوية الويب التفاعلية (Web Wrapper):**
  إنشاء صفحة HTML تعرض صورة وتخفي بداخلها ملفات مشفرة مع إمكانية التوجيه التلقائي لرابط ويب.
  *(Embed encrypted files inside an interactive HTML image viewer with optional URL redirection).*

---

## التثبيت والتشغيل | Installation & Usage (Kali Linux)

1. **تثبيت حزم النظام المطلوبة (Install system dependencies):**
```bash
sudo apt update && sudo apt install -y python3-tk python3-venv zenity
```

2. **استنساخ المستودع وتشغيل الأداة (Clone and run):**
```bash
git clone https://github.com
cd OmniVault
chmod +x run.sh
./run.sh
```

---

## إخلاء مسؤولية | Disclaimer

تم تطوير هذه الأداة لأغراض تعليمية ولتعزيز الخصوصية الشخصية وحماية البيانات. المطور غير مسؤول عن أي استخدام غير قانوني.
*This tool is developed for educational purposes and personal data privacy. The author is not responsible for any misuse.*
