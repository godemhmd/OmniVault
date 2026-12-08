import customtkinter as ctk
from tkinter import filedialog, messagebox
from gui_part1 import OmniVaultBase
import crypto_engine
import smart_decoder
import archiver
import stego_engine

class OmniVaultApp(OmniVaultBase):
    def build_main_ui(self):
        self.tabview = ctk.CTkTabview(self, width=810, height=580)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)

        self.tab_crypto = self.tabview.add("Text & Hex")
        self.tab_decoder = self.tabview.add("Smart Decoder")
        self.tab_archive = self.tabview.add("RAR Archiver")
        self.tab_stego = self.tabview.add("Hide in Media")
        self.tab_web = self.tabview.add("Web Wrapper")

        self.setup_crypto_tab()
        self.setup_decoder_tab()
        self.setup_archive_tab()
        self.setup_stego_tab()
        self.setup_web_tab()

    def setup_crypto_tab(self):
        self.txt_in = ctk.CTkTextbox(self.tab_crypto, width=750, height=140)
        self.txt_in.pack(pady=10)
        
        frame = ctk.CTkFrame(self.tab_crypto)
        frame.pack(pady=5)
        
        self.crypto_mode = ctk.CTkOptionMenu(frame, values=["Hex Encode", "Hex Decode", "Base64 Encode", "Base64 Decode", "AES Encrypt", "AES Decrypt"])
        self.crypto_mode.pack(side="left", padx=10)
        
        self.crypto_pwd = ctk.CTkEntry(frame, placeholder_text="Password (for AES)", show="*", width=200)
        self.crypto_pwd.pack(side="left", padx=10)
        
        ctk.CTkButton(frame, text="Execute", command=self.run_crypto).pack(side="left", padx=10)
        
        self.txt_out = ctk.CTkTextbox(self.tab_crypto, width=750, height=180)
        self.txt_out.pack(pady=10)

    def run_crypto(self):
        data = self.txt_in.get("1.0", "end").strip()
        mode = self.crypto_mode.get()
        pwd = self.crypto_pwd.get()
        try:
            if mode == "Hex Encode":
                res = crypto_engine.to_hex(data.encode('utf-8'))
            elif mode == "Hex Decode":
                res = crypto_engine.from_hex(data).decode('utf-8')
            elif mode == "Base64 Encode":
                res = crypto_engine.to_base64(data.encode('utf-8'))
            elif mode == "Base64 Decode":
                res = crypto_engine.from_base64(data).decode('utf-8')
            elif mode == "AES Encrypt":
                if not pwd: raise ValueError("Password required!")
                res = crypto_engine.to_hex(crypto_engine.encrypt_data(data.encode('utf-8'), pwd))
            elif mode == "AES Decrypt":
                if not pwd: raise ValueError("Password required!")
                res = crypto_engine.decrypt_data(crypto_engine.from_hex(data), pwd).decode('utf-8')
            self.txt_out.delete("1.0", "end")
            self.txt_out.insert("1.0", res)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def setup_decoder_tab(self):
        ctk.CTkLabel(self.tab_decoder, text="Paste any encoded text (Hex, Base64, Base32, URL, Binary):").pack(pady=5)
        self.dec_in = ctk.CTkTextbox(self.tab_decoder, width=750, height=150)
        self.dec_in.pack(pady=5)
        ctk.CTkButton(self.tab_decoder, text="Auto Detect & Decode", command=self.run_smart_decode).pack(pady=10)
        self.dec_out = ctk.CTkTextbox(self.tab_decoder, width=750, height=220)
        self.dec_out.pack(pady=5)

    def run_smart_decode(self):
        text = self.dec_in.get("1.0", "end").strip()
        layers = smart_decoder.detect_and_decode(text)
        self.dec_out.delete("1.0", "end")
        if not layers:
            self.dec_out.insert("1.0", "Could not decode text or text is already plain.")
            return
        for idx, (method, val) in enumerate(layers, 1):
            self.dec_out.insert("end", f"[Layer {idx} - {method}]:\n{val}\n{'-'*40}\n")

    def setup_archive_tab(self):
        self.arch_files = []
        ctk.CTkButton(self.tab_archive, text="Select Files to Pack", command=self.select_arch_files).pack(pady=10)
        self.arch_lbl = ctk.CTkLabel(self.tab_archive, text="No files selected")
        self.arch_lbl.pack(pady=5)
        self.arch_pwd = ctk.CTkEntry(self.tab_archive, placeholder_text="Archive Password (Optional)", show="*", width=250)
        self.arch_pwd.pack(pady=10)
        ctk.CTkButton(self.tab_archive, text="Pack & Save Archive", command=self.run_pack).pack(pady=10)
        ctk.CTkLabel(self.tab_archive, text="-" * 60).pack(pady=10)
        ctk.CTkButton(self.tab_archive, text="Select Archive to Extract", command=self.run_unpack).pack(pady=10)

    def select_arch_files(self):
        files = filedialog.askopenfilenames()
        if files:
            self.arch_files = list(files)
            self.arch_lbl.configure(text=f"{len(self.arch_files)} files selected")

    def run_pack(self):
        if not self.arch_files: return
        out = filedialog.asksaveasfilename(defaultextension=".vault")
        if out:
            try:
                archiver.pack_files(self.arch_files, out, self.arch_pwd.get() or None)
                messagebox.showinfo("Success", "Archive created successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def run_unpack(self):
        arch = filedialog.askopenfilename()
        if not arch: return
        out_dir = filedialog.askdirectory()
        if out_dir:
            try:
                archiver.unpack_files(arch, out_dir, self.arch_pwd.get() or None)
                messagebox.showinfo("Success", "Files extracted successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def setup_stego_tab(self):
        self.stego_mode = ctk.CTkOptionMenu(self.tab_stego, values=["EOF (Any File into Image/PDF/APK)", "LSB (Secret Text into PNG)"])
        self.stego_mode.pack(pady=10)
        self.stego_pwd = ctk.CTkEntry(self.tab_stego, placeholder_text="Encryption Password (for EOF)", show="*", width=250)
        self.stego_pwd.pack(pady=5)
        self.lsb_txt = ctk.CTkEntry(self.tab_stego, placeholder_text="Secret Text (for LSB mode only)", width=400)
        self.lsb_txt.pack(pady=5)
        ctk.CTkButton(self.tab_stego, text="Hide Data into Cover File", command=self.run_hide).pack(pady=10)
        ctk.CTkButton(self.tab_stego, text="Extract Hidden Data from File", command=self.run_extract).pack(pady=10)

    def run_hide(self):
        cover = filedialog.askopenfilename(title="Select Cover File (Image/PDF/APK)")
        if not cover: return
        mode = self.stego_mode.get()
        try:
            if mode.startswith("EOF"):
                secret = filedialog.askopenfilename(title="Select Secret File to Hide")
                if not secret: return
                out = filedialog.asksaveasfilename(title="Save Output File")
                if out:
                    stego_engine.hide_eof(cover, secret, out, self.stego_pwd.get() or None)
                    messagebox.showinfo("Success", "File hidden inside cover successfully!")
            else:
                out = filedialog.asksaveasfilename(defaultextension=".png", title="Save PNG Image")
                if out:
                    stego_engine.hide_lsb(cover, self.lsb_txt.get(), out)
                    messagebox.showinfo("Success", "Text hidden inside pixels!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def run_extract(self):
        stego = filedialog.askopenfilename(title="Select Stego File")
        if not stego: return
        mode = self.stego_mode.get()
        try:
            if mode.startswith("EOF"):
                out_dir = filedialog.askdirectory(title="Select Output Folder")
                if out_dir:
                    res = stego_engine.extract_eof(stego, out_dir, self.stego_pwd.get() or None)
                    messagebox.showinfo("Success", f"Extracted: {res}")
            else:
                text = stego_engine.extract_lsb(stego)
                messagebox.showinfo("Extracted Text", text or "No text found.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def setup_web_tab(self):
        self.web_url = ctk.CTkEntry(self.tab_web, placeholder_text="Optional Redirect URL (e.g., https://example.com)", width=400)
        self.web_url.pack(pady=10)
        self.web_pwd = ctk.CTkEntry(self.tab_web, placeholder_text="Encryption Password (Optional)", show="*", width=250)
        self.web_pwd.pack(pady=10)
        ctk.CTkButton(self.tab_web, text="Create Web Wrapper (Image + Hidden File)", command=self.run_web_wrap).pack(pady=20)

    def run_web_wrap(self):
        img = filedialog.askopenfilename(title="Select Display Image")
        if not img: return
        secret = filedialog.askopenfilename(title="Select Secret File to Embed")
        if not secret: return
        out = filedialog.asksaveasfilename(defaultextension=".html", title="Save HTML File")
        if out:
            try:
                stego_engine.create_web_wrapper(img, secret, out, self.web_url.get().strip(), self.web_pwd.get() or None)
                messagebox.showinfo("Success", "Web wrapper created successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
