#!/usr/bin/env python3
"""
Tasky Desktop — Offline Python Mock GUI
========================================
Pure-stdlib Tkinter recreation of the Tasky Desktop shell
with three functional mock applications:

  • Tasky        – login + add/delete tasks (persisted to data/tasks.json)
  • CRM          – login + client list, search & stats (starts empty)
  • Appointments – login + add/list/delete appointments (data/appointments.json)

Default credentials (matching the original web version):
    username: lisa
    password: testme

Usage
-----
    python3 tasky_desktop.py

No external assets or packages required. Uses a solid dark desktop background.
"""

import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

TASKS_FILE = DATA_DIR / "tasks.json"
APPTS_FILE = DATA_DIR / "appointments.json"

DEFAULT_USER = "lisa"
DEFAULT_PASS = "testme"


def load_json(path, default):
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ---------------------------------------------------------------------------
class TaskyDesktop(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tasky Desktop")
        self.geometry("1280x800")
        self.minsize(960, 640)
        self.configure(bg="#0a1428")

        self._build_ui()
        self._tick_clock()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        self.canvas = tk.Canvas(self, highlightthickness=0, bg="#0a1428")
        self.canvas.pack(fill="both", expand=True)

        self._draw_logo()

        # Desktop icons (left side)
        icon_panel = self._create_icon_panel()
        self.canvas.create_window(40, 160, anchor="nw", window=icon_panel)

        # Taskbar
        taskbar = tk.Frame(self, bg="#0a1428", height=48)
        taskbar.pack(side="bottom", fill="x")
        taskbar.pack_propagate(False)

        tk.Label(
            taskbar, text="  Tasky Desktop  ",
            bg="#1a3050", fg="#7ec8ff",
            font=("Segoe UI", 10, "bold"), padx=10,
        ).pack(side="left", padx=8, pady=6)

        self.clock_lbl = tk.Label(
            taskbar, text="", bg="#0a1428", fg="#e0e8f0",
            font=("Segoe UI", 11),
        )
        self.clock_lbl.pack(side="right", padx=16)

        tk.Label(
            taskbar, text="Login: lisa / testme",
            bg="#0a1428", fg="#888", font=("Segoe UI", 9),
        ).pack(side="right", padx=12)

    def _create_icon_panel(self):
        frame = tk.Frame(self, bg="#0a1428")
        icons = [
            ("✓", "Tasky", self.open_tasky),
            ("👥", "CRM", self.open_crm),
            ("📅", "Appointments", self.open_appointments),
        ]
        for emoji, name, cmd in icons:
            btn = tk.Button(
                frame,
                text=f"{emoji}\n{name}",
                font=("Segoe UI", 11),
                bg="#0f1e37",
                fg="#e0e8f0",
                activebackground="#1a3050",
                activeforeground="#7ec8ff",
                relief="flat",
                width=12,
                height=4,
                command=cmd,
                cursor="hand2",
            )
            btn.pack(pady=6)
        return frame

    def _draw_logo(self):
        self.canvas.delete("logo")
        w = max(self.winfo_width(), 1280)
        self.canvas.create_text(
            w // 2, 50,
            text="TASKY DESKTOP",
            font=("Segoe UI", 34, "bold"),
            fill="#7ec8ff",
            tags="logo",
        )
        self.canvas.create_text(
            w // 2, 90,
            text="OFFLINE  •  PYTHON MOCK",
            font=("Segoe UI", 11),
            fill="#aaaaaa",
            tags="logo",
        )

    def _tick_clock(self):
        self.clock_lbl.config(text=datetime.now().strftime("%H:%M"))
        self.after(10000, self._tick_clock)

    def _window(self, title, w=920, h=640):
        win = tk.Toplevel(self)
        win.title(title)
        win.geometry(f"{w}x{h}")
        win.configure(bg="#1e1e2e")
        win.transient(self)
        win.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - w) // 2
        y = self.winfo_y() + (self.winfo_height() - h) // 2
        win.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        win.bind("<Escape>", lambda e: win.destroy())
        return win

    # ================================================================== TASKY
    def open_tasky(self):
        win = self._window("Tasky – Tasks")
        self.tasks = load_json(TASKS_FILE, [])
        container = tk.Frame(win, bg="#1e1e2e")
        container.pack(fill="both", expand=True, padx=24, pady=20)
        self.tasky_box = container
        self._tasky_login()

    def _tasky_login(self):
        for w in self.tasky_box.winfo_children():
            w.destroy()
        tk.Label(
            self.tasky_box, text="Tasky",
            font=("Segoe UI", 20, "bold"), bg="#1e1e2e", fg="#7ec8ff",
        ).pack(pady=(8, 20))

        tk.Label(self.tasky_box, text="Username", bg="#1e1e2e", fg="#ccc").pack(anchor="w")
        ue = ttk.Entry(self.tasky_box)
        ue.pack(fill="x", pady=4)
        ue.insert(0, DEFAULT_USER)

        tk.Label(self.tasky_box, text="Password", bg="#1e1e2e", fg="#ccc").pack(anchor="w", pady=(10, 0))
        pe = ttk.Entry(self.tasky_box, show="•")
        pe.pack(fill="x", pady=4)
        pe.insert(0, DEFAULT_PASS)

        def login():
            if ue.get().strip().lower() == DEFAULT_USER and pe.get() == DEFAULT_PASS:
                self._tasky_main()
            else:
                messagebox.showerror("Login failed", "Use lisa / testme", parent=self.tasky_box)

        ttk.Button(self.tasky_box, text="Login", command=login).pack(pady=16)
        tk.Label(
            self.tasky_box, text="Default account: lisa / testme",
            bg="#1e1e2e", fg="#888", font=("Segoe UI", 9),
        ).pack()

    def _tasky_main(self):
        for w in self.tasky_box.winfo_children():
            w.destroy()

        top = tk.Frame(self.tasky_box, bg="#1e1e2e")
        top.pack(fill="x", pady=(0, 12))
        tk.Label(
            top, text=f"Welcome, {DEFAULT_USER}",
            font=("Segoe UI", 14, "bold"), bg="#1e1e2e", fg="#7ec8ff",
        ).pack(side="left")
        ttk.Button(top, text="Logout", command=self._tasky_login).pack(side="right")

        add_row = tk.Frame(self.tasky_box, bg="#1e1e2e")
        add_row.pack(fill="x", pady=6)
        self.task_entry = ttk.Entry(add_row)
        self.task_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(add_row, text="Add Task", command=self._tasky_add).pack(side="right")

        list_frame = tk.Frame(self.tasky_box, bg="#1e1e2e")
        list_frame.pack(fill="both", expand=True, pady=8)
        self.task_list = tk.Listbox(
            list_frame, font=("Segoe UI", 11),
            bg="#2a2a3e", fg="#e0e8f0",
            selectbackground="#4361ee", activestyle="none",
        )
        self.task_list.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(list_frame, orient="vertical", command=self.task_list.yview)
        sb.pack(side="right", fill="y")
        self.task_list.configure(yscrollcommand=sb.set)

        ttk.Button(self.tasky_box, text="Delete Selected", command=self._tasky_delete).pack(pady=8)
        self._tasky_refresh()

    def _tasky_refresh(self):
        self.task_list.delete(0, tk.END)
        for t in self.tasks:
            self.task_list.insert(tk.END, t.get("text", ""))

    def _tasky_add(self):
        text = self.task_entry.get().strip()
        if not text:
            return
        self.tasks.append({"text": text})
        save_json(TASKS_FILE, self.tasks)
        self.task_entry.delete(0, tk.END)
        self._tasky_refresh()

    def _tasky_delete(self):
        sel = self.task_list.curselection()
        if not sel:
            return
        if messagebox.askyesno("Delete", "Delete this task?", parent=self.tasky_box):
            del self.tasks[sel[0]]
            save_json(TASKS_FILE, self.tasks)
            self._tasky_refresh()

    # ==================================================================== CRM
    def open_crm(self):
        win = self._window("CRM – Clients", 1020, 700)
        self.clients = []   # start empty – no sample data
        self.crm_box = tk.Frame(win, bg="#f4f6f9")
        self.crm_box.pack(fill="both", expand=True)
        self._crm_login()

    def _crm_login(self):
        for w in self.crm_box.winfo_children():
            w.destroy()
        box = tk.Frame(self.crm_box, bg="white", padx=40, pady=30)
        box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="CRM Login", font=("Segoe UI", 18, "bold"), bg="white").pack(pady=(0, 16))
        ue = ttk.Entry(box, width=30)
        ue.pack(pady=4)
        ue.insert(0, DEFAULT_USER)
        pe = ttk.Entry(box, width=30, show="•")
        pe.pack(pady=4)
        pe.insert(0, DEFAULT_PASS)

        def login():
            if ue.get().strip().lower() == DEFAULT_USER and pe.get() == DEFAULT_PASS:
                self._crm_main()
            else:
                messagebox.showerror("CRM", "Invalid credentials", parent=box)

        ttk.Button(box, text="Login", command=login).pack(pady=16)
        tk.Label(box, text="lisa / testme", bg="white", fg="#888").pack()

    def _crm_main(self):
        for w in self.crm_box.winfo_children():
            w.destroy()

        hdr = tk.Frame(self.crm_box, bg="#1a1a2e")
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="CRM Dashboard",
            font=("Segoe UI", 14, "bold"), bg="#1a1a2e", fg="white",
        ).pack(side="left", padx=16, pady=10)
        ttk.Button(hdr, text="Logout", command=self._crm_login).pack(side="right", padx=12, pady=8)

        # Stats cards
        stats = tk.Frame(self.crm_box, bg="#f4f6f9")
        stats.pack(fill="x", padx=16, pady=10)
        by_state = {}
        for c in self.clients:
            by_state[c["state"]] = by_state.get(c["state"], 0) + 1
        top = max(by_state, key=by_state.get) if by_state else "—"
        for title, val in [
            ("Total Clients", len(self.clients)),
            ("Top State", top),
            ("Records", "none"),
        ]:
            card = tk.Frame(stats, bg="white", padx=18, pady=12)
            card.pack(side="left", padx=6)
            tk.Label(card, text=title, bg="white", fg="#666", font=("Segoe UI", 9)).pack()
            tk.Label(card, text=str(val), bg="white", fg="#1a1a2e",
                     font=("Segoe UI", 16, "bold")).pack()

        # Search bar
        srow = tk.Frame(self.crm_box, bg="#f4f6f9")
        srow.pack(fill="x", padx=16, pady=4)
        tk.Label(srow, text="Search:", bg="#f4f6f9").pack(side="left")
        self.crm_search = ttk.Entry(srow, width=42)
        self.crm_search.pack(side="left", padx=8)
        ttk.Button(srow, text="Filter", command=self._crm_filter).pack(side="left")
        ttk.Button(srow, text="Show All", command=self._crm_show_all).pack(side="left", padx=4)

        # Table
        tf = tk.Frame(self.crm_box)
        tf.pack(fill="both", expand=True, padx=16, pady=8)
        cols = ("id", "name", "email", "suburb", "state", "phone")
        self.crm_tree = ttk.Treeview(tf, columns=cols, show="headings", height=16)
        widths = {"id": 80, "name": 160, "email": 230, "suburb": 130, "state": 60, "phone": 120}
        headings = {"id": "ID", "name": "Name", "email": "Email",
                    "suburb": "Suburb", "state": "State", "phone": "Phone"}
        for c in cols:
            self.crm_tree.heading(c, text=headings[c])
            self.crm_tree.column(c, width=widths[c], anchor="w")
        vsb = ttk.Scrollbar(tf, orient="vertical", command=self.crm_tree.yview)
        self.crm_tree.configure(yscrollcommand=vsb.set)
        self.crm_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self._crm_fill(self.clients)

    def _crm_fill(self, data):
        self.crm_tree.delete(*self.crm_tree.get_children())
        for c in data:
            self.crm_tree.insert("", "end", values=(
                c["id"], f"{c['first']} {c['last']}", c["email"],
                c["suburb"], c["state"], c["phone"],
            ))

    def _crm_filter(self):
        q = self.crm_search.get().strip().lower()
        if not q:
            self._crm_fill(self.clients)
            return
        filtered = [
            c for c in self.clients
            if any(q in str(c[k]).lower() for k in ("first", "last", "email", "suburb", "state"))
        ]
        self._crm_fill(filtered)

    def _crm_show_all(self):
        self.crm_search.delete(0, tk.END)
        self._crm_fill(self.clients)

    # ============================================================ APPOINTMENTS
    def open_appointments(self):
        win = self._window("Appointments", 980, 660)
        self.appts = load_json(APPTS_FILE, [])
        self.appt_box = tk.Frame(win, bg="#f4f6f9")
        self.appt_box.pack(fill="both", expand=True)
        self._appt_login()

    def _appt_login(self):
        for w in self.appt_box.winfo_children():
            w.destroy()
        box = tk.Frame(self.appt_box, bg="white", padx=40, pady=30)
        box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="Appointments Login", font=("Segoe UI", 18, "bold"), bg="white").pack(pady=(0, 16))
        ue = ttk.Entry(box, width=30)
        ue.pack(pady=4)
        ue.insert(0, DEFAULT_USER)
        pe = ttk.Entry(box, width=30, show="•")
        pe.pack(pady=4)
        pe.insert(0, DEFAULT_PASS)

        def login():
            if ue.get().strip().lower() == DEFAULT_USER and pe.get() == DEFAULT_PASS:
                self._appt_main()
            else:
                messagebox.showerror("Appointments", "Invalid credentials", parent=box)

        ttk.Button(box, text="Login", command=login).pack(pady=16)

    def _appt_main(self):
        for w in self.appt_box.winfo_children():
            w.destroy()

        hdr = tk.Frame(self.appt_box, bg="#1a1a2e")
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="Appointments",
            font=("Segoe UI", 14, "bold"), bg="#1a1a2e", fg="white",
        ).pack(side="left", padx=16, pady=10)
        ttk.Button(hdr, text="Logout", command=self._appt_login).pack(side="right", padx=12, pady=8)

        form = tk.LabelFrame(self.appt_box, text=" Add Appointment ", padx=12, pady=8, bg="#f4f6f9")
        form.pack(fill="x", padx=16, pady=10)

        self.appt_fields = {}
        specs = [
            ("Title", "title", 32),
            ("Client", "client", 26),
            ("Date (YYYY-MM-DD)", "date", 14),
            ("Time (HH:MM)", "time", 8),
            ("Status", "status", 12),
        ]
        for r, (label, key, width) in enumerate(specs):
            tk.Label(form, text=label, bg="#f4f6f9").grid(row=r, column=0, sticky="w", pady=3)
            e = ttk.Entry(form, width=width)
            e.grid(row=r, column=1, sticky="w", padx=8, pady=3)
            self.appt_fields[key] = e

        self.appt_fields["status"].insert(0, "scheduled")
        self.appt_fields["date"].insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.appt_fields["time"].insert(0, "09:00")

        ttk.Button(form, text="Add", command=self._appt_add).grid(row=len(specs), column=1, sticky="w", pady=8)

        tf = tk.Frame(self.appt_box)
        tf.pack(fill="both", expand=True, padx=16, pady=6)
        cols = ("title", "client", "date", "time", "status")
        self.appt_tree = ttk.Treeview(tf, columns=cols, show="headings")
        for c, w, h in [
            ("title", 200, "Title"),
            ("client", 150, "Client"),
            ("date", 110, "Date"),
            ("time", 70, "Time"),
            ("status", 90, "Status"),
        ]:
            self.appt_tree.heading(c, text=h)
            self.appt_tree.column(c, width=w)
        vsb = ttk.Scrollbar(tf, orient="vertical", command=self.appt_tree.yview)
        self.appt_tree.configure(yscrollcommand=vsb.set)
        self.appt_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        bf = tk.Frame(self.appt_box, bg="#f4f6f9")
        bf.pack(fill="x", padx=16, pady=6)
        ttk.Button(bf, text="Delete Selected", command=self._appt_delete).pack(side="left")

        self._appt_refresh()

    def _appt_add(self):
        data = {k: v.get().strip() for k, v in self.appt_fields.items()}
        if not data["title"] or not data["client"]:
            messagebox.showwarning("Appointments", "Title and Client are required", parent=self.appt_box)
            return
        self.appts.append(data)
        save_json(APPTS_FILE, self.appts)
        for k, e in self.appt_fields.items():
            if k not in ("status", "date", "time"):
                e.delete(0, tk.END)
        self._appt_refresh()

    def _appt_refresh(self):
        self.appt_tree.delete(*self.appt_tree.get_children())
        for a in self.appts:
            self.appt_tree.insert("", "end", values=(
                a.get("title", ""), a.get("client", ""),
                a.get("date", ""), a.get("time", ""), a.get("status", ""),
            ))

    def _appt_delete(self):
        sel = self.appt_tree.selection()
        if not sel:
            return
        idx = self.appt_tree.index(sel[0])
        if messagebox.askyesno("Delete", "Delete this appointment?", parent=self.appt_box):
            del self.appts[idx]
            save_json(APPTS_FILE, self.appts)
            self._appt_refresh()


if __name__ == "__main__":
    TaskyDesktop().mainloop()
