import customtkinter as ctk
from tkinter import filedialog, messagebox
from gui_part1 import OmniVaultBase, ar
import crypto_engine, smart_decoder, archiver, stego_engine

class OmniVaultApp(OmniVaultBase):
    def build_main_ui(self):
        for w in self.winfo_children(): w.destroy()
        top_bar = ctk.CTkFrame(self, height=40, fg_color="transparent")
        top_bar.pack(fill="x", padx=20, pady=(10, 0))
        ctk.CTkLabel(top_bar, text="OmniVault", font=("Arial", 18, "bold")).pack(side="left")
        btn_lang = ar("تبديل إلى العربية") if self.lang == "EN" else "Switch to English"
        ctk.CTkButton(top_bar, text=btn_lang, width=130, command=self.toggle_main_lang).pack(side="right")

        self.tabview = ctk.CTkTabview(self, width=820, height=560)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)

        self.tab_crypto = self.tabview.add(self.t("Text & Hex", "تشفير النصوص"))
        self.tab_decoder = self.tabview.add(self.t("Smart Decoder", "المحلل الذكي"))
        self.tab_archive = self.tabview.add(self.t("RAR Archiver", "الدمج الأرشيفي"))
        self.tab_stego = self.tabview.add(self.t("Hide in Media", "الإخفاء في الوسائط"))
        self.tab_web = self.tabview.add(self.t("Web Wrapper", "حاوية الويب"))

        self.setup_crypto_tab()
        self.setup_decoder_tab()
        self.setup_archive_tab()
        self.setup_stego_tab()
        self.setup_web_tab()

    def toggle_main_lang(self):
        self.lang = "AR" if self.lang == "EN" else "EN"
        self.build_main_ui()

    def setup_crypto_tab(self):
        self.txt_in = ctk.CTkTextbox(self.tab_crypto, width=760, height=140)
        self.txt_in.pack(pady=10)
        frame = ctk.CTkFrame(self.tab_crypto)
        frame.pack(pady=5)
        self.crypto_mode = ctk.CTkOptionMenu(frame, values=["Hex Encode", "Hex Decode", "Base64 Encode", "Base64 Decode", "AES Encrypt", "AES Decrypt"])
        self.crypto_mode.pack(side="left", padx=10)
        self.crypto_pwd = ctk.CTkEntry(frame, placeholder_text=self.t("Password (AES)", "كلمة المرور"), show="*", width=200)
        self.crypto_pwd.pack(side="left", padx=10)
        ctk.CTkButton(frame, text=self.t("Execute", "تنفيذ"), command=self.run_crypto).pack(side="left", padx=10)
        self.txt_out = ctk.CTkTextbox(self.tab_crypto, width=760, height=180)
        self.txt_out.pack(pady=10)

    def run_crypto(self):
        data, mode, pwd = self.txt_in.get("1.0", "end").strip(), self.crypto_mode.get(), self.crypto_pwd.get()
        try:
            if mode == "Hex Encode": res = crypto_engine.to_hex(data.encode())
            elif mode == "Hex Decode": res = crypto_engine.from_hex(data).decode()
            elif mode == "Base64 Encode": res = crypto_engine.to_base64(data.encode())
            elif mode == "Base64 Decode": res = crypto_engine.from_base64(data).decode()
            elif mode == "AES Encrypt":
                if not pwd: raise ValueError(self.t("Password required!", "كلمة المرور مطلوبة!"))
                res = crypto_engine.to_hex(crypto_engine.encrypt_data(data.encode(), pwd))
            elif mode == "AES Decrypt":
                if not pwd: raise ValueError(self.t("Password required!", "كلمة المرور مطلوبة!"))
                res = crypto_engine.decrypt_data(crypto_engine.from_hex(data), pwd).decode()
            self.txt_out.delete("1.0", "end")
            self.txt_out.insert("1.0", res)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def setup_decoder_tab(self):
        ctk.CTkLabel(self.tab_decoder, text=self.t("Paste encoded text:", "ألصق النص المشفر لفكه تلقائياً:")).pack(pady=5)
        self.dec_in = ctk.CTkTextbox(self.tab_decoder, width=760, height=150)
        self.dec_in.pack(pady=5)
        ctk.CTkButton(self.tab_decoder, text=self.t("Auto Decode", "فك التشفير تلقائياً"), command=self.run_smart_decode).pack(pady=10)
        self.dec_out = ctk.CTkTextbox(self.tab_decoder, width=760, height=220)
        self.dec_out.pack(pady=5)

    def run_smart_decode(self):
        layers = smart_decoder.detect_and_decode(self.dec_in.get("1.0", "end").strip())
        self.dec_out.delete("1.0", "end")
        if not layers:
            self.dec_out.insert("1.0", self.t("Cannot decode text.", "تعذر فك النص."))
            return
        for idx, (m, v) in enumerate(layers, 1):
            self.dec_out.insert("end", f"[Layer {idx} - {m}]:\n{v}\n{'-'*40}\n")

    def setup_archive_tab(self):
        self.arch_files = []
        ctk.CTkButton(self.tab_archive, text=self.t("Select Files", "اختر الملفات"), command=self.select_arch_files).pack(pady=10)
        self.arch_lbl = ctk.CTkLabel(self.tab_archive, text=self.t("No files selected", "لم يتم اختيار ملفات"))
        self.arch_lbl.pack(pady=5)
        self.arch_pwd = ctk.CTkEntry(self.tab_archive, placeholder_text=self.t("Password (Optional)", "كلمة المرور (اختياري)"), show="*", width=250)
        self.arch_pwd.pack(pady=10)
        ctk.CTkButton(self.tab_archive, text=self.t("Pack & Save", "ضغط وحفظ"), command=self.run_pack).pack(pady=10)
        ctk.CTkButton(self.tab_archive, text=self.t("Extract Archive", "فك الضغط"), command=self.run_unpack).pack(pady=10)

    def select_arch_files(self):
        files = filedialog.askopenfilenames()
        if files:
            self.arch_files = list(files)
            self.arch_lbl.configure(text=f"{len(self.arch_files)} files")

    def run_pack(self):
        if not self.arch_files: return
        out = filedialog.asksaveasfilename(defaultextension=".vault")
        if out:
            try:
                archiver.pack_files(self.arch_files, out, self.arch_pwd.get() or None)
                messagebox.showinfo("Success", self.t("Archive created!", "تم إنشاء الأرشيف!"))
            except Exception as e: messagebox.showerror("Error", str(e))

    def run_unpack(self):
        arch = filedialog.askopenfilename()
        if arch:
            out_dir = filedialog.askdirectory()
            if out_dir:
                try:
                    archiver.unpack_files(arch, out_dir, self.arch_pwd.get() or None)
                    messagebox.showinfo("Success", self.t("Extracted!", "تم الاستخراج!"))
                except Exception as e: messagebox.showerror("Error", str(e))

    def setup_stego_tab(self):
        self.stego_mode = ctk.CTkOptionMenu(self.tab_stego, values=["EOF (File into Media/PDF/APK)", "LSB (Text into PNG)"])
        self.stego_mode.pack(pady=10)
        self.stego_pwd = ctk.CTkEntry(self.tab_stego, placeholder_text=self.t("Password (EOF)", "كلمة التشفير"), show="*", width=250)
        self.stego_pwd.pack(pady=5)
        self.lsb_txt = ctk.CTkEntry(self.tab_stego, placeholder_text=self.t("Secret Text (LSB)", "النص السري"), width=400)
        self.lsb_txt.pack(pady=5)
        ctk.CTkButton(self.tab_stego, text=self.t("Hide Data", "إخفاء البيانات"), command=self.run_hide).pack(pady=10)
        ctk.CTkButton(self.tab_stego, text=self.t("Extract Data", "استخراج البيانات"), command=self.run_extract).pack(pady=10)

    def run_hide(self):
        cover = filedialog.askopenfilename()
        if not cover: return
        try:
            if self.stego_mode.get().startswith("EOF"):
                secret = filedialog.askopenfilename()
                out = filedialog.asksaveasfilename()
                if secret and out:
                    stego_engine.hide_eof(cover, secret, out, self.stego_pwd.get() or None)
                    messagebox.showinfo("Success", self.t("Hidden!", "تم الإخفاء!"))
            else:
                out = filedialog.asksaveasfilename(defaultextension=".png")
                if out:
                    stego_engine.hide_lsb(cover, self.lsb_txt.get(), out)
                    messagebox.showinfo("Success", self.t("Text hidden!", "تم إخفاء النص!"))
        except Exception as e: messagebox.showerror("Error", str(e))

    def run_extract(self):
        stego = filedialog.askopenfilename()
        if not stego: return
        try:
            if self.stego_mode.get().startswith("EOF"):
                out_dir = filedialog.askdirectory()
                if out_dir:
                    res = stego_engine.extract_eof(stego, out_dir, self.stego_pwd.get() or None)
                    messagebox.showinfo("Success", f"Extracted: {res}")
            else:
                messagebox.showinfo("Text", stego_engine.extract_lsb(stego) or "Empty")
        except Exception as e: messagebox.showerror("Error", str(e))

    def setup_web_tab(self):
        self.web_url = ctk.CTkEntry(self.tab_web, placeholder_text=self.t("Redirect URL (Optional)", "رابط توجيه (اختياري)"), width=400)
        self.web_url.pack(pady=10)
        self.web_pwd = ctk.CTkEntry(self.tab_web, placeholder_text=self.t("Password (Optional)", "كلمة المرور (اختياري)"), show="*", width=250)
        self.web_pwd.pack(pady=10)
        ctk.CTkButton(self.tab_web, text=self.t("Create Web Wrapper", "إنشاء حاوية ويب"), command=self.run_web_wrap).pack(pady=20)

    def run_web_wrap(self):
        img = filedialog.askopenfilename()
        secret = filedialog.askopenfilename()
        out = filedialog.asksaveasfilename(defaultextension=".html")
        if img and secret and out:
            try:
                stego_engine.create_web_wrapper(img, secret, out, self.web_url.get().strip(), self.web_pwd.get() or None)
                messagebox.showinfo("Success", self.t("Created!", "تم الإنشاء!"))
            except Exception as e: messagebox.showerror("Error", str(e))
