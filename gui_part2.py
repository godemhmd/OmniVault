import os, customtkinter as ctk
from tkinter import messagebox, Menu
import native_dialog as filedialog
from gui_part1 import OmniVaultBase, ar
import crypto_engine, smart_decoder, archiver, stego_engine

class OmniVaultApp(OmniVaultBase):
    def enable_paste(self, widget):
        target = getattr(widget, "_entry", getattr(widget, "_textbox", widget))
        def do_paste(event=None):
            try:
                text = self.clipboard_get()
                target.insert("insert", text)
            except Exception:
                pass
            return "break"
        target.bind("<Control-v>", do_paste)
        target.bind("<Control-V>", do_paste)
        menu = Menu(target, tearoff=0)
        menu.add_command(label="Paste", command=do_paste)
        menu.add_command(label="Copy", command=lambda: target.event_generate("<<Copy>>"))
        target.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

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
        self.txt_in = ctk.CTkTextbox(self.tab_crypto, width=760, height=130)
        self.txt_in.pack(pady=10)
        self.enable_paste(self.txt_in)
        frame = ctk.CTkFrame(self.tab_crypto)
        frame.pack(pady=5)
        self.crypto_mode = ctk.CTkOptionMenu(frame, values=["Hex Encode", "Hex Decode", "Base64 Encode", "Base64 Decode", "AES Encrypt", "AES Decrypt"])
        self.crypto_mode.pack(side="left", padx=8)
        self.crypto_pwd = ctk.CTkEntry(frame, placeholder_text=self.t("Password (AES)", "كلمة المرور"), show="*", width=180)
        self.crypto_pwd.pack(side="left", padx=8)
        self.enable_paste(self.crypto_pwd)
        ctk.CTkButton(frame, text=self.t("Execute", "تنفيذ"), width=100, command=self.run_crypto).pack(side="left", padx=8)
        ctk.CTkButton(frame, text=self.t("Reset / Clear", "مسح / تراجع"), width=110, fg_color="#a83232", hover_color="#802020", command=self.reset_crypto).pack(side="left", padx=8)
        self.txt_out = ctk.CTkTextbox(self.tab_crypto, width=760, height=170)
        self.txt_out.pack(pady=10)
        self.enable_paste(self.txt_out)

    def reset_crypto(self):
        self.txt_in.delete("1.0", "end")
        self.txt_out.delete("1.0", "end")
        self.crypto_pwd.delete(0, "end")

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
        except Exception as e: messagebox.showerror("Error", str(e))

    def setup_decoder_tab(self):
        ctk.CTkLabel(self.tab_decoder, text=self.t("Paste encoded text (Ctrl+V or Right-Click):", "ألصق النص المشفر (Ctrl+V أو كليك يمين):")).pack(pady=5)
        self.dec_in = ctk.CTkTextbox(self.tab_decoder, width=760, height=140)
        self.dec_in.pack(pady=5)
        self.enable_paste(self.dec_in)
        f_btn = ctk.CTkFrame(self.tab_decoder, fg_color="transparent")
        f_btn.pack(pady=10)
        ctk.CTkButton(f_btn, text=self.t("Auto Decode", "فك التشفير تلقائياً"), command=self.run_smart_decode).pack(side="left", padx=10)
        ctk.CTkButton(f_btn, text=self.t("Reset / Clear", "مسح / تراجع"), fg_color="#a83232", hover_color="#802020", command=self.reset_decoder).pack(side="left", padx=10)
        self.dec_out = ctk.CTkTextbox(self.tab_decoder, width=760, height=200)
        self.dec_out.pack(pady=5)
        self.enable_paste(self.dec_out)

    def reset_decoder(self):
        self.dec_in.delete("1.0", "end")
        self.dec_out.delete("1.0", "end")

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
        f_top = ctk.CTkFrame(self.tab_archive, fg_color="transparent")
        f_top.pack(pady=10)
        ctk.CTkButton(f_top, text=self.t("Select Files", "اختر الملفات"), command=self.select_arch_files).pack(side="left", padx=10)
        ctk.CTkButton(f_top, text=self.t("Reset / Clear", "مسح / تراجع"), fg_color="#a83232", hover_color="#802020", command=self.reset_archive).pack(side="left", padx=10)
        self.arch_lbl = ctk.CTkLabel(self.tab_archive, text=self.t("No files selected", "لم يتم اختيار ملفات"))
        self.arch_lbl.pack(pady=5)
        self.arch_pwd = ctk.CTkEntry(self.tab_archive, placeholder_text=self.t("Password (Optional)", "كلمة المرور (اختياري)"), show="*", width=250)
        self.arch_pwd.pack(pady=10)
        self.enable_paste(self.arch_pwd)
        ctk.CTkButton(self.tab_archive, text=self.t("Pack & Save", "ضغط وحفظ"), command=self.run_pack).pack(pady=10)
        ctk.CTkButton(self.tab_archive, text=self.t("Extract Archive", "فك الضغط"), command=self.run_unpack).pack(pady=10)

    def reset_archive(self):
        self.arch_files = []
        self.arch_lbl.configure(text=self.t("No files selected", "لم يتم اختيار ملفات"))
        self.arch_pwd.delete(0, "end")

    def select_arch_files(self):
        files = filedialog.askopenfilenames(initialdir=os.path.expanduser("~/Desktop"))
        if files:
            self.arch_files = list(files)
            self.arch_lbl.configure(text=f"{len(self.arch_files)} files")

    def run_pack(self):
        if not self.arch_files: return
        out = filedialog.asksaveasfilename(initialdir=os.path.expanduser("~/Desktop"), defaultextension=".vault")
        if out:
            try:
                archiver.pack_files(self.arch_files, out, self.arch_pwd.get() or None)
                messagebox.showinfo("Success", self.t("Archive created!", "تم إنشاء الأرشيف!"))
            except Exception as e: messagebox.showerror("Error", str(e))

    def run_unpack(self):
        arch = filedialog.askopenfilename(initialdir=os.path.expanduser("~/Desktop"))
        if arch:
            out_dir = filedialog.askdirectory(initialdir=os.path.expanduser("~/Desktop"))
            if out_dir:
                try:
                    archiver.unpack_files(arch, out_dir, self.arch_pwd.get() or None)
                    messagebox.showinfo("Success", self.t("Extracted!", "تم الاستخراج!"))
                except Exception as e: messagebox.showerror("Error", str(e))

    def setup_stego_tab(self):
        self.cover_path, self.secret_path = "", ""
        self.stego_mode = ctk.CTkOptionMenu(self.tab_stego, values=["EOF (File into Image/PDF/APK)", "LSB (Text into PNG)"])
        self.stego_mode.pack(pady=8)
        f1 = ctk.CTkFrame(self.tab_stego, fg_color="transparent")
        f1.pack(pady=5)
        ctk.CTkButton(f1, text=self.t("1. Select Cover Image/File", "1. اختر الصورة أو الملف الغلاف"), command=self.pick_cover).pack(side="left", padx=10)
        self.cover_lbl = ctk.CTkLabel(f1, text=self.t("No file selected", "لم يتم الاختيار"))
        self.cover_lbl.pack(side="left")
        f2 = ctk.CTkFrame(self.tab_stego, fg_color="transparent")
        f2.pack(pady=5)
        ctk.CTkButton(f2, text=self.t("2. Select Secret File (EOF)", "2. اختر الملف السري المراد إخفاؤه"), command=self.pick_secret).pack(side="left", padx=10)
        self.secret_lbl = ctk.CTkLabel(f2, text=self.t("No file selected", "لم يتم الاختيار"))
        self.secret_lbl.pack(side="left")
        self.stego_pwd = ctk.CTkEntry(self.tab_stego, placeholder_text=self.t("Encryption Password (Optional)", "كلمة التشفير (اختياري)"), show="*", width=260)
        self.stego_pwd.pack(pady=8)
        self.enable_paste(self.stego_pwd)
        self.lsb_txt = ctk.CTkEntry(self.tab_stego, placeholder_text=self.t("Secret Text (for LSB mode only)", "النص السري (لوضع LSB فقط)"), width=400)
        self.lsb_txt.pack(pady=5)
        self.enable_paste(self.lsb_txt)
        f3 = ctk.CTkFrame(self.tab_stego, fg_color="transparent")
        f3.pack(pady=15)
        ctk.CTkButton(f3, text=self.t("Hide & Save", "دمج وحفظ النتيجة"), command=self.run_hide).pack(side="left", padx=10)
        ctk.CTkButton(f3, text=self.t("Extract Hidden Data", "استخراج المخفي من ملف"), command=self.run_extract).pack(side="left", padx=10)
        ctk.CTkButton(f3, text=self.t("Reset / Clear", "مسح / تراجع"), fg_color="#a83232", hover_color="#802020", command=self.reset_stego).pack(side="left", padx=10)

    def reset_stego(self):
        self.cover_path, self.secret_path = "", ""
        self.cover_lbl.configure(text=self.t("No file selected", "لم يتم الاختيار"))
        self.secret_lbl.configure(text=self.t("No file selected", "لم يتم الاختيار"))
        self.stego_pwd.delete(0, "end")
        self.lsb_txt.delete(0, "end")

    def pick_cover(self):
        p = filedialog.askopenfilename(initialdir=os.path.expanduser("~/Desktop"))
        if p:
            self.cover_path = p
            self.cover_lbl.configure(text=os.path.basename(p))

    def pick_secret(self):
        p = filedialog.askopenfilename(initialdir=os.path.expanduser("~/Desktop"))
        if p:
            self.secret_path = p
            self.secret_lbl.configure(text=os.path.basename(p))

    def run_hide(self):
        if not self.cover_path:
            messagebox.showerror("Error", self.t("Select cover image/file first!", "اختر الصورة أو الملف الغلاف أولاً!"))
            return
        try:
            if self.stego_mode.get().startswith("EOF"):
                if not self.secret_path:
                    messagebox.showerror("Error", self.t("Select secret file!", "اختر الملف السري!"))
                    return
                out = filedialog.asksaveasfilename(initialdir=os.path.expanduser("~/Desktop"))
                if out:
                    stego_engine.hide_eof(self.cover_path, self.secret_path, out, self.stego_pwd.get() or None)
                    messagebox.showinfo("Success", self.t("Hidden successfully!", "تم الإخفاء بنجاح!"))
            else:
                out = filedialog.asksaveasfilename(initialdir=os.path.expanduser("~/Desktop"), defaultextension=".png")
                if out:
                    stego_engine.hide_lsb(self.cover_path, self.lsb_txt.get(), out)
                    messagebox.showinfo("Success", self.t("Text hidden!", "تم إخفاء النص!"))
        except Exception as e: messagebox.showerror("Error", str(e))

    def run_extract(self):
        stego = self.cover_path or filedialog.askopenfilename(initialdir=os.path.expanduser("~/Desktop"))
        if not stego: return
        try:
            if self.stego_mode.get().startswith("EOF"):
                out_dir = filedialog.askdirectory(initialdir=os.path.expanduser("~/Desktop"))
                if out_dir:
                    res = stego_engine.extract_eof(stego, out_dir, self.stego_pwd.get() or None)
                    messagebox.showinfo("Success", f"Extracted: {res}")
            else:
                messagebox.showinfo("Text", stego_engine.extract_lsb(stego) or "Empty")
        except Exception as e: messagebox.showerror("Error", str(e))

    def setup_web_tab(self):
        self.web_img_path, self.web_sec_path = "", ""
        f1 = ctk.CTkFrame(self.tab_web, fg_color="transparent")
        f1.pack(pady=5)
        ctk.CTkButton(f1, text=self.t("1. Select Display Image", "1. اختر صورة العرض"), command=self.pick_web_img).pack(side="left", padx=10)
        self.web_img_lbl = ctk.CTkLabel(f1, text=self.t("No image selected", "لم يتم الاختيار"))
        self.web_img_lbl.pack(side="left")
        f2 = ctk.CTkFrame(self.tab_web, fg_color="transparent")
        f2.pack(pady=5)
        ctk.CTkButton(f2, text=self.t("2. Select Secret File", "2. اختر الملف السري"), command=self.pick_web_sec).pack(side="left", padx=10)
        self.web_sec_lbl = ctk.CTkLabel(f2, text=self.t("No file selected", "لم يتم الاختيار"))
        self.web_sec_lbl.pack(side="left")
        self.web_url = ctk.CTkEntry(self.tab_web, placeholder_text=self.t("Redirect URL (Optional)", "رابط توجيه (اختياري)"), width=400)
        self.web_url.pack(pady=8)
        self.enable_paste(self.web_url)
        self.web_pwd = ctk.CTkEntry(self.tab_web, placeholder_text=self.t("Password (Optional)", "كلمة المرور (اختياري)"), show="*", width=250)
        self.web_pwd.pack(pady=8)
        self.enable_paste(self.web_pwd)
        f3 = ctk.CTkFrame(self.tab_web, fg_color="transparent")
        f3.pack(pady=15)
        ctk.CTkButton(f3, text=self.t("Create Web Wrapper", "إنشاء حاوية ويب"), command=self.run_web_wrap).pack(side="left", padx=10)
        ctk.CTkButton(f3, text=self.t("Reset / Clear", "مسح / تراجع"), fg_color="#a83232", hover_color="#802020", command=self.reset_web).pack(side="left", padx=10)

    def reset_web(self):
        self.web_img_path, self.web_sec_path = "", ""
        self.web_img_lbl.configure(text=self.t("No image selected", "لم يتم الاختيار"))
        self.web_sec_lbl.configure(text=self.t("No file selected", "لم يتم الاختيار"))
        self.web_url.delete(0, "end")
        self.web_pwd.delete(0, "end")

    def pick_web_img(self):
        p = filedialog.askopenfilename(initialdir=os.path.expanduser("~/Desktop"))
        if p:
            self.web_img_path = p
            self.web_img_lbl.configure(text=os.path.basename(p))

    def pick_web_sec(self):
        p = filedialog.askopenfilename(initialdir=os.path.expanduser("~/Desktop"))
        if p:
            self.web_sec_path = p
            self.web_sec_lbl.configure(text=os.path.basename(p))

    def run_web_wrap(self):
        if not self.web_img_path or not self.web_sec_path:
            messagebox.showerror("Error", self.t("Select image and secret file!", "اختر الصورة والملف السري!"))
            return
        out = filedialog.asksaveasfilename(initialdir=os.path.expanduser("~/Desktop"), defaultextension=".html")
        if out:
            try:
                stego_engine.create_web_wrapper(self.web_img_path, self.web_sec_path, out, self.web_url.get().strip(), self.web_pwd.get() or None)
                messagebox.showinfo("Success", self.t("Created!", "تم الإنشاء!"))
            except Exception as e: messagebox.showerror("Error", str(e))
