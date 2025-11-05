# gui/login.py
import customtkinter as ctk
from tkinter import messagebox
from api import client
from gui.admin_dashboard import show_admin_dashboard
from gui.technician_dashboard import show_technician_dashboard

def show_login_window():
    def attempt_login():
        username = username_entry.get()
        password = password_entry.get()
        try:
            user = client.login(username, password)
            login_window.destroy()
            if user["role"] == "admin":
                show_admin_dashboard(user["username"])
            elif user["role"] == "technician":
                show_technician_dashboard(user["username"])
            else:
                messagebox.showerror("Access Denied", f"Unknown role: {user['role']}")
        except Exception as e:
            messagebox.showerror("Login Failed", str(e))

    ctk.set_appearance_mode("light")  # Optional
    ctk.set_default_color_theme("blue")  # Or remove this line

    login_window = ctk.CTk()
   
    login_window.title("Login - phonebook")
    

    # PAYDECK Title
    title = ctk.CTkLabel(login_window, text="Login - phonebook", font=ctk.CTkFont(size=24, weight="bold"))
    title.pack(pady=(60, 20))

    # Username
    username_entry = ctk.CTkEntry(login_window, placeholder_text="Username", width=250)
    username_entry.pack(pady=10)

    # Password
    password_entry = ctk.CTkEntry(login_window, placeholder_text="Password", show="*", width=250)
    password_entry.pack(pady=10)

    # Login Button
    login_button = ctk.CTkButton(login_window, text="Login", width=250, command=attempt_login)
    login_button.pack(pady=20)
    
    login_window.after(100, lambda: login_window.state("zoomed"))

    login_window.mainloop()
