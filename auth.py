# auth.py - Login and Registration UI

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import hashlib

import database as db
from styles import FONTS, COLORS


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


class AuthWindow:
    """Standalone login/register window. Calls on_success(user_row) on login."""

    def __init__(self, root: tk.Tk, on_success):
        self.root = root
        self.on_success = on_success
        self.root.title("Smart Study Planner Pro — Login")
        self.root.geometry("900x600")
        self.root.resizable(False, False)
        self._center_window(900, 600)

        self.showing_register = False
        self._build_ui()

    def _center_window(self, w, h):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=BOTH, expand=True)

        # Left decorative panel
        left = tk.Frame(self.main_frame, bg="#4f46e5", width=400)
        left.pack(side=LEFT, fill=BOTH)
        left.pack_propagate(False)

        # Left panel content
        tk.Label(
            left, text="📖", font=("Segoe UI", 52),
            bg="#4f46e5", fg="white"
        ).pack(pady=(80, 10))

        tk.Label(
            left, text="Smart Study\nPlanner Pro",
            font=("Segoe UI", 22, "bold"), bg="#4f46e5", fg="white",
            justify=CENTER
        ).pack(pady=5)

        tk.Label(
            left, text="Your AI-powered academic\ncompanion for success",
            font=("Segoe UI", 11), bg="#4f46e5", fg="#c7d2fe",
            justify=CENTER
        ).pack(pady=10)

        # Feature bullets
        features = ["📊 Smart Dashboard", "📅 Auto Timetable", "📈 Progress Tracker", "🔔 Exam Reminders"]
        for f in features:
            tk.Label(
                left, text=f, font=("Segoe UI", 10),
                bg="#4f46e5", fg="#e0e7ff"
            ).pack(pady=3)

        # Right login/register panel
        self.right = tk.Frame(self.main_frame, bg="#0f1117")
        self.right.pack(side=LEFT, fill=BOTH, expand=True)

        self._build_login_form()

    def _clear_right(self):
        for w in self.right.winfo_children():
            w.destroy()

    def _build_login_form(self):
        self._clear_right()
        self.showing_register = False

        card = tk.Frame(self.right, bg="#1a1d2e", padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor=CENTER)

        tk.Label(card, text="Welcome Back 👋", font=("Segoe UI", 20, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W)
        tk.Label(card, text="Sign in to your account", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W, pady=(2, 20))

        # Username
        tk.Label(card, text="Username", font=("Segoe UI", 10, "bold"),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.login_user = ttk.Entry(card, width=32, font=("Segoe UI", 11), bootstyle="dark")
        self.login_user.pack(pady=(4, 14), ipady=6)
        self.login_user.insert(0, "")

        # Password
        tk.Label(card, text="Password", font=("Segoe UI", 10, "bold"),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        pw_frame = tk.Frame(card, bg="#1a1d2e")
        pw_frame.pack(pady=(4, 20))
        self.login_pass = ttk.Entry(pw_frame, width=27, font=("Segoe UI", 11),
                                    show="•", bootstyle="dark")
        self.login_pass.pack(side=LEFT, ipady=6)
        self.show_pass_var = tk.BooleanVar()
        ttk.Checkbutton(
            pw_frame, text="👁", variable=self.show_pass_var,
            command=self._toggle_login_pass, bootstyle="round-toggle"
        ).pack(side=LEFT, padx=(6, 0))

        # Login button
        login_btn = tk.Button(
            card, text="  Sign In  →", font=("Segoe UI", 11, "bold"),
            bg="#4f46e5", fg="white", relief=FLAT, cursor="hand2",
            padx=20, pady=10,
            command=self._do_login,
            activebackground="#6366f1", activeforeground="white"
        )
        login_btn.pack(fill=X, pady=(0, 10))
        login_btn.bind("<Enter>", lambda e: login_btn.config(bg="#6366f1"))
        login_btn.bind("<Leave>", lambda e: login_btn.config(bg="#4f46e5"))

        tk.Label(card, text="Don't have an account?", font=("Segoe UI", 9),
                 bg="#1a1d2e", fg="#64748b").pack()
        reg_btn = tk.Button(
            card, text="Create Account", font=("Segoe UI", 10, "bold"),
            bg="#1a1d2e", fg="#818cf8", relief=FLAT, cursor="hand2",
            command=self._build_register_form
        )
        reg_btn.pack()

        self.login_user.focus()
        self.root.bind("<Return>", lambda e: self._do_login())

    def _toggle_login_pass(self):
        self.login_pass.config(show="" if self.show_pass_var.get() else "•")

    def _build_register_form(self):
        self._clear_right()
        self.showing_register = True

        card = tk.Frame(self.right, bg="#1a1d2e", padx=40, pady=35)
        card.place(relx=0.5, rely=0.5, anchor=CENTER)

        tk.Label(card, text="Create Account 🎓", font=("Segoe UI", 20, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W)
        tk.Label(card, text="Start your study journey today", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W, pady=(2, 18))

        # Username
        tk.Label(card, text="Username", font=("Segoe UI", 10, "bold"),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.reg_user = ttk.Entry(card, width=32, font=("Segoe UI", 11), bootstyle="dark")
        self.reg_user.pack(pady=(4, 12), ipady=6)

        # Password
        tk.Label(card, text="Password", font=("Segoe UI", 10, "bold"),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.reg_pass = ttk.Entry(card, width=32, font=("Segoe UI", 11),
                                  show="•", bootstyle="dark")
        self.reg_pass.pack(pady=(4, 12), ipady=6)

        # Confirm password
        tk.Label(card, text="Confirm Password", font=("Segoe UI", 10, "bold"),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.reg_confirm = ttk.Entry(card, width=32, font=("Segoe UI", 11),
                                     show="•", bootstyle="dark")
        self.reg_confirm.pack(pady=(4, 18), ipady=6)

        reg_btn = tk.Button(
            card, text="  Create Account  →", font=("Segoe UI", 11, "bold"),
            bg="#10b981", fg="white", relief=FLAT, cursor="hand2",
            padx=20, pady=10,
            command=self._do_register,
            activebackground="#34d399", activeforeground="white"
        )
        reg_btn.pack(fill=X, pady=(0, 10))
        reg_btn.bind("<Enter>", lambda e: reg_btn.config(bg="#34d399"))
        reg_btn.bind("<Leave>", lambda e: reg_btn.config(bg="#10b981"))

        tk.Label(card, text="Already have an account?", font=("Segoe UI", 9),
                 bg="#1a1d2e", fg="#64748b").pack()
        back_btn = tk.Button(
            card, text="Sign In Instead", font=("Segoe UI", 10, "bold"),
            bg="#1a1d2e", fg="#818cf8", relief=FLAT, cursor="hand2",
            command=self._build_login_form
        )
        back_btn.pack()

        self.reg_user.focus()

    def _do_login(self):
        username = self.login_user.get().strip()
        password = self.login_pass.get().strip()

        if not username or not password:
            messagebox.showwarning("Validation", "Please enter both username and password.", parent=self.root)
            return

        user = db.get_user(username)
        if user is None:
            messagebox.showerror("Login Failed", "Username not found. Please register first.", parent=self.root)
            return

        if user["password"] != hash_password(password):
            messagebox.showerror("Login Failed", "Incorrect password. Please try again.", parent=self.root)
            return

        self.on_success(user)

    def _do_register(self):
        username = self.reg_user.get().strip()
        password = self.reg_pass.get().strip()
        confirm = self.reg_confirm.get().strip()

        if not username or not password or not confirm:
            messagebox.showwarning("Validation", "All fields are required.", parent=self.root)
            return

        if len(username) < 3:
            messagebox.showwarning("Validation", "Username must be at least 3 characters.", parent=self.root)
            return

        if len(password) < 6:
            messagebox.showwarning("Validation", "Password must be at least 6 characters.", parent=self.root)
            return

        if password != confirm:
            messagebox.showerror("Validation", "Passwords do not match.", parent=self.root)
            return

        success = db.create_user(username, hash_password(password))
        if success:
            messagebox.showinfo("Success", f"Account created for '{username}'!\nYou can now sign in.", parent=self.root)
            self._build_login_form()
        else:
            messagebox.showerror("Error", "Username already exists. Please choose another.", parent=self.root)
