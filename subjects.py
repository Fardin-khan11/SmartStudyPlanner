# subjects.py - Subject Management Page

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkcalendar import DateEntry
from datetime import date

import database as db
import utils


DIFFICULTIES = ["Easy", "Medium", "Hard"]
COLUMNS = ("ID", "Subject", "Difficulty", "Exam Date", "Study Hours", "Days Left")


class SubjectsPage(tk.Frame):
    """Full CRUD subject management with search and filter."""

    def __init__(self, parent, user, **kwargs):
        super().__init__(parent, bg="#0f1117", **kwargs)
        self.user = user
        self.selected_id = None
        self._build()
        self.load_subjects()

    def _build(self):
        # Page header
        header = tk.Frame(self, bg="#0f1117")
        header.pack(fill=X, padx=30, pady=(28, 0))

        tk.Label(header, text="📚  Subject Management",
                 font=("Segoe UI", 20, "bold"),
                 bg="#0f1117", fg="#e2e8f0").pack(side=LEFT)

        tk.Label(self, text="Manage your subjects, difficulty levels, and exam dates.",
                 font=("Segoe UI", 10), bg="#0f1117", fg="#64748b").pack(anchor=W, padx=30, pady=(4, 16))

        sep = tk.Frame(self, bg="#2d3148", height=1)
        sep.pack(fill=X, padx=30, pady=(0, 20))

        content = tk.Frame(self, bg="#0f1117")
        content.pack(fill=BOTH, expand=True, padx=30)

        # Left: form panel
        form_card = tk.Frame(content, bg="#1a1d2e", padx=24, pady=22, width=300)
        form_card.pack(side=LEFT, fill=Y, padx=(0, 16))
        form_card.pack_propagate(False)
        self._build_form(form_card)

        # Right: table + search
        right = tk.Frame(content, bg="#0f1117")
        right.pack(side=LEFT, fill=BOTH, expand=True)
        self._build_table(right)

    def _build_form(self, parent):
        tk.Label(parent, text="Add / Edit Subject", font=("Segoe UI", 13, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W, pady=(0, 16))

        # Subject Name
        tk.Label(parent, text="Subject Name *", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.name_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.name_var, width=28,
                  bootstyle="dark", font=("Segoe UI", 10)).pack(pady=(4, 12), ipady=5, fill=X)

        # Difficulty
        tk.Label(parent, text="Difficulty *", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.diff_var = tk.StringVar(value="Medium")
        diff_combo = ttk.Combobox(parent, textvariable=self.diff_var, values=DIFFICULTIES,
                                  state="readonly", width=26, bootstyle="dark",
                                  font=("Segoe UI", 10))
        diff_combo.pack(pady=(4, 12), ipady=4, fill=X)

        # Exam Date
        tk.Label(parent, text="Exam Date", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.exam_date_entry = DateEntry(
            parent, width=26, date_pattern="yyyy-mm-dd",
            background="#252842", foreground="white",
            headersbackground="#4f46e5", headersforeground="white",
            selectbackground="#4f46e5", font=("Segoe UI", 10)
        )
        self.exam_date_entry.pack(pady=(4, 12), ipady=4, fill=X)

        # Study Hours
        tk.Label(parent, text="Daily Study Hours *", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.hours_var = tk.DoubleVar(value=2.0)
        hours_spin = ttk.Spinbox(parent, from_=0.5, to=12.0, increment=0.5,
                                  textvariable=self.hours_var, width=26,
                                  bootstyle="dark", font=("Segoe UI", 10))
        hours_spin.pack(pady=(4, 20), ipady=4, fill=X)

        # Buttons
        add_btn = tk.Button(
            parent, text="➕  Add Subject", font=("Segoe UI", 10, "bold"),
            bg="#4f46e5", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=8, command=self._add_subject
        )
        add_btn.pack(fill=X, pady=(0, 8))
        add_btn.bind("<Enter>", lambda e: add_btn.config(bg="#6366f1"))
        add_btn.bind("<Leave>", lambda e: add_btn.config(bg="#4f46e5"))

        update_btn = tk.Button(
            parent, text="✏️  Update Subject", font=("Segoe UI", 10, "bold"),
            bg="#7c3aed", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=8, command=self._update_subject
        )
        update_btn.pack(fill=X, pady=(0, 8))
        update_btn.bind("<Enter>", lambda e: update_btn.config(bg="#9333ea"))
        update_btn.bind("<Leave>", lambda e: update_btn.config(bg="#7c3aed"))

        del_btn = tk.Button(
            parent, text="🗑️  Delete Subject", font=("Segoe UI", 10, "bold"),
            bg="#ef4444", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=8, command=self._delete_subject
        )
        del_btn.pack(fill=X, pady=(0, 8))
        del_btn.bind("<Enter>", lambda e: del_btn.config(bg="#f87171"))
        del_btn.bind("<Leave>", lambda e: del_btn.config(bg="#ef4444"))

        clear_btn = tk.Button(
            parent, text="↺  Clear Form", font=("Segoe UI", 10),
            bg="#252842", fg="#94a3b8", relief=FLAT, cursor="hand2",
            padx=10, pady=8, command=self._clear_form
        )
        clear_btn.pack(fill=X)

    def _build_table(self, parent):
        # Search bar
        search_row = tk.Frame(parent, bg="#0f1117")
        search_row.pack(fill=X, pady=(0, 12))

        tk.Label(search_row, text="🔍", font=("Segoe UI", 12),
                 bg="#0f1117", fg="#64748b").pack(side=LEFT, padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self.load_subjects())
        search_entry = ttk.Entry(search_row, textvariable=self.search_var,
                                  width=30, bootstyle="dark", font=("Segoe UI", 10))
        search_entry.pack(side=LEFT, ipady=5)
        search_entry.insert(0, "")

        # Filter
        tk.Label(search_row, text="Filter:", font=("Segoe UI", 10),
                 bg="#0f1117", fg="#94a3b8").pack(side=LEFT, padx=(20, 6))
        self.filter_var = tk.StringVar(value="All")
        filter_cb = ttk.Combobox(search_row, textvariable=self.filter_var,
                                   values=["All"] + DIFFICULTIES, state="readonly",
                                   width=10, bootstyle="dark")
        filter_cb.pack(side=LEFT)
        filter_cb.bind("<<ComboboxSelected>>", lambda e: self.load_subjects())

        # Count label
        self.count_label = tk.Label(search_row, text="", font=("Segoe UI", 9),
                                     bg="#0f1117", fg="#64748b")
        self.count_label.pack(side=RIGHT)

        # Treeview container
        tree_frame = tk.Frame(parent, bg="#1a1d2e")
        tree_frame.pack(fill=BOTH, expand=True)

        style = ttk.Style()
        style.configure("Custom.Treeview",
                         background="#1a1d2e", foreground="#e2e8f0",
                         fieldbackground="#1a1d2e", rowheight=36,
                         font=("Segoe UI", 10))
        style.configure("Custom.Treeview.Heading",
                         background="#252842", foreground="#94a3b8",
                         font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", "#4f46e5")],
                  foreground=[("selected", "white")])

        self.tree = ttk.Treeview(
            tree_frame, columns=COLUMNS, show="headings",
            style="Custom.Treeview", selectmode="browse"
        )

        col_widths = {"ID": 50, "Subject": 200, "Difficulty": 90, "Exam Date": 110, "Study Hours": 100, "Days Left": 85}
        for col in COLUMNS:
            self.tree.heading(col, text=col, anchor=W)
            self.tree.column(col, width=col_widths.get(col, 100), anchor=W)

        scroll_y = ttk.Scrollbar(tree_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)

        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        scroll_y.pack(side=RIGHT, fill=Y)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.tag_configure("easy", foreground="#10b981")
        self.tree.tag_configure("medium", foreground="#f59e0b")
        self.tree.tag_configure("hard", foreground="#ef4444")

    def load_subjects(self):
        self.tree.delete(*self.tree.get_children())
        subjects = db.get_subjects(self.user["id"])

        search = self.search_var.get().lower()
        diff_filter = self.filter_var.get()

        count = 0
        for s in subjects:
            name = s["subject_name"]
            diff = s["difficulty"]
            exam = s["exam_date"] or ""
            hours = s["study_hours"]

            if search and search not in name.lower():
                continue
            if diff_filter != "All" and diff != diff_filter:
                continue

            days_left = utils.days_until(exam) if exam else "—"
            if isinstance(days_left, int):
                days_left_str = f"{days_left}d" if days_left >= 0 else "Passed"
            else:
                days_left_str = "—"

            tag = diff.lower()
            self.tree.insert("", END, iid=str(s["id"]),
                              values=(s["id"], name, diff, utils.format_date(exam), f"{hours}h", days_left_str),
                              tags=(tag,))
            count += 1

        self.count_label.config(text=f"{count} subject(s)")

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        vals = self.tree.item(sel[0])["values"]
        self.name_var.set(vals[1])
        self.diff_var.set(vals[2])
        # Parse exam date back
        try:
            from datetime import datetime
            dt = datetime.strptime(vals[3], "%d %b %Y")
            self.exam_date_entry.set_date(dt.date())
        except Exception:
            pass
        try:
            hours = float(str(vals[4]).replace("h", ""))
            self.hours_var.set(hours)
        except Exception:
            pass

    def _validate_form(self):
        if not self.name_var.get().strip():
            utils.show_warning(self, "Subject name is required.")
            return False
        try:
            h = float(self.hours_var.get())
            if h <= 0 or h > 24:
                raise ValueError
        except Exception:
            utils.show_warning(self, "Please enter valid study hours (0.5 – 24).")
            return False
        return True

    def _add_subject(self):
        if not self._validate_form():
            return
        db.add_subject(
            self.user["id"],
            self.name_var.get().strip(),
            self.diff_var.get(),
            self.exam_date_entry.get_date().strftime("%Y-%m-%d"),
            float(self.hours_var.get())
        )
        utils.show_info(self, "Subject added successfully!")
        self._clear_form()
        self.load_subjects()

    def _update_subject(self):
        if self.selected_id is None:
            utils.show_warning(self, "Please select a subject to update.")
            return
        if not self._validate_form():
            return
        db.update_subject(
            self.selected_id,
            self.name_var.get().strip(),
            self.diff_var.get(),
            self.exam_date_entry.get_date().strftime("%Y-%m-%d"),
            float(self.hours_var.get())
        )
        utils.show_info(self, "Subject updated successfully!")
        self._clear_form()
        self.load_subjects()

    def _delete_subject(self):
        if self.selected_id is None:
            utils.show_warning(self, "Please select a subject to delete.")
            return
        if utils.confirm_action(self, "Are you sure you want to delete this subject?"):
            db.delete_subject(self.selected_id)
            self._clear_form()
            self.load_subjects()

    def _clear_form(self):
        self.selected_id = None
        self.name_var.set("")
        self.diff_var.set("Medium")
        self.hours_var.set(2.0)
        self.exam_date_entry.set_date(date.today())
        self.tree.selection_remove(self.tree.selection())
