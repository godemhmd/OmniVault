import customtkinter as ctk
from tkinter import messagebox
import auth

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class OmniVaultBase(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("OmniVault - Universal Encryption & Steganography Tool")
        self.geometry("850x620")
        self.resizable(False, False)
        self.show_auth_screen()

    def show_auth_screen(self):
        self.auth_frame = ctk.CTkFrame(self)
        self.auth_frame.pack(fill="both", expand=True, padx=40, pady=40)

        first_run = auth.is_first_run()
        title_text = "Create Master Password" if first_run else "Unlock OmniVault"
        
        ctk.CTkLabel(self.auth_frame, text=title_text, font=("Arial", 24, "bold")).pack(pady=(60, 20))
        
        self.pwd_entry = ctk.CTkEntry(self.auth_frame, placeholder_text="Enter Password", show="*", width=300, height=40)
        self.pwd_entry.pack(pady=10)

        if first_run:
            self.confirm_entry = ctk.CTkEntry(self.auth_frame, placeholder_text="Confirm Password", show="*", width=300, height=40)
            self.confirm_entry.pack(pady=10)
            btn_text = "Save & Start"
        else:
            btn_text = "Unlock"

        ctk.CTkButton(self.auth_frame, text=btn_text, width=200, height=40, command=self.handle_auth).pack(pady=20)

    def handle_auth(self):
        pwd = self.pwd_entry.get()
        if not pwd:
            messagebox.showerror("Error", "Password cannot be empty!")
            return

        if auth.is_first_run():
            confirm = self.confirm_entry.get()
            if pwd != confirm:
                messagebox.showerror("Error", "Passwords do not match!")
                return
            auth.setup_password(pwd)
            messagebox.showinfo("Success", "Master password saved securely!")
            self.auth_frame.destroy()
            self.build_main_ui()
        else:
            if auth.verify_password(pwd):
                self.auth_frame.destroy()
                self.build_main_ui()
            else:
                messagebox.showerror("Access Denied", "Incorrect password!")

    def build_main_ui(self):
        pass
