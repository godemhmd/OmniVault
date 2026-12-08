import customtkinter as ctk
from tkinter import messagebox
import arabic_reshaper
from bidi.algorithm import get_display
import auth

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))

class OmniVaultBase(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.lang = "EN"
        self.title("OmniVault - Universal Encryption & Steganography Tool")
        self.geometry("860x640")
        self.resizable(False, False)
        self.show_auth_screen()

    def t(self, en_text: str, ar_text: str) -> str:
        return ar(ar_text) if self.lang == "AR" else en_text

    def show_auth_screen(self):
        for w in self.winfo_children(): w.destroy()
        self.auth_frame = ctk.CTkFrame(self)
        self.auth_frame.pack(fill="both", expand=True, padx=40, pady=40)
        btn_lang = ar("عربي") if self.lang == "EN" else "English"
        ctk.CTkButton(self.auth_frame, text=btn_lang, width=80, command=self.toggle_auth_lang).pack(anchor="ne", padx=15, pady=15)
        first_run = auth.is_first_run()
        title_txt = self.t("Create Master Password", "إنشاء كلمة المرور الرئيسية") if first_run else self.t("Unlock OmniVault", "فتح خزنة OmniVault")
        ctk.CTkLabel(self.auth_frame, text=title_txt, font=("Arial", 22, "bold")).pack(pady=(40, 20))
        self.pwd_entry = ctk.CTkEntry(self.auth_frame, placeholder_text=self.t("Enter Password", "أدخل كلمة المرور"), show="*", width=300, height=40)
        self.pwd_entry.pack(pady=10)
        self.pwd_entry.bind("<Return>", lambda e: self.handle_auth())
        self.pwd_entry.bind("<KP_Enter>", lambda e: self.handle_auth())
        self.pwd_entry.focus()
        if first_run:
            self.confirm_entry = ctk.CTkEntry(self.auth_frame, placeholder_text=self.t("Confirm Password", "تأكيد كلمة المرور"), show="*", width=300, height=40)
            self.confirm_entry.pack(pady=10)
            self.confirm_entry.bind("<Return>", lambda e: self.handle_auth())
            btn_txt = self.t("Save & Start", "حفظ وبدء التشغيل")
        else:
            btn_txt = self.t("Unlock", "فتح الأداة")
        ctk.CTkButton(self.auth_frame, text=btn_txt, width=200, height=40, command=self.handle_auth).pack(pady=20)

    def toggle_auth_lang(self):
        self.lang = "AR" if self.lang == "EN" else "EN"
        self.show_auth_screen()

    def handle_auth(self):
        pwd = self.pwd_entry.get()
        if not pwd:
            messagebox.showerror("Error", self.t("Password cannot be empty!", "كلمة المرور فارغة!"))
            return
        if auth.is_first_run():
            if pwd != self.confirm_entry.get():
                messagebox.showerror("Error", self.t("Passwords do not match!", "كلمات المرور غير متطابقة!"))
                return
            auth.setup_password(pwd)
            messagebox.showinfo("Success", self.t("Master password saved!", "تم حفظ كلمة المرور!"))
            self.auth_frame.destroy()
            self.build_main_ui()
        else:
            if auth.verify_password(pwd):
                self.auth_frame.destroy()
                self.build_main_ui()
            else:
                messagebox.showerror("Access Denied", self.t("Incorrect password!", "كلمة المرور خاطئة!"))

    def build_main_ui(self):
        pass
