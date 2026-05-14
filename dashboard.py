# dashboard.py - Dashboard Page

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from datetime import datetime

import database as db
import utils


class DashboardPage(tk.Frame):
    """Main dashboard with stats cards and analytics."""

    CARD_CONFIGS = [
        {"label": "Total Subjects", "icon": "📚", "bg": "#4f46e5", "key": "subjects"},
        {"label": "Upcoming Exams", "icon": "📅", "bg": "#7c3aed", "key": "exams"},
        {"label": "Completed Tasks", "icon": "✅", "bg": "#10b981", "key": "completed"},
        {"label": "Pending Tasks",   "icon": "⏳", "bg": "#f59e0b", "key": "pending"},
        {"label": "Progress %",      "icon": "📊", "bg": "#06b6d4", "key": "progress"},
        {"label": "Study Streak",    "icon": "🔥", "bg": "#ef4444", "key": "streak"},
    ]

    def __init__(self, parent, user, **kwargs):
        super().__init__(parent, bg="#0f1117", **kwargs)
        self.user = user
        self.card_value_labels = {}
        self._build()

    def _build(self):
        # Header
        header = tk.Frame(self, bg="#0f1117")
        header.pack(fill=X, padx=30, pady=(28, 0))

        greeting = utils.get_greeting(self.user["username"])
        tk.Label(
            header, text=greeting,
            font=("Segoe UI", 22, "bold"),
            bg="#0f1117", fg="#e2e8f0"
        ).pack(side=LEFT)

        date_str = datetime.now().strftime("%A, %d %B %Y")
        tk.Label(
            header, text=date_str,
            font=("Segoe UI", 11),
            bg="#0f1117", fg="#64748b"
        ).pack(side=RIGHT, anchor=S)

        # Subtitle
        tk.Label(
            self, text="Here's your academic overview for today.",
            font=("Segoe UI", 11), bg="#0f1117", fg="#64748b"
        ).pack(anchor=W, padx=30, pady=(4, 20))

        # Separator line
        sep = tk.Frame(self, bg="#2d3148", height=1)
        sep.pack(fill=X, padx=30, pady=(0, 20))

        # Stats cards grid
        cards_outer = tk.Frame(self, bg="#0f1117")
        cards_outer.pack(fill=X, padx=30)

        for i, cfg in enumerate(self.CARD_CONFIGS):
            col = i % 3
            row = i // 3
            card = self._make_stat_card(cards_outer, cfg)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            cards_outer.columnconfigure(col, weight=1)

        # Second section: quote + recent activity
        bottom = tk.Frame(self, bg="#0f1117")
        bottom.pack(fill=BOTH, expand=True, padx=30, pady=20)

        self._build_quote_card(bottom)
        self._build_activity_card(bottom)

        # Load data
        self.refresh()

    def _make_stat_card(self, parent, cfg):
        """Create a colorful stat card and register its value label."""
        card = tk.Frame(parent, bg=cfg["bg"], padx=20, pady=18, cursor="hand2")

        # Top row: icon + label
        top = tk.Frame(card, bg=cfg["bg"])
        top.pack(fill=X)
        tk.Label(top, text=cfg["icon"], font=("Segoe UI", 22),
                 bg=cfg["bg"], fg="white").pack(side=LEFT)

        # Value (big number)
        val_lbl = tk.Label(card, text="—", font=("Segoe UI", 28, "bold"),
                           bg=cfg["bg"], fg="white")
        val_lbl.pack(anchor=W, pady=(8, 2))
        self.card_value_labels[cfg["key"]] = val_lbl

        # Label text
        tk.Label(card, text=cfg["label"], font=("Segoe UI", 10),
                 bg=cfg["bg"], fg="rgba(255,255,255,0.75)" if False else "#d1d5db"
                 ).pack(anchor=W)

        # Subtle bottom bar
        accent = tk.Frame(card, bg="white", height=3)
        accent.pack(fill=X, side=BOTTOM, pady=(10, 0))

        return card

    def _build_quote_card(self, parent):
        card = tk.Frame(parent, bg="#1a1d2e", padx=24, pady=20)
        card.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 10))

        tk.Label(card, text="💡  Daily Motivation", font=("Segoe UI", 12, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W, pady=(0, 10))

        sep = tk.Frame(card, bg="#4f46e5", height=2, width=40)
        sep.pack(anchor=W, pady=(0, 12))

        self.quote_label = tk.Label(
            card, text=utils.get_random_quote(),
            font=("Segoe UI", 11, "italic"),
            bg="#1a1d2e", fg="#94a3b8",
            wraplength=320, justify=LEFT
        )
        self.quote_label.pack(anchor=W)

        refresh_btn = tk.Button(
            card, text="↻  New Quote", font=("Segoe UI", 9),
            bg="#252842", fg="#818cf8", relief=FLAT, cursor="hand2",
            padx=10, pady=4,
            command=lambda: self.quote_label.config(text=utils.get_random_quote())
        )
        refresh_btn.pack(anchor=W, pady=(14, 0))

    def _build_activity_card(self, parent):
        card = tk.Frame(parent, bg="#1a1d2e", padx=24, pady=20)
        card.pack(side=LEFT, fill=BOTH, expand=True, padx=(10, 0))

        tk.Label(card, text="📋  Recent Tasks", font=("Segoe UI", 12, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W, pady=(0, 10))

        sep = tk.Frame(card, bg="#10b981", height=2, width=40)
        sep.pack(anchor=W, pady=(0, 12))

        self.activity_frame = tk.Frame(card, bg="#1a1d2e")
        self.activity_frame.pack(fill=BOTH, expand=True)

    def _populate_activity(self):
        for w in self.activity_frame.winfo_children():
            w.destroy()

        tasks = db.get_tasks(self.user["id"])
        recent = list(tasks)[-5:][::-1]  # last 5

        if not recent:
            tk.Label(
                self.activity_frame,
                text="No tasks yet. Add tasks in the Progress tab!",
                font=("Segoe UI", 10), bg="#1a1d2e", fg="#64748b"
            ).pack(anchor=W)
            return

        for task in recent:
            row = tk.Frame(self.activity_frame, bg="#252842", pady=6, padx=10)
            row.pack(fill=X, pady=3)

            status_color = utils.status_color(task["status"])
            dot = tk.Frame(row, bg=status_color, width=8, height=8)
            dot.pack(side=LEFT, padx=(0, 8))
            dot.pack_propagate(False)

            tk.Label(row, text=task["task_name"], font=("Segoe UI", 10),
                     bg="#252842", fg="#e2e8f0").pack(side=LEFT)

            tk.Label(row, text=task["status"], font=("Segoe UI", 9),
                     bg="#252842", fg=status_color).pack(side=RIGHT)

    def refresh(self):
        """Reload all stats from database."""
        uid = self.user["id"]
        subjects = db.get_subjects(uid)
        total, completed, pending = db.get_task_stats(uid)

        # Upcoming exams (within 30 days)
        upcoming = sum(
            1 for s in subjects
            if s["exam_date"] and 0 <= utils.days_until(s["exam_date"]) <= 30
        )

        progress_pct = 0
        if total > 0:
            progress_pct = round((completed / total) * 100)

        self.card_value_labels["subjects"].config(text=str(len(subjects)))
        self.card_value_labels["exams"].config(text=str(upcoming))
        self.card_value_labels["completed"].config(text=str(completed))
        self.card_value_labels["pending"].config(text=str(pending))
        self.card_value_labels["progress"].config(text=f"{progress_pct}%")
        self.card_value_labels["streak"].config(text="7 days")

        self._populate_activity()
