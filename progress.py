# progress.py - Progress Tracker Page

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkcalendar import DateEntry
from datetime import date

import database as db
import utils


STATUSES = ["Pending", "In Progress", "Completed", "Cancelled"]
PRIORITIES = ["High", "Medium", "Low"]
TASK_COLUMNS = ("ID", "Task", "Subject", "Priority", "Status", "Date")


class ProgressPage(tk.Frame):
    """Task tracker with progress stats and visual indicators."""

    def __init__(self, parent, user, **kwargs):
        super().__init__(parent, bg="#0f1117", **kwargs)
        self.user = user
        self.selected_id = None
        self._build()
        self.load_tasks()

    def _build(self):
        # Header
        header = tk.Frame(self, bg="#0f1117")
        header.pack(fill=X, padx=30, pady=(28, 0))
        tk.Label(header, text="📈  Progress Tracker",
                 font=("Segoe UI", 20, "bold"),
                 bg="#0f1117", fg="#e2e8f0").pack(side=LEFT)

        tk.Label(self, text="Track your study tasks and monitor your academic progress.",
                 font=("Segoe UI", 10), bg="#0f1117", fg="#64748b").pack(anchor=W, padx=30, pady=(4, 16))

        sep = tk.Frame(self, bg="#2d3148", height=1)
        sep.pack(fill=X, padx=30, pady=(0, 16))

        # Stats row
        self._build_stats_row()

        # Main content
        content = tk.Frame(self, bg="#0f1117")
        content.pack(fill=BOTH, expand=True, padx=20, pady=12)
       

        # Left form
        form_container = tk.Frame(content, bg="#1a1d2e", width=280)
        form_container.pack(side=LEFT, fill=Y, padx=(0, 16))
        form_container.pack_propagate(False)

        canvas = tk.Canvas(
            form_container,
            bg="#1a1d2e",
            highlightthickness=0
            )
        scrollbar = ttk.Scrollbar(
            form_container,
            orient="vertical",
            command=canvas.yview
            )

        scrollable_frame = tk.Frame(canvas, bg="#1a1d2e")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind_all(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
            )

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._build_form(scrollable_frame)

        # Right table
        right = tk.Frame(content, bg="#0f1117")
        right.pack(side=LEFT, fill=BOTH, expand=True)
        self._build_table(right)

    def _build_stats_row(self):
        stats_frame = tk.Frame(self, bg="#0f1117")
        stats_frame.pack(fill=X, padx=30, pady=(0, 16))

        configs = [
            ("Total Tasks", "total", "#4f46e5"),
            ("Completed", "completed", "#10b981"),
            ("Pending", "pending", "#f59e0b"),
            ("Progress", "progress", "#06b6d4"),
        ]

        self.stat_labels = {}
        for label, key, color in configs:
            card = tk.Frame(stats_frame, bg=color, padx=16, pady=12)
            card.pack(side=LEFT, padx=(0, 10))

            val_lbl = tk.Label(card, text="0", font=("Segoe UI", 20, "bold"),
                                bg=color, fg="white")
            val_lbl.pack()
            tk.Label(card, text=label, font=("Segoe UI", 9),
                     bg=color, fg="white").pack()
            self.stat_labels[key] = val_lbl

        # Progress bar
        bar_frame = tk.Frame(stats_frame, bg="#1a1d2e", padx=16, pady=12)
        bar_frame.pack(side=LEFT, fill=BOTH, expand=True)
        tk.Label(bar_frame, text="Overall Progress", font=("Segoe UI", 10, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W)
        self.progress_bar = ttk.Progressbar(bar_frame,mode="determinate",length=260,bootstyle="success-striped")
        self.progress_bar.pack(pady=(8, 4), fill=X)
        self.progress_pct_label = tk.Label(bar_frame, text="0%", font=("Segoe UI", 11, "bold"),
                                            bg="#1a1d2e", fg="#10b981")
        self.progress_pct_label.pack(anchor=W)

    def _build_form(self, parent):
        tk.Label(parent, text="Add / Edit Task", font=("Segoe UI", 13, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W, pady=(0, 16))

        # Task name
        tk.Label(parent, text="Task Name *", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.task_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.task_var, width=26,
                  bootstyle="dark", font=("Segoe UI", 10)).pack(pady=(4, 12), ipady=5, fill=X)

        # Subject
        tk.Label(parent, text="Subject", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.subj_var = tk.StringVar(value="General")
        ttk.Entry(parent, textvariable=self.subj_var, width=26,
                  bootstyle="dark", font=("Segoe UI", 10)).pack(pady=(4, 12), ipady=5, fill=X)

        # Priority
        tk.Label(parent, text="Priority", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.priority_var = tk.StringVar(value="Medium")
        ttk.Combobox(parent, textvariable=self.priority_var,
                     values=PRIORITIES, state="readonly", width=24,
                     bootstyle="dark").pack(pady=(4, 12), ipady=4, fill=X)

        # Status
        tk.Label(parent, text="Status", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.status_var = tk.StringVar(value="Pending")
        ttk.Combobox(parent, textvariable=self.status_var,
                     values=STATUSES, state="readonly", width=24,
                     bootstyle="dark").pack(pady=(4, 12), ipady=4, fill=X)

        # Due Date
        tk.Label(parent, text="Due Date", font=("Segoe UI", 10),
                 bg="#1a1d2e", fg="#94a3b8").pack(anchor=W)
        self.due_date = DateEntry(
            parent, width=24, date_pattern="yyyy-mm-dd",
            background="#252842", foreground="white",
            headersbackground="#4f46e5",
            selectbackground="#4f46e5",
            font=("Segoe UI", 10)
        )
        self.due_date.pack(pady=(4, 18), ipady=4, fill=X)

        # Buttons
        add_btn = tk.Button(
            parent, text="➕  Add Task", font=("Segoe UI", 10, "bold"),
            bg="#4f46e5", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=5, command=self._add_task
        )
        add_btn.pack(fill=X, pady=(0, 8))
        add_btn.bind("<Enter>", lambda e: add_btn.config(bg="#6366f1"))
        add_btn.bind("<Leave>", lambda e: add_btn.config(bg="#4f46e5"))

        upd_btn = tk.Button(
            parent, text="✏️  Update Task", font=("Segoe UI", 10, "bold"),
            bg="#7c3aed", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=5, command=self._update_task
        )
        upd_btn.pack(fill=X, pady=(0, 8))

        done_btn = tk.Button(
            parent, text="✅  Mark Complete", font=("Segoe UI", 10, "bold"),
            bg="#10b981", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=5, command=self._mark_complete
        )
        done_btn.pack(fill=X, pady=(0, 5))

        del_btn = tk.Button(
            parent, text="🗑️  Delete Task", font=("Segoe UI", 10, "bold"),
            bg="#ef4444", fg="white", relief=FLAT, cursor="hand2",
            padx=10, pady=5, command=self._delete_task
        )
        del_btn.pack(fill=X, pady=(0, 5))

        clear_btn = tk.Button(
            parent, text="↺  Clear Form", font=("Segoe UI", 10),
            bg="#252842", fg="#94a3b8", relief=FLAT, cursor="hand2",
            padx=10, pady=5, command=self._clear_form
        )
        clear_btn.pack(fill=X, pady=(0, 2))

    def _build_table(self, parent):
        # Filter row
        filter_row = tk.Frame(parent, bg="#0f1117")
        filter_row.pack(fill=X, pady=(0, 10))

        tk.Label(filter_row, text="🔍", font=("Segoe UI", 12),
                 bg="#0f1117", fg="#64748b").pack(side=LEFT, padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self.load_tasks())
        search = ttk.Entry(filter_row, textvariable=self.search_var,
                            width=25, bootstyle="dark", font=("Segoe UI", 10))
        search.pack(side=LEFT, ipady=5, padx=(0, 16))

        tk.Label(filter_row, text="Status:", font=("Segoe UI", 10),
                 bg="#0f1117", fg="#94a3b8").pack(side=LEFT, padx=(0, 6))
        self.filter_status = tk.StringVar(value="All")
        ttk.Combobox(filter_row, textvariable=self.filter_status,
                     values=["All"] + STATUSES, state="readonly",
                     width=12, bootstyle="dark").pack(side=LEFT, padx=(0, 16))
        self.filter_status.trace("w", lambda *a: self.load_tasks())

        tk.Label(filter_row, text="Priority:", font=("Segoe UI", 10),
                 bg="#0f1117", fg="#94a3b8").pack(side=LEFT, padx=(0, 6))
        self.filter_priority = tk.StringVar(value="All")
        ttk.Combobox(filter_row, textvariable=self.filter_priority,
                     values=["All"] + PRIORITIES, state="readonly",
                     width=10, bootstyle="dark").pack(side=LEFT)
        self.filter_priority.trace("w", lambda *a: self.load_tasks())

        # Treeview
        tree_frame = tk.Frame(parent, bg="#1a1d2e")
        tree_frame.pack(fill=BOTH, expand=True)
        

        style = ttk.Style()
        style.configure("Task.Treeview",
                         background="#1a1d2e", foreground="#e2e8f0",
                         fieldbackground="#1a1d2e", rowheight=36,
                         font=("Segoe UI", 10))
        style.configure("Task.Treeview.Heading",
                         background="#252842", foreground="#94a3b8",
                         font=("Segoe UI", 10, "bold"))
        style.map("Task.Treeview",
                  background=[("selected", "#4f46e5")],
                  foreground=[("selected", "white")])

        self.tree = ttk.Treeview(
            tree_frame, columns=TASK_COLUMNS, show="headings",
            style="Task.Treeview", selectmode="browse"
        )
        col_widths = {"ID": 45, "Task": 220, "Subject": 130, "Priority": 80, "Status": 100, "Date": 100}
        for col in TASK_COLUMNS:
            self.tree.heading(col, text=col, anchor=W)
            self.tree.column(col, width=col_widths.get(col, 100), anchor=W)

        scroll = ttk.Scrollbar(tree_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        self.tree.bind("<MouseWheel>",lambda e: self.tree.yview_scroll(int(-1 * (e.delta / 120)), "units"))
        scroll.pack(side=RIGHT, fill=Y)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.tag_configure("completed", foreground="#10b981")
        self.tree.tag_configure("pending", foreground="#f59e0b")
        self.tree.tag_configure("inprogress", foreground="#4f46e5")
        self.tree.tag_configure("cancelled", foreground="#ef4444")

    def load_tasks(self):
        self.tree.delete(*self.tree.get_children())
        tasks = db.get_tasks(self.user["id"])

        search = self.search_var.get().lower()
        status_f = self.filter_status.get()
        priority_f = self.filter_priority.get()

        for t in tasks:
            name = t["task_name"]
            status = t["status"]
            priority = t["priority"]

            if search and search not in name.lower():
                continue
            if status_f != "All" and status != status_f:
                continue
            if priority_f != "All" and priority != priority_f:
                continue

            tag = status.lower().replace(" ", "")
            self.tree.insert("", END, iid=str(t["id"]),
                              values=(t["id"], name, t["subject"], priority, status, utils.format_date(t["date"])),
                              tags=(tag,))

        self._update_stats()

    def _update_stats(self):
        total, completed, pending = db.get_task_stats(self.user["id"])
        pct = round((completed / total) * 100) if total > 0 else 0

        self.stat_labels["total"].config(text=str(total))
        self.stat_labels["completed"].config(text=str(completed))
        self.stat_labels["pending"].config(text=str(pending))
        self.stat_labels["progress"].config(text=f"{pct}%")
        self.progress_bar["value"] = pct
        self.progress_pct_label.config(text=f"{pct}% Complete")

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        vals = self.tree.item(sel[0])["values"]
        self.task_var.set(vals[1])
        self.subj_var.set(vals[2])
        self.priority_var.set(vals[3])
        self.status_var.set(vals[4])
        try:
            from datetime import datetime
            dt = datetime.strptime(str(vals[5]), "%d %b %Y")
            self.due_date.set_date(dt.date())
        except Exception:
            pass

    def _add_task(self):
        name = self.task_var.get().strip()
        if not name:
            utils.show_warning(self, "Task name is required.")
            return
        db.add_task(
            self.user["id"], name,
            self.subj_var.get().strip() or "General",
            self.status_var.get(),
            self.priority_var.get(),
            self.due_date.get_date().strftime("%Y-%m-%d")
        )
        utils.show_info(self, "Task added successfully!")
        self._clear_form()
        self.load_tasks()

    def _update_task(self):
        if self.selected_id is None:
            utils.show_warning(self, "Please select a task to update.")
            return
        name = self.task_var.get().strip()
        if not name:
            utils.show_warning(self, "Task name is required.")
            return
        conn = db.get_connection()
        conn.execute(
            "UPDATE progress SET task_name=?, subject=?, status=?, priority=?, date=? WHERE id=?",
            (name, self.subj_var.get() or "General", self.status_var.get(),
             self.priority_var.get(), self.due_date.get_date().strftime("%Y-%m-%d"),
             self.selected_id)
        )
        conn.commit()
        conn.close()
        utils.show_info(self, "Task updated!")
        self._clear_form()
        self.load_tasks()

    def _mark_complete(self):
        if self.selected_id is None:
            utils.show_warning(self, "Please select a task.")
            return
        db.update_task_status(self.selected_id, "Completed")
        self._clear_form()
        self.load_tasks()

    def _delete_task(self):
        if self.selected_id is None:
            utils.show_warning(self, "Please select a task to delete.")
            return
        if utils.confirm_action(self, "Delete this task?"):
            db.delete_task(self.selected_id)
            self._clear_form()
            self.load_tasks()

    def _clear_form(self):
        self.selected_id = None
        self.task_var.set("")
        self.subj_var.set("General")
        self.priority_var.set("Medium")
        self.status_var.set("Pending")
        self.due_date.set_date(date.today())
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())

    def refresh(self):
        self.load_tasks()
