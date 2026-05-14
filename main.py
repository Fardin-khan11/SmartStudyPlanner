import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

import database as db
from styles import DARK_THEME, LIGHT_THEME, SIDEBAR_ITEMS


class SmartStudyApp:
    """Root application controller with sidebar navigation."""

    def __init__(self):
        db.initialize_database()

        self.dark_mode = True
        self.current_user = None
        self.current_page = None
        self.page_frames = {}

        # Bootstrap root with dark theme
        self.root = ttk.Window(themename=DARK_THEME)
        self.root.title("Smart Study Planner Pro")
        self.root.geometry("1450x900")
        self.root.minsize(1300, 850)
        self._center_window(1200, 750)

        # Show auth window first
        self._show_auth()
        self.root.mainloop()

    def _center_window(self, w, h):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    # ─────────────────────────── AUTH ──────────────────────────────────────

    def _show_auth(self):
        from auth import AuthWindow
        AuthWindow(self.root, self._on_login_success)

    def _on_login_success(self, user):
        self.current_user = dict(user)
        # Destroy all auth widgets
        for w in self.root.winfo_children():
            w.destroy()
        self._build_main_ui()
        self.root.geometry("1400x820")
        self._center_window(1200, 750)
        self._navigate("dashboard")
        self._check_exam_alerts()

    # ─────────────────────────── MAIN UI ───────────────────────────────────

    def _build_main_ui(self):
        self.root.configure(bg="#0f1117")

        # Outer horizontal layout
        self.outer_frame = tk.Frame(self.root, bg="#0f1117")
        self.outer_frame.pack(fill=BOTH, expand=True)

        # Sidebar
        self.sidebar = tk.Frame(self.outer_frame, bg="#1a1d2e", width=220)
        self.sidebar.pack(side=LEFT, fill=Y)
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        # Content area
        self.content_area = tk.Frame(self.outer_frame, bg="#0f1117")
        self.content_area.pack(side=LEFT, fill=BOTH, expand=True)

        # Pre-build all pages
        self._init_pages()

    def _build_sidebar(self):
        # App logo
        logo_frame = tk.Frame(self.sidebar, bg="#4f46e5", pady=20)
        logo_frame.pack(fill=X)

        tk.Label(
            logo_frame, text="📖", font=("Segoe UI", 24),
            bg="#4f46e5", fg="white"
        ).pack()
        tk.Label(
            logo_frame, text="Study Planner Pro",
            font=("Segoe UI", 12, "bold"), bg="#4f46e5", fg="white"
        ).pack()
        tk.Label(
            logo_frame, text="AI-Powered Learning",
            font=("Segoe UI", 9), bg="#4f46e5", fg="#c7d2fe"
        ).pack()

        # User info
        user_frame = tk.Frame(self.sidebar, bg="#252842", pady=10, padx=16)
        user_frame.pack(fill=X, pady=(0, 10))

        tk.Label(user_frame, text="👤", font=("Segoe UI", 16),
                 bg="#252842", fg="#94a3b8").pack(side=LEFT, padx=(0, 8))
        tk.Label(user_frame, text=self.current_user["username"],
                 font=("Segoe UI", 11, "bold"), bg="#252842", fg="#e2e8f0").pack(side=LEFT)

        # Navigation items
        self.nav_buttons = {}
        for item in SIDEBAR_ITEMS:
            btn = self._make_nav_button(item)
            self.nav_buttons[item["page"]] = btn

        # Spacer
        tk.Frame(self.sidebar, bg="#1a1d2e").pack(fill=Y, expand=True)

        # Bottom controls
        separator = tk.Frame(self.sidebar, bg="#2d3148", height=1)
        separator.pack(fill=X, padx=16, pady=10)

        # Theme toggle
        self.theme_btn = tk.Button(
            self.sidebar,
            text="☀️  Light Mode",
            font=("Segoe UI", 10),
            bg="#1a1d2e", fg="#94a3b8",
            relief=FLAT, anchor=W,
            padx=20, pady=10,
            cursor="hand2",
            command=self._toggle_theme,
            activebackground="#252842"
        )
        self.theme_btn.pack(fill=X)
        self.theme_btn.bind("<Enter>", lambda e: self.theme_btn.config(bg="#252842"))
        self.theme_btn.bind("<Leave>", lambda e: self.theme_btn.config(bg="#1a1d2e"))

        # Logout
        logout_btn = tk.Button(
            self.sidebar,
            text="🚪  Logout",
            font=("Segoe UI", 10),
            bg="#1a1d2e", fg="#ef4444",
            relief=FLAT, anchor=W,
            padx=20, pady=10,
            cursor="hand2",
            command=self._logout,
            activebackground="#252842"
        )
        logout_btn.pack(fill=X)
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg="#252842"))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg="#1a1d2e"))

        # Version
        tk.Label(self.sidebar, text="v1.0.0  •  © 2024",
                 font=("Segoe UI", 8), bg="#1a1d2e", fg="#374151").pack(pady=(8, 12))

    def _make_nav_button(self, item):
        btn = tk.Button(
            self.sidebar,
            text=f"  {item['icon']}  {item['name']}",
            font=("Segoe UI", 11),
            bg="#1a1d2e",
            fg="#94a3b8",
            relief=FLAT,
            anchor=W,
            padx=10,
            pady=12,
            cursor="hand2",
            command=lambda p=item["page"]: self._navigate(p),
            activebackground="#252842",
            activeforeground="#e2e8f0"
        )
        btn.pack(fill=X, padx=8, pady=2)

        btn.bind("<Enter>", lambda e, b=btn: self._nav_hover(b, True))
        btn.bind("<Leave>", lambda e, b=btn: self._nav_hover(b, False))

        return btn

    def _nav_hover(self, btn, entering):
        page = None
        for p, b in self.nav_buttons.items():
            if b == btn:
                page = p
                break
        if page == self.current_page:
            return
        btn.config(bg="#252842" if entering else "#1a1d2e",
                   fg="#e2e8f0" if entering else "#94a3b8")

    def _set_active_nav(self, page):
        for p, btn in self.nav_buttons.items():
            if p == page:
                btn.config(bg="#4f46e5", fg="white")
            else:
                btn.config(bg="#1a1d2e", fg="#94a3b8")

    # ─────────────────────────── PAGE MANAGEMENT ───────────────────────────

    def _init_pages(self):
        """Lazy-import and create all page frames."""
        from dashboard import DashboardPage
        from subjects import SubjectsPage
        from timetable import TimetablePage
        from progress import ProgressPage
        from reminder import ReminderPage

        self.page_frames["dashboard"] = DashboardPage(self.content_area, self.current_user)
        self.page_frames["subjects"] = SubjectsPage(self.content_area, self.current_user)
        self.page_frames["timetable"] = TimetablePage(self.content_area, self.current_user)
        self.page_frames["progress"] = ProgressPage(self.content_area, self.current_user)
        self.page_frames["reminder"] = ReminderPage(self.content_area, self.current_user)

        # Place all in the same area; only one visible at a time
        for frame in self.page_frames.values():
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

    def _navigate(self, page: str):
        if page not in self.page_frames:
            return

        # Raise the target frame
        self.page_frames[page].lift()
        self.root.update_idletasks()
        self.current_page = page
        self._set_active_nav(page)

        # Refresh page data if it has a refresh method
        frame = self.page_frames[page]
        if hasattr(frame, "refresh"):
            frame.refresh()

    # ─────────────────────────── THEME TOGGLE ──────────────────────────────

    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            ttk.Style().theme_use(DARK_THEME)
            self.theme_btn.config(text="☀️  Light Mode")
        else:
            ttk.Style().theme_use(LIGHT_THEME)
            self.theme_btn.config(text="🌙  Dark Mode")

    # ─────────────────────────── LOGOUT ────────────────────────────────────

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=self.root):
            self.current_user = None
            for w in self.root.winfo_children():
                w.destroy()
            self.page_frames.clear()
            self._show_auth()
            self.root.geometry("900x600")
            self._center_window(900, 600)

    # ─────────────────────────── EXAM ALERTS ───────────────────────────────

    def _check_exam_alerts(self):
        """Show popup if exams are within 3 days."""
        subjects = db.get_subjects(self.current_user["id"])
        urgent = [
            s for s in subjects
            if s["exam_date"] and 0 <= db.get_connection().execute(
                "SELECT julianday(?) - julianday('now')", (s["exam_date"],)
            ).fetchone()[0] <= 3
        ]
        # Simpler approach
        import utils as u
        urgent = [s for s in subjects if s["exam_date"] and 0 <= u.days_until(s["exam_date"]) <= 3]

        if urgent:
            names = ", ".join(s["subject_name"] for s in urgent)
            messagebox.showwarning(
                "⚠️ Urgent Exam Alert!",
                f"You have exams in 3 days or less!\n\nSubjects: {names}\n\nGood luck studying! 🎓",
                parent=self.root
            )


if __name__ == "__main__":
    SmartStudyApp()
