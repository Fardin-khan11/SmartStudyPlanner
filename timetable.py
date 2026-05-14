# timetable.py - Smart Timetable Generator

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from datetime import datetime, date, timedelta
import os

import database as db
import utils


DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
TIME_SLOTS = ["06:00", "07:00", "08:00", "09:00", "10:00", "11:00",
              "12:00", "13:00", "14:00", "15:00", "16:00", "17:00",
              "18:00", "19:00", "20:00", "21:00"]

SLOT_COLORS = {
    "Easy":   "#10b981",
    "Medium": "#f59e0b",
    "Hard":   "#ef4444",
    "Break":  "#4f46e5",
    "Free":   "#374151",
}


class TimetablePage(tk.Frame):
    """Intelligent timetable generator with priority-based scheduling."""

    def __init__(self, parent, user, **kwargs):
        super().__init__(parent, bg="#0f1117", **kwargs)
        self.user = user
        self.timetable_data = {}  # {day: [(slot, subject, difficulty)]}
        self._build()

    def _build(self):
        # Header
        header = tk.Frame(self, bg="#0f1117")
        header.pack(fill=X, padx=30, pady=(28, 0))

        tk.Label(header, text="📅  Smart Timetable",
                 font=("Segoe UI", 20, "bold"),
                 bg="#0f1117", fg="#e2e8f0").pack(side=LEFT)

        tk.Label(self, text="AI-powered scheduling based on difficulty and exam proximity.",
                 font=("Segoe UI", 10), bg="#0f1117", fg="#64748b").pack(anchor=W, padx=30, pady=(4, 16))

        sep = tk.Frame(self, bg="#2d3148", height=1)
        sep.pack(fill=X, padx=30, pady=(0, 16))

        # Controls row
        ctrl = tk.Frame(self, bg="#0f1117")
        ctrl.pack(fill=X, padx=30, pady=(0, 16))

        tk.Label(ctrl, text="Start Time:", font=("Segoe UI", 10),
                 bg="#0f1117", fg="#94a3b8").pack(side=LEFT, padx=(0, 6))
        self.start_var = tk.StringVar(value="08:00")
        start_cb = ttk.Combobox(ctrl, textvariable=self.start_var,
                                  values=TIME_SLOTS, state="readonly",
                                  width=8, bootstyle="dark")
        start_cb.pack(side=LEFT, padx=(0, 16))

        tk.Label(ctrl, text="Hours/Day:", font=("Segoe UI", 10),
                 bg="#0f1117", fg="#94a3b8").pack(side=LEFT, padx=(0, 6))
        self.hours_var = tk.IntVar(value=6)
        hours_spin = ttk.Spinbox(ctrl, from_=1, to=12, textvariable=self.hours_var,
                                   width=5, bootstyle="dark")
        hours_spin.pack(side=LEFT, padx=(0, 16))

        tk.Label(ctrl, text="View:", font=("Segoe UI", 10),
                 bg="#0f1117", fg="#94a3b8").pack(side=LEFT, padx=(0, 6))
        self.view_var = tk.StringVar(value="Weekly")
        view_cb = ttk.Combobox(ctrl, textvariable=self.view_var,
                                 values=["Daily", "Weekly"], state="readonly",
                                 width=9, bootstyle="dark")
        view_cb.pack(side=LEFT, padx=(0, 20))

        gen_btn = tk.Button(
            ctrl, text="⚡  Generate Timetable", font=("Segoe UI", 10, "bold"),
            bg="#4f46e5", fg="white", relief=FLAT, cursor="hand2",
            padx=14, pady=7, command=self._generate
        )
        gen_btn.pack(side=LEFT, padx=(0, 8))
        gen_btn.bind("<Enter>", lambda e: gen_btn.config(bg="#6366f1"))
        gen_btn.bind("<Leave>", lambda e: gen_btn.config(bg="#4f46e5"))

        export_btn = tk.Button(
            ctrl, text="💾  Export", font=("Segoe UI", 10, "bold"),
            bg="#10b981", fg="white", relief=FLAT, cursor="hand2",
            padx=14, pady=7, command=self._export
        )
        export_btn.pack(side=LEFT)
        export_btn.bind("<Enter>", lambda e: export_btn.config(bg="#34d399"))
        export_btn.bind("<Leave>", lambda e: export_btn.config(bg="#10b981"))

        # Legend
        legend = tk.Frame(self, bg="#0f1117")
        legend.pack(fill=X, padx=30, pady=(0, 12))
        for label, color in [("Easy", "#10b981"), ("Medium", "#f59e0b"),
                              ("Hard", "#ef4444"), ("Break", "#4f46e5")]:
            dot = tk.Frame(legend, bg=color, width=12, height=12)
            dot.pack(side=LEFT)
            dot.pack_propagate(False)
            tk.Label(legend, text=label, font=("Segoe UI", 9),
                     bg="#0f1117", fg="#94a3b8").pack(side=LEFT, padx=(4, 14))

        # Timetable display area (scrollable)
        outer, canvas, self.tt_frame = utils.make_scrollable_frame(self, "#0f1117")
        outer.pack(fill=BOTH, expand=True, padx=30, pady=(0, 20))

        self._show_placeholder()

    def _show_placeholder(self):
        for w in self.tt_frame.winfo_children():
            w.destroy()
        tk.Label(
            self.tt_frame,
            text="✨  Click 'Generate Timetable' to create your personalized study schedule",
            font=("Segoe UI", 12), bg="#0f1117", fg="#64748b"
        ).pack(pady=60)

    def _generate(self):
        subjects = db.get_subjects(self.user["id"])
        if not subjects:
            utils.show_warning(self, "Please add subjects first in the Subjects tab.")
            return

        self.timetable_data = self._smart_schedule(subjects)
        self._render_timetable()
        self._save_to_db()

    def _smart_schedule(self, subjects):
        """Priority-based scheduling algorithm."""
        # Sort by priority: hard first, then near exam date
        def priority_score(s):
            diff_score = {"Hard": 3, "Medium": 2, "Easy": 1}.get(s["difficulty"], 1)
            days = utils.days_until(s["exam_date"]) if s["exam_date"] else 999
            days = max(days, 1)
            return (diff_score * 10) + (100 / days)

        sorted_subjects = sorted(subjects, key=priority_score, reverse=True)

        start_time_str = self.start_var.get()
        hours_per_day = self.hours_var.get()
        view = self.view_var.get()
        days = [datetime.now().strftime("%A")] if view == "Daily" else DAYS_OF_WEEK

        timetable = {}
        start_h, start_m = map(int, start_time_str.split(":"))
        start_minutes = start_h * 60 + start_m

        for day in days:
            slots = []
            current_min = start_minutes
            remaining_hours = hours_per_day
            subj_idx = 0

            while remaining_hours > 0 and subj_idx < len(sorted_subjects) * 4:
                subj = sorted_subjects[subj_idx % len(sorted_subjects)]
                subj_idx += 1
                alloc = min(float(subj["study_hours"]), remaining_hours, 2.0)
                alloc = max(alloc, 0.5)

                slot_str = f"{current_min // 60:02d}:{current_min % 60:02d}"
                end_min = current_min + int(alloc * 60)
                end_str = f"{end_min // 60:02d}:{end_min % 60:02d}"

                slots.append({
                    "time_slot": f"{slot_str} – {end_str}",
                    "subject": subj["subject_name"],
                    "difficulty": subj["difficulty"],
                    "duration": alloc
                })

                current_min = end_min + 15  # 15-min break
                remaining_hours -= alloc

                # Add break every 2 hours
                if subj_idx % 3 == 0 and remaining_hours > 0.5:
                    break_end = current_min + 15
                    slots.append({
                        "time_slot": f"{current_min // 60:02d}:{current_min % 60:02d} – {break_end // 60:02d}:{break_end % 60:02d}",
                        "subject": "☕ Break",
                        "difficulty": "Break",
                        "duration": 0.25
                    })
                    current_min = break_end

            timetable[day] = slots

        return timetable

    def _render_timetable(self):
        for w in self.tt_frame.winfo_children():
            w.destroy()

        if not self.timetable_data:
            self._show_placeholder()
            return

        view = self.view_var.get()
        if view == "Weekly":
            self._render_weekly()
        else:
            self._render_daily()

    def _render_weekly(self):
        # Day columns
        cols_frame = tk.Frame(self.tt_frame, bg="#0f1117")
        cols_frame.pack(fill=BOTH, expand=True, pady=10)

        for col_idx, (day, slots) in enumerate(self.timetable_data.items()):
            day_col = tk.Frame(cols_frame, bg="#1a1d2e", padx=12, pady=12)
            day_col.grid(row=0, column=col_idx, padx=6, pady=0, sticky="n")
            cols_frame.columnconfigure(col_idx, weight=1)

            # Day header
            is_today = day == datetime.now().strftime("%A")
            header_bg = "#4f46e5" if is_today else "#252842"
            tk.Label(
                day_col, text=day[:3].upper(),
                font=("Segoe UI", 11, "bold"),
                bg=header_bg, fg="white",
                padx=10, pady=6
            ).pack(fill=X, pady=(0, 8))

            for slot in slots:
                self._make_slot_card(day_col, slot)

    def _render_daily(self):
        day = datetime.now().strftime("%A")
        slots = self.timetable_data.get(day, [])

        col = tk.Frame(self.tt_frame, bg="#1a1d2e", padx=20, pady=20, width=500)
        col.pack(pady=10)

        tk.Label(col, text=f"Today — {day}",
                 font=("Segoe UI", 14, "bold"),
                 bg="#1a1d2e", fg="#e2e8f0").pack(anchor=W, pady=(0, 12))

        for slot in slots:
            self._make_slot_card(col, slot, wide=True)

    def _make_slot_card(self, parent, slot, wide=False):
        color = SLOT_COLORS.get(slot["difficulty"], "#374151")
        card = tk.Frame(parent, bg="#252842", padx=10, pady=8)
        card.pack(fill=X, pady=3)

        # Left color indicator
        indicator = tk.Frame(card, bg=color, width=4)
        indicator.pack(side=LEFT, fill=Y, padx=(0, 8))
        indicator.pack_propagate(False)

        info = tk.Frame(card, bg="#252842")
        info.pack(side=LEFT, fill=X, expand=True)

        tk.Label(info, text=slot["subject"], font=("Segoe UI", 10, "bold"),
                 bg="#252842", fg="#e2e8f0").pack(anchor=W)
        tk.Label(info, text=slot["time_slot"], font=("Segoe UI", 9),
                 bg="#252842", fg="#64748b").pack(anchor=W)

        dur_label = f"{slot['duration']}h"
        tk.Label(card, text=dur_label, font=("Segoe UI", 9, "bold"),
                 bg="#252842", fg=color).pack(side=RIGHT)

    def _save_to_db(self):
        entries = []
        for day, slots in self.timetable_data.items():
            for s in slots:
                entries.append({
                    "day": day,
                    "time_slot": s["time_slot"],
                    "subject": s["subject"],
                    "duration_hours": s["duration"]
                })
        db.save_timetable(self.user["id"], entries)

    def _export(self):
        if not self.timetable_data:
            utils.show_warning(self, "Please generate a timetable first.")
            return

        exports_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")
        os.makedirs(exports_dir, exist_ok=True)
        filename = f"timetable_{date.today()}.txt"
        filepath = os.path.join(exports_dir, filename)

        lines = [
            "=" * 60,
            "  SMART STUDY PLANNER PRO — TIMETABLE EXPORT",
            f"  Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}",
            f"  Student: {self.user['username']}",
            "=" * 60, ""
        ]
        for day, slots in self.timetable_data.items():
            lines.append(f"\n📅  {day.upper()}")
            lines.append("-" * 40)
            for s in slots:
                lines.append(f"  {s['time_slot']:25}  {s['subject']} ({s['difficulty']})")
        lines.append("\n" + "=" * 60)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        utils.show_info(self, f"Timetable exported to:\n{filepath}")

    def refresh(self):
        rows = db.get_timetable(self.user["id"])
        if rows:
            timetable = {}
            for r in rows:
                day = r["day"]
                if day not in timetable:
                    timetable[day] = []
                timetable[day].append({
                    "time_slot": r["time_slot"],
                    "subject": r["subject"],
                    "difficulty": "Medium",
                    "duration": r["duration_hours"]
                })
            self.timetable_data = timetable
            self._render_timetable()
