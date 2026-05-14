# utils.py - Shared utility functions

import tkinter as tk
from tkinter import messagebox
from datetime import datetime, date
import random
from styles import MOTIVATIONAL_QUOTES


def get_greeting(username: str) -> str:
    """Return a time-based greeting."""
    hour = datetime.now().hour
    if hour < 12:
        period = "Good Morning"
        emoji = "☀️"
    elif hour < 17:
        period = "Good Afternoon"
        emoji = "🌤️"
    else:
        period = "Good Evening"
        emoji = "🌙"
    return f"{emoji}  {period}, {username}!"


def get_random_quote() -> str:
    return random.choice(MOTIVATIONAL_QUOTES)


def days_until(date_str: str) -> int:
    """Return number of days until a date string (YYYY-MM-DD)."""
    try:
        target = datetime.strptime(date_str, "%Y-%m-%d").date()
        delta = (target - date.today()).days
        return delta
    except Exception:
        return 999


def format_date(date_str: str) -> str:
    """Format YYYY-MM-DD to DD/MM/YYYY."""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d %b %Y")
    except Exception:
        return date_str or "—"


def today_str() -> str:
    return date.today().strftime("%Y-%m-%d")


def confirm_action(parent, message: str) -> bool:
    return messagebox.askyesno("Confirm", message, parent=parent)


def show_info(parent, message: str, title="Info"):
    messagebox.showinfo(title, message, parent=parent)


def show_error(parent, message: str, title="Error"):
    messagebox.showerror(title, message, parent=parent)


def show_warning(parent, message: str, title="Warning"):
    messagebox.showwarning(title, message, parent=parent)


def make_scrollable_frame(parent, bg_color="#1a1d2e"):
    """Return (outer_frame, canvas, scrollable_inner_frame)."""
    outer = tk.Frame(parent, bg=bg_color)
    canvas = tk.Canvas(outer, bg=bg_color, highlightthickness=0)
    scrollbar = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg_color)

    inner.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Mouse wheel binding
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind_all("<MouseWheel>", _on_mousewheel)

    return outer, canvas, inner


def difficulty_color(difficulty: str) -> str:
    mapping = {
        "Easy": "#10b981",
        "Medium": "#f59e0b",
        "Hard": "#ef4444",
    }
    return mapping.get(difficulty, "#94a3b8")


def status_color(status: str) -> str:
    mapping = {
        "Completed": "#10b981",
        "Pending": "#f59e0b",
        "In Progress": "#4f46e5",
        "Cancelled": "#ef4444",
    }
    return mapping.get(status, "#94a3b8")


def priority_color(priority: str) -> str:
    mapping = {
        "High": "#ef4444",
        "Medium": "#f59e0b",
        "Low": "#10b981",
    }
    return mapping.get(priority, "#94a3b8")
