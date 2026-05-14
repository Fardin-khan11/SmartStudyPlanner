# reminder.py - Reminder System Page

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkcalendar import DateEntry
from datetime import date, datetime, timedelta
import threading
import time

import database as db
import utils


REMINDER_COLS = ("ID", "Title", "Date", "Time", "Status")


class ReminderPage(tk.Frame):
    """Reminder management with automated popup alerts."""

    def __init__(self, parent, user, **kwargs):
        super().__init__(parent, bg="#0f1117", **kwargs)
        self.user = user
        self.selected_id = None
        self._build()
        self.load_reminders()
        self._start_reminder_thread()

    def _build(self):
        # Header
        header = tk.Frame(self, bg="#0f1117")
        header.pack(fill=X, padx=30, pady=(28, 0))
        tk.Label(header, text="🔔  Reminders & Alerts",
                 font=("Segoe UI", 20, "bold"),
                 bg="#0f1117", fg="#e2e8f0").pack(side=LEFT)

        tk.Label(self, text="Set exam reminders and study alerts. Never miss a deadline.",
                 font=("Segoe UI", 10), bg="#0f1117", fg="#64748b").pack(anchor=W, padx=30, pady=(4, 16))

        sep = tk.Frame(self, bg="#2d3148", height=1)
        sep.pack(fill=X, padx=30, pady=(0, 16))

        # Upcoming exam alerts
        self._build_exam_alerts()

        # Main content
        content = tk.Frame(self, bg="#0f1117")
        content.pack(fill=BOTH, expand=True, padx=30, pady=(0, 20))

        # Left form
        form_card = tk.Frame(content, bg="#1a1d2e", padx=24, pady=22, width=290)
        form_card.pack(side=LEFT, fill=Y, padx=(0, 16))
        form_card.pack_propagate(False)
        self._build_form(form_card)

        # Right table
        right = tk.Frame(content, bg="#0f1117")
        right.pack(side=LEFT, fill=BOTH, expand=True)
        self._build_table(right)

    def _build_exam_alerts(self):
        """Show automatic exam countdown alerts."""
        subjects = db.get_subjects(self.user["id"])
        upcoming = [
            s for s in subjects
            if s["exam_date"] and 0 <= utils.days_until(s["exam_date"]) <= 14
        ]

        if not upcoming:
            return

        alerts_frame = tk.Frame(self, bg="#0f1117")
        alerts_frame.pack(fill=X, padx=30, pady=(0, 16))

        tk.Label(alerts_frame, text="⚠️  Upcoming Exams (within 2 weeks)",
                 font=("Segoe UI", 11, "bold"), bg="#0f1117", fg="#f59e0b").pack(anchor=W, pady=(0, 8))

        row = tk.Frame(alerts_frame, bg="#0f1117")
        row.pack(fill=X)

        for s in upcoming[:4]:
            days = utils.days_until(s["exam_date"])
            bg_color = "#ef4444" if days <= 3 else "#f59e0b" if days <= 7 else "#4f46e5"
            card = tk.Frame(row, bg=bg_color, padx=14, pady=10)
            card.pack(side=LEFT, padx=(0, 10))

            tk.Label(card, text=s["subject_name"], font=("Segoe UI", 10, "bold"),
                     bg=bg_color, fg="white").pack(anchor=W)
            tk.Label(card, text=f"{days} days left", font=("Segoe UI", 9),
                     bg=bg_color, fg="white").pack(anchor=W)
            tk.Label(card, text=utils.format_date(s["exam_date"]), font=("Segoe UI", 9),
                     bg=bg_color, fg="#d1d5db").pack(anchor=W)

    def _build_form(self, parent):
        tk.Label(parent, text="Add Reminder", font=("Segoe UI", 13, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W, pady=(0, 16))

        # Title
        tk.Label(parent, text="Title *", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.title_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.title_var, width=26,
                  bootstyle="dark", font=("Segoe UI", 10)).pack(pady=(4, 12), ipady=5, fill=X)

        # Message
        tk.Label(parent, text="Message", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.message_text = tk.Text(parent, height=3, font=("Segoe UI", 10),
                                     bg="#252842", fg="#e2e8f0",
                                     insertbackground="white", relief=FLAT,
                                     padx=8, pady=6)
        self.message_text.pack(pady=(4, 12), fill=X)

        # Date
        tk.Label(parent, text="Reminder Date *", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.rem_date = DateEntry(
            parent, width=24, date_pattern="yyyy-mm-dd",
            background="#252842", foreground="white",
            headersbackground="#4f46e5",
            selectbackground="#4f46e5",
            font=("Segoe UI", 10)
        )
        self.rem_date.pack(pady=(4, 12), ipady=4, fill=X)

        # Time
        tk.Label(parent, text="Reminder Time", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.time_var = tk.StringVar(value="08:00")
        time_slots = [f"{h:02d}:00" for h in range(6, 23)]
        ttk.Combobox(parent, textvariable=self.time_var, values=time_slots,
                     state="readonly", width=24, bootstyle="dark").pack(pady=(4, 18), ipady=4, fill=X)

        # Buttons
        add_btn = tk.Button(
            parent, text="🔔  Add Reminder", font=("Segoe UI", 10, "bold"),
            bg="#4f46e5", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=8, command=self._add_reminder
        )
        add_btn.pack(fill=X, pady=(0, 8))
        add_btn.bind("<Enter>", lambda e: add_btn.config(bg="#6366f1"))
        add_btn.bind("<Leave>", lambda e: add_btn.config(bg="#4f46e5"))

        snooze_btn = tk.Button(
            parent, text="⏰  Snooze Selected", font=("Segoe UI", 10, "bold"),
            bg="#f59e0b", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=8, command=self._snooze_reminder
        )
        snooze_btn.pack(fill=X, pady=(0, 8))

        del_btn = tk.Button(
            parent, text="🗑️  Delete Reminder", font=("Segoe UI", 10, "bold"),
            bg="#ef4444", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=8, command=self._delete_reminder
        )
        del_btn.pack(fill=X, pady=(0, 8))

        dismiss_btn = tk.Button(
            parent, text="✅  Mark Dismissed", font=("Segoe UI", 10, "bold"),
            bg="#10b981", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=8, command=self._dismiss_reminder
        )
        dismiss_btn.pack(fill=X)

    def _build_table(self, parent):
        tk.Label(parent, text="Your Reminders", font=("Segoe UI", 12, "bold"),
                 bg="#0f1117", fg="#e2e8f0").pack(anchor=W, pady=(0, 10))

        tree_frame = tk.Frame(parent, bg="#1a1d2e")
        tree_frame.pack(fill=BOTH, expand=True)

        style = ttk.Style()
        style.configure("Reminder.Treeview",
                         background="#1a1d2e", foreground="#e2e8f0",
                         fieldbackground="#1a1d2e", rowheight=36,
                         font=("Segoe UI", 10))
        style.configure("Reminder.Treeview.Heading",
                         background="#252842", foreground="#94a3b8",
                         font=("Segoe UI", 10, "bold"))
        style.map("Reminder.Treeview",
                  background=[("selected", "#4f46e5")],
                  foreground=[("selected", "white")])

        self.tree = ttk.Treeview(
            tree_frame, columns=REMINDER_COLS, show="headings",
            style="Reminder.Treeview", selectmode="browse"
        )
        col_widths = {"ID": 45, "Title": 200, "Date": 110, "Time": 80, "Status": 100}
        for col in REMINDER_COLS:
            self.tree.heading(col, text=col, anchor=W)
            self.tree.column(col, width=col_widths.get(col, 100), anchor=W)

        scroll = ttk.Scrollbar(tree_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        scroll.pack(side=RIGHT, fill=Y)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.tag_configure("active", foreground="#4f46e5")
        self.tree.tag_configure("dismissed", foreground="#64748b")
        self.tree.tag_configure("snoozed", foreground="#f59e0b")

    def load_reminders(self):
        self.tree.delete(*self.tree.get_children())
        reminders = db.get_reminders(self.user["id"])
        for r in reminders:
            tag = r["status"].lower()
            self.tree.insert("", END, iid=str(r["id"]),
                              values=(r["id"], r["title"], utils.format_date(r["reminder_date"]),
                                      r["reminder_time"], r["status"]),
                              tags=(tag,))

    def _on_select(self, event):
        sel = self.tree.selection()
        if sel:
            self.selected_id = int(sel[0])

    def _add_reminder(self):
        title = self.title_var.get().strip()
        if not title:
            utils.show_warning(self, "Reminder title is required.")
            return
        message = self.message_text.get("1.0", "end-1c").strip()
        db.add_reminder(
            self.user["id"], title, message,
            self.rem_date.get_date().strftime("%Y-%m-%d"),
            self.time_var.get()
        )
        utils.show_info(self, "Reminder added successfully!")
        self.title_var.set("")
        self.message_text.delete("1.0", "end")
        self.load_reminders()

    def _snooze_reminder(self):
        if self.selected_id is None:
            utils.show_warning(self, "Please select a reminder.")
            return
        db.update_reminder_status(self.selected_id, "Snoozed")
        self.load_reminders()

    def _dismiss_reminder(self):
        if self.selected_id is None:
            utils.show_warning(self, "Please select a reminder.")
            return
        db.update_reminder_status(self.selected_id, "Dismissed")
        self.load_reminders()

    def _delete_reminder(self):
        if self.selected_id is None:
            utils.show_warning(self, "Please select a reminder.")
            return
        if utils.confirm_action(self, "Delete this reminder?"):
            db.delete_reminder(self.selected_id)
            self.selected_id = None
            self.load_reminders()

    def _start_reminder_thread(self):
        """Background thread to check reminders."""
        def check_loop():
            while True:
                try:
                    self._check_due_reminders()
                except Exception:
                    pass
                time.sleep(60)  # Check every minute

        t = threading.Thread(target=check_loop, daemon=True)
        t.start()

    def _check_due_reminders(self):
        reminders = db.get_reminders(self.user["id"])
        now = datetime.now()
        for r in reminders:
            if r["status"] != "Active":
                continue
            try:
                rem_dt = datetime.strptime(
                    f"{r['reminder_date']} {r['reminder_time']}", "%Y-%m-%d %H:%M"
                )
                diff = abs((now - rem_dt).total_seconds())
                if diff <= 60:
                    self.after(0, lambda t=r["title"], m=r.get("message", ""): self._popup_reminder(t, m))
                    db.update_reminder_status(r["id"], "Dismissed")
            except Exception:
                pass

    def _popup_reminder(self, title, message):
        popup = tk.Toplevel(self)
        popup.title("🔔 Reminder")
        popup.geometry("380x200")
        popup.configure(bg="#1a1d2e")
        popup.grab_set()

        tk.Label(popup, text="🔔  Reminder!", font=("Segoe UI", 16, "bold"),
                 bg="#4f46e5", fg="white", pady=14).pack(fill=X)
        tk.Label(popup, text=title, font=("Segoe UI", 12, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0", wraplength=340).pack(pady=(16, 8))
        if message:
            tk.Label(popup, text=message, font=("Segoe UI", 10),
                     bg="#1a1d2e", fg="#94a3b8", wraplength=340).pack(pady=(0, 16))

        tk.Button(
            popup, text="Dismiss", font=("Segoe UI", 10, "bold"),
            bg="#4f46e5", fg="white", relief=FLAT,
            padx=20, pady=8, command=popup.destroy
        ).pack(pady=8)

    def refresh(self):
        self.load_reminders()
