#!/usr/bin/env python3
import os
import csv
import pyperclip
import calendar
import datetime
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from typing import Dict, List, Tuple, Optional
import customtkinter as ctk
import re

# ---------------- Appearance ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# ---------------- Data / Config ----------------
INDIAN_STATES = [
    "Unknown",
    "Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh","Goa","Gujarat",
    "Haryana","Himachal Pradesh","Jharkhand","Karnataka","Kerala","Madhya Pradesh",
    "Maharashtra","Manipur","Meghalaya","Mizoram","Nagaland","Odisha","Punjab",
    "Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura","Uttar Pradesh",
    "Uttarakhand","West Bengal",
    "Andaman and Nicobar Islands","Chandigarh","Dadra and Nagar Haveli and Daman and Diu",
    "Delhi","Jammu and Kashmir","Ladakh","Lakshadweep","Puducherry"
]

MAPS = [f"Map {i}" for i in range(1, 13)]
MAPS_7_12 = [f"Map {i}" for i in range(7, 13)]
SERVERS = ["ASIA", "EU", "TR", "USA", "SA"]

# NOTE: "Tag" renamed to "Tag ID" and a new "Tags" column added next to "Note"
# Added new table "Other Clan" with headers: Tag ID, Name, Note, Tags, Clan
TABLES = {
    "Clan": {"file": "clan_table.csv", "headers": ["Tag ID","Name","State","Map","Role","Status","Discord ID","Note","Tags"]},
    "Blacklisted": {"file": "blacklisted_table.csv", "headers": ["Tag ID","Name","Reason","Note","Tags","Proof"]},
    "Removed": {"file": "removed_table.csv", "headers": ["Tag ID","Name","Reason","Note","Tags","Proof"]},
    "Left": {"file": "left_table.csv", "headers": ["Tag ID","Name","Reason","Note","Tags","Proof"]},
    "Other Clan": {"file": "other_clan_table.csv", "headers": ["Tag ID","Name","Note","Tags","Clan"]}
}

PAGE_SIZE = 30
MONSTER_CSV = "monster_hunt.csv"
MONSTER_LOG = "monster_hunt_log.csv"  # audit log

# ---------------- Treeview style helper ----------------
def apply_treeview_style():
    style = ttk.Style()
    try:
        style.theme_use("default")
    except Exception:
        pass
    style.configure("Custom.Treeview",
                    background="#0b0b0b",
                    fieldbackground="#0b0b0b",
                    foreground="#e5e7eb",
                    rowheight=26,
                    bordercolor="#374151",
                    borderwidth=1,
                    relief="flat")
    style.configure("Custom.Treeview.Heading",
                    background="#111827",
                    foreground="#f1c40f",
                    relief="raised")
    style.map("Custom.Treeview",
              background=[("selected", "#1f2937")],
              foreground=[("selected", "#ffffff")])

# ---------------- Helpers for monster CSV & log ----------------
def ensure_dir_for_file(path: str):
    d = os.path.dirname(path)
    if d and not os.path.exists(d):
        os.makedirs(d, exist_ok=True)

def load_monster_csv() -> Dict[str, Dict[str, Dict]]:
    data: Dict[str, Dict[str, Dict]] = {}
    if not os.path.exists(MONSTER_CSV):
        return data
    try:
        with open(MONSTER_CSV, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                month = (row.get("month") or "").strip()
                day = (row.get("day") or "").strip()
                if not month or not day:
                    continue
                if month not in data:
                    data[month] = {}
                members = row.get("members", "")
                try:
                    members_val = int(members) if members != "" else ""
                except Exception:
                    members_val = ""
                data[month][day] = {
                    "members": members_val,
                    "time": row.get("time", "") or "",
                    "map": row.get("map", "") or "",
                    "server": row.get("server", "") or "",
                    "done": (row.get("done", "").strip().lower() in ("1","true","yes","y")),
                    "note": row.get("note", "") or "",
                    "proof": row.get("proof", "") or ""
                }
    except Exception:
        pass
    return data

def prune_keep_recent_months(data: Dict[str, Dict[str, Dict]]):
    try:
        today = datetime.date.today()
        cur_key = f"{today.year:04d}-{today.month:02d}"
        prev_date = (today.replace(day=15) - datetime.timedelta(days=31))
        prev_key = f"{prev_date.year:04d}-{prev_date.month:02d}"
        allowed = {cur_key, prev_key}
        for k in list(data.keys()):
            if k not in allowed:
                data.pop(k, None)
    except Exception:
        pass

def save_monster_csv(data: Dict[str, Dict[str, Dict]]):
    ensure_dir_for_file(MONSTER_CSV)
    try:
        prune_keep_recent_months(data)
        with open(MONSTER_CSV, "w", newline="", encoding="utf-8") as f:
            fieldnames = ["month","day","members","time","map","server","done","note","proof"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for month in sorted(data.keys()):
                for day in sorted(data[month].keys(), key=lambda x: int(x)):
                    rec = data[month][day]
                    writer.writerow({
                        "month": month,
                        "day": day,
                        "members": rec.get("members", ""),
                        "time": rec.get("time", ""),
                        "map": rec.get("map", ""),
                        "server": rec.get("server", ""),
                        "done": "1" if rec.get("done") else "0",
                        "note": rec.get("note", ""),
                        "proof": rec.get("proof", "")
                    })
    except Exception:
        pass

def append_monster_log(action: str, year: int, month: int, day: int, before: Dict = None, after: Dict = None):
    ensure_dir_for_file(MONSTER_LOG)
    try:
        with open(MONSTER_LOG, "a", newline="", encoding="utf-8") as f:
            fieldnames = ["timestamp","action","month","day","before","after"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if f.tell() == 0:
                writer.writeheader()
            ts = datetime.datetime.now().isoformat()
            writer.writerow({
                "timestamp": ts,
                "action": action,
                "month": f"{year:04d}-{month:02d}",
                "day": str(day),
                "before": str(before or {}),
                "after": str(after or {})
            })
    except Exception:
        pass

def read_monster_log() -> List[Dict]:
    if not os.path.exists(MONSTER_LOG):
        return []
    try:
        with open(MONSTER_LOG, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)
    except Exception:
        return []

def undo_last_monster_action() -> Optional[str]:
    logs = read_monster_log()
    if not logs:
        return None
    last = logs[-1]
    try:
        month_key = last.get("month", "")
        day = last.get("day", "")
        before_str = last.get("before", "")
        after_str = last.get("after", "")
        def safe_eval(s):
            try:
                return eval(s, {"__builtins__": None}, {})
            except Exception:
                return {}
        before = safe_eval(before_str)
        monster_data = load_monster_csv()
        if before:
            if month_key not in monster_data:
                monster_data[month_key] = {}
            monster_data[month_key][day] = before
        else:
            if month_key in monster_data and day in monster_data[month_key]:
                monster_data[month_key].pop(day, None)
        prune_keep_recent_months(monster_data)
        save_monster_csv(monster_data)
        remaining = logs[:-1]
        ensure_dir_for_file(MONSTER_LOG)
        with open(MONSTER_LOG, "w", newline="", encoding="utf-8") as f:
            fieldnames = ["timestamp","action","month","day","before","after"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in remaining:
                writer.writerow(r)
        return f"Undid last action: {last.get('action')} on {month_key}-{day}"
    except Exception as e:
        return f"Failed to undo: {e}"

# ---------------- Utility for heatmap color ----------------
def heatmap_color_for_value(val: int, max_val: int) -> str:
    try:
        if max_val <= 0:
            max_val = 1
        ratio = max(0.0, min(1.0, float(val) / float(max_val)))
        # softer pastel gradient from very light green to teal
        r0, g0, b0 = (240, 253, 244)
        r1, g1, b1 = (34, 197, 94)
        r = int(r0 + (r1 - r0) * ratio)
        g = int(g0 + (g1 - g0) * ratio)
        b = int(b0 + (b1 - b0) * ratio)
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return "#f0f0f0"

# ---------------- Normalization helper for Tag ID ----------------
def normalize_tag_input(s: str) -> str:
    """Keep only letters and digits, convert to uppercase."""
    if s is None:
        return ""
    filtered = re.sub(r'[^A-Za-z0-9]', '', s)
    return filtered.upper()

# ---------------- Normalization helper for Discord ID ----------------
def normalize_discord_input(s: str) -> str:
    """Trim and normalize Discord ID for comparison (keep letters, digits, #, -, _)."""
    if s is None:
        return ""
    s = s.strip()
    filtered = re.sub(r'[^A-Za-z0-9#\-_]', '', s)
    return filtered

# ---------------- Tag editor widget helper ----------------
class TagEditor:
    """
    Simple tag editor widget that mimics YouTube-style tags:
    - Displays tags as small boxes with text and an 'x' button to remove.
    - Has a '+' button to add a new tag via a small entry.
    - Stores tags as a list of strings.
    """
    def __init__(self, parent, initial: Optional[str] = ""):
        self.frame = tk.Frame(parent, bg="#0b0b0b")
        self._tags: List[str] = []
        self._chips_frame = tk.Frame(self.frame, bg="#0b0b0b")
        self._chips_frame.pack(side="left", fill="x", expand=True, padx=(0,4))
        self._add_btn = tk.Button(self.frame, text="+", width=2, command=self._show_add_entry, bg="#334155", fg="#ffffff")
        self._add_btn.pack(side="right", padx=(4,0))
        self._add_entry = None
        if initial:
            # initial may be comma-separated
            parts = [p.strip() for p in initial.split(",") if p.strip()]
            for p in parts:
                self.add_tag(p)
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
    def grid(self, **kwargs):
        self.frame.grid(**kwargs)
    def place(self, **kwargs):
        self.frame.place(**kwargs)
    def _render_chips(self):
        for w in list(self._chips_frame.winfo_children()):
            w.destroy()
        for t in self._tags:
            chip = tk.Frame(self._chips_frame, bg="#f3f4f6", bd=0, padx=6, pady=2)
            chip.pack(side="left", padx=(0,6), pady=2)
            lbl = tk.Label(chip, text=t, bg="#f3f4f6", fg="#0b0b0b")
            lbl.pack(side="left")
            btn = tk.Button(chip, text="x", bg="#f3f4f6", fg="#ef4444", bd=0, padx=4, command=lambda tt=t: self.remove_tag(tt))
            btn.pack(side="left", padx=(6,0))
    def _show_add_entry(self):
        if self._add_entry and self._add_entry.winfo_exists():
            return
        self._add_entry = tk.Entry(self.frame, width=20)
        self._add_entry.pack(side="right", padx=(4,0))
        self._add_entry.focus_set()
        self._add_entry.bind("<Return>", lambda e: self._add_from_entry())
        self._add_entry.bind("<Escape>", lambda e: self._hide_add_entry())
    def _hide_add_entry(self):
        try:
            if self._add_entry:
                self._add_entry.destroy()
        except Exception:
            pass
        self._add_entry = None
    def _add_from_entry(self):
        if not self._add_entry:
            return
        txt = self._add_entry.get().strip()
        self._hide_add_entry()
        if not txt:
            return
        # split by commas if user pasted multiple
        parts = [p.strip() for p in txt.split(",") if p.strip()]
        for p in parts:
            self.add_tag(p)
    def add_tag(self, tag: str):
        tag = tag.strip()
        if not tag:
            return
        # avoid duplicates (case-insensitive)
        if any(tag.lower() == t.lower() for t in self._tags):
            return
        self._tags.append(tag)
        self._render_chips()
    def remove_tag(self, tag: str):
        self._tags = [t for t in self._tags if t.lower() != tag.lower()]
        self._render_chips()
    def get_tags(self) -> List[str]:
        return list(self._tags)
    def set_tags_from_csv(self, csv_str: str):
        self._tags = [p.strip() for p in (csv_str or "").split(",") if p.strip()]
        self._render_chips()

# ---------------- Main Application ----------------
class DesiClanManager(ctk.CTk):
    def __init__(self):
        super().__init__()
        apply_treeview_style()

        self.title("Desi Clan — Actions")
        self.geometry("320x520")
        self.resizable(False, False)
        self.configure(fg_color="#050505")

        self._undo_stack: List[Dict] = []
        self._open_popups: set = set()
        self._view_notify_label: Optional[ctk.CTkLabel] = None

        self._last_view_window: Optional[tk.Toplevel] = None
        self._last_view_tree: Optional[ttk.Treeview] = None
        self._last_view_table_var: Optional[tk.StringVar] = None
        self._last_view_filter_var: Optional[tk.StringVar] = None
        self._last_view_page_var: Optional[tk.IntVar] = None

        self._build_action_panel()

        self.bind("<F8>", lambda e: self.quick_add())
        self.bind_all("<Control-f>", lambda e: self.show_search(e))
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        if not os.path.exists(MONSTER_CSV):
            save_monster_csv({})
        if not os.path.exists(MONSTER_LOG):
            append_monster_log("init", datetime.date.today().year, datetime.date.today().month, 0, before={}, after={})

    # ---------------- Action Panel ----------------
    def _build_action_panel(self):
        panel = ctk.CTkFrame(self, fg_color="#0b0b0b", corner_radius=10)
        panel.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(panel, text="Desi Clan — Actions", text_color="#f1c40f",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(8, 6))
        ctk.CTkLabel(panel, text="Quick controls for in-game use", text_color="#e5e7eb",
                     font=ctk.CTkFont(size=10)).pack(pady=(0, 8))

        btn_kwargs = {"width": 260, "height": 52, "corner_radius": 8, "font": ctk.CTkFont(size=12, weight="bold")}
        ctk.CTkButton(panel, text="⚔️ Quick Add (F8)", fg_color="#b91c1c", hover_color="#ef4444",
                      command=self.quick_add, **btn_kwargs).pack(pady=(6, 6))
        ctk.CTkButton(panel, text="👁️ View & Manage", fg_color="#6b21a8", hover_color="#7e22ce",
                      command=self.show_view_window, **btn_kwargs).pack(pady=(6, 6))
        ctk.CTkButton(panel, text="🔍 Global Search (Ctrl+F)", fg_color="#1e3a8a", hover_color="#1e40af",
                      command=self.show_search, **btn_kwargs).pack(pady=(6, 6))
        ctk.CTkButton(panel, text="🐉 Monster Hunt", fg_color="#0f766e", hover_color="#115e59",
                      command=self.show_monster_hunt, **btn_kwargs).pack(pady=(6, 6))
        ctk.CTkButton(panel, text="⚙️ Settings", fg_color="#334155", hover_color="#475569",
                      command=self.show_settings, **btn_kwargs).pack(pady=(6, 6))

        status_frame = ctk.CTkFrame(panel, fg_color="transparent")
        status_frame.pack(fill="x", pady=(12, 6))
        self.status = ctk.CTkLabel(status_frame, text="Ready • F8 Quick Add • Ctrl+F Search",
                                   font=ctk.CTkFont(size=9), text_color="#fca5a5")
        self.status.pack(side="left", padx=(8, 6))
        ctk.CTkButton(status_frame, text="☠️ Exit", width=80, height=36,
                      fg_color="#4c1d95", hover_color="#6b21a8",
                      command=self.on_close).pack(side="right", padx=(6, 8))

    # ---------------- CSV helpers for tables ----------------
    def ensure_csv(self, table_name: str):
        if table_name not in TABLES:
            return
        cfg = TABLES[table_name]
        if not os.path.exists(cfg["file"]):
            try:
                ensure_dir_for_file(cfg["file"])
                with open(cfg["file"], "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=cfg["headers"])
                    writer.writeheader()
            except Exception as e:
                messagebox.showerror("File Error", f"Unable to create {cfg['file']}: {e}")

    def load_table(self, table_name: str) -> List[Dict]:
        if table_name not in TABLES:
            return []
        try:
            with open(TABLES[table_name]["file"], "r", newline="", encoding="utf-8") as f:
                return list(csv.DictReader(f))
        except FileNotFoundError:
            return []
        except Exception:
            return []

    def load_all_rows(self) -> List[Tuple[str, Dict]]:
        all_rows = []
        for t in TABLES.keys():
            rows = self.load_table(t)
            for r in rows:
                all_rows.append((t, r))
        return all_rows

    def write_table(self, table_name: str, rows: List[Dict]):
        if table_name not in TABLES:
            return
        try:
            ensure_dir_for_file(TABLES[table_name]["file"])
            with open(TABLES[table_name]["file"], "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=TABLES[table_name]["headers"])
                writer.writeheader()
                for r in rows:
                    writer.writerow({h: r.get(h, "") for h in TABLES[table_name]["headers"]})
        except Exception as e:
            messagebox.showerror("File Error", f"Unable to write {TABLES[table_name]['file']}: {e}")

    # ---------------- Action message helpers ----------------
    def notify_view(self, message: str, timeout: int = 3000):
        try:
            if self._view_notify_label and self._view_notify_label.winfo_exists():
                self._view_notify_label.configure(text=message, text_color="#86efac")
                def _clear():
                    try:
                        if self._view_notify_label and self._view_notify_label.winfo_exists():
                            self._view_notify_label.configure(text="")
                    except Exception:
                        pass
                self.after(timeout, _clear)
        except Exception:
            pass

    def _set_tree_action_message(self, tree: ttk.Treeview, message: str, success: bool = True, timeout: int = 4000):
        try:
            lbl = getattr(tree, "_action_label", None)
            color = "#86efac" if success else "#fca5a5"
            if lbl and lbl.winfo_exists():
                lbl.configure(text=message, text_color=color)
                def _clear():
                    try:
                        if lbl and lbl.winfo_exists():
                            lbl.configure(text="")
                    except Exception:
                        pass
                self.after(timeout, _clear)
            else:
                try:
                    self.status.configure(text=message, text_color=color)
                    self.after(timeout, lambda: self.status.configure(text="Ready • F8 Quick Add • Ctrl+F Search", text_color="#fca5a5"))
                except Exception:
                    pass
        except Exception:
            pass

    # ---------------- Quick Add ----------------
    def quick_add(self):
        win = ctk.CTkToplevel(self)
        win.title("Quick Add")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color="#050505")

        header = ctk.CTkLabel(win, text="Quick Add Player", text_color="#f1c40f",
                              font=ctk.CTkFont(size=14, weight="bold"))
        header.pack(pady=(10, 6), padx=12)

        table_var = tk.StringVar(value="Clan")
        table_combo = ctk.CTkComboBox(win, values=list(TABLES.keys()), variable=table_var, width=220)
        table_combo.pack(pady=(0, 8), padx=12)
        table_combo.configure(command=lambda v: table_var.set(v))

        scroll = ctk.CTkScrollableFrame(win, height=300, fg_color="#0b0b0b")
        scroll.pack(fill="both", expand=True, padx=12, pady=8)

        entries: Dict[str, object] = {}
        combo_defaults: Dict[str, str] = {}

        def create_fields():
            for w in scroll.winfo_children():
                w.destroy()
            entries.clear()
            combo_defaults.clear()

            ctk.CTkLabel(scroll, text="Player Tag ID *", text_color="#fecaca").pack(anchor="w", pady=(6, 4))
            tagf = ctk.CTkFrame(scroll, fg_color="transparent")
            tagf.pack(fill="x", pady=(0, 6))

            # Use a StringVar for live normalization
            tag_var = tk.StringVar(value="")
            def _on_tag_change(*_):
                cur = tag_var.get()
                norm = normalize_tag_input(cur)
                if cur != norm:
                    # set normalized value without causing recursion issues
                    tag_var.set(norm)
            tag_var.trace_add("write", lambda *a: _on_tag_change())

            entries["Tag ID"] = ctk.CTkEntry(tagf, width=300, height=30, textvariable=tag_var)
            entries["Tag ID"].pack(side="left", padx=(0, 8))

            def paste_to_tag():
                try:
                    txt = pyperclip.paste() or ""
                    txt = normalize_tag_input(txt)
                    tag_var.set(txt)
                except Exception:
                    pass

            ctk.CTkButton(tagf, text="📋 Paste", width=80, height=30,
                          command=paste_to_tag).pack(side="left")

            ctk.CTkLabel(scroll, text="In-game Name", text_color="#fecaca").pack(anchor="w", pady=(8, 4))
            entries["Name"] = ctk.CTkEntry(scroll, width=420, height=30)
            entries["Name"].pack(pady=4)

            sel = table_var.get()
            if sel == "Clan":
                for label, key, vals, default in [
                    ("State", "State", INDIAN_STATES, "Unknown"),
                    ("Map", "Map", MAPS, "Map 1"),
                    # Role list reordered so "Under Check" appears at the top for easier selection
                    ("Role", "Role", ["Under Check", "Member", "Elder", "Co-Leader"], "Member"),
                    ("Status", "Status", ["Active", "On Leave"], "Active")
                ]:
                    ctk.CTkLabel(scroll, text=label, text_color="#fecaca").pack(anchor="w", pady=(8, 4))
                    entries[key] = ctk.CTkComboBox(scroll, values=vals, width=420)
                    entries[key].set(default)
                    entries[key].pack(pady=4)
                    combo_defaults[key] = default
                for f in ["Discord ID", "Note"]:
                    ctk.CTkLabel(scroll, text=f, text_color="#fecaca").pack(anchor="w", pady=(8, 4))
                    entries[f] = ctk.CTkEntry(scroll, width=420, height=30)
                    entries[f].pack(pady=4)
                # Tags editor (YouTube-style chips)
                ctk.CTkLabel(scroll, text="Tags (click + to add)", text_color="#fecaca").pack(anchor="w", pady=(8, 4))
                tags_container = tk.Frame(scroll, bg="#0b0b0b")
                tags_container.pack(fill="x", pady=(0,6))
                tag_editor = TagEditor(tags_container, initial="")
                tag_editor.pack(fill="x")
                entries["Tags"] = tag_editor
            elif sel == "Other Clan":
                # Simpler fields for Other Clan
                for f in ["Note", "Clan"]:
                    ctk.CTkLabel(scroll, text=f, text_color="#fecaca").pack(anchor="w", pady=(8, 4))
                    entries[f] = ctk.CTkEntry(scroll, width=420, height=30)
                    entries[f].pack(pady=4)
                # Tags for Other Clan
                ctk.CTkLabel(scroll, text="Tags (click + to add)", text_color="#fecaca").pack(anchor="w", pady=(8, 4))
                tags_container = tk.Frame(scroll, bg="#0b0b0b")
                tags_container.pack(fill="x", pady=(0,6))
                tag_editor = TagEditor(tags_container, initial="")
                tag_editor.pack(fill="x")
                entries["Tags"] = tag_editor
            else:
                for f in ["Reason", "Note", "Proof"]:
                    ctk.CTkLabel(scroll, text=f, text_color="#fecaca").pack(anchor="w", pady=(8, 4))
                    entries[f] = ctk.CTkEntry(scroll, width=420, height=30)
                    entries[f].pack(pady=4)
                # Tags for non-clan tables too
                ctk.CTkLabel(scroll, text="Tags (click + to add)", text_color="#fecaca").pack(anchor="w", pady=(8, 4))
                tags_container = tk.Frame(scroll, bg="#0b0b0b")
                tags_container.pack(fill="x", pady=(0,6))
                tag_editor = TagEditor(tags_container, initial="")
                tag_editor.pack(fill="x")
                entries["Tags"] = tag_editor

            try:
                entries["Tag ID"].focus_set()
                entries["Tag ID"].select_range(0, "end")
            except Exception:
                pass

        table_var.trace_add("write", lambda *a: create_fields())
        create_fields()

        keep_open_var = tk.BooleanVar(value=False)
        chk_frame = ctk.CTkFrame(win, fg_color="transparent")
        chk_frame.pack(fill="x", padx=12)
        ctk.CTkCheckBox(chk_frame, text="Keep Quick Add open after save",
                        variable=keep_open_var, onvalue=True, offvalue=False).pack(anchor="w", pady=(4, 0))

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(8, 10), padx=12)
        save_btn = ctk.CTkButton(btn_frame, text="💀 SAVE (Enter)", height=36, fg_color="#991b1b",
                                 command=lambda: self.save_quick(win, entries, table_var.get(), keep_open_var.get(), combo_defaults))
        save_btn.pack(side="left", padx=(0, 8))
        back_btn = ctk.CTkButton(btn_frame, text="← Back", height=36, fg_color="#334155",
                                 command=lambda: self._unregister_and_close(win))
        back_btn.pack(side="left")

        win.bind("<Return>", lambda e: self.save_quick(win, entries, table_var.get(), keep_open_var.get(), combo_defaults))
        win.bind("<Escape>", lambda e: self._unregister_and_close(win))

        self._autosize_and_center(win, padding=(20, 20), min_size=(420, 320), center_on="screen")

    def save_quick(self, win, entries: Dict[str, object], table_name: str, keep_open: bool = False, combo_defaults: Dict[str, str] = None):
        tag_widget = entries.get("Tag ID")
        if not tag_widget:
            messagebox.showerror("Error", "Player Tag ID is mandatory!")
            return
        # Ensure normalization on save
        try:
            raw_tag = tag_widget.get()
            tag_val = normalize_tag_input(raw_tag)
        except Exception:
            tag_val = ""
        if not tag_val:
            messagebox.showerror("Error", "Player Tag ID is mandatory and must contain letters or numbers.")
            return

        name_val = entries.get("Name").get().strip() if "Name" in entries else ""

        # Build data dict based on headers
        data = {h: "" for h in TABLES[table_name]["headers"]}
        data["Tag ID"] = tag_val
        data["Name"] = name_val
        for h in TABLES[table_name]["headers"]:
            if h in entries and h not in ("Tag ID", "Name"):
                widget = entries[h]
                try:
                    if isinstance(widget, TagEditor):
                        data[h] = ",".join(widget.get_tags())
                    elif isinstance(widget, ctk.CTkComboBox):
                        data[h] = widget.get().strip()
                    elif isinstance(widget, ctk.CTkEntry):
                        data[h] = widget.get().strip()
                    else:
                        # fallback
                        try:
                            data[h] = widget.get().strip()
                        except Exception:
                            data[h] = ""
                except Exception:
                    data[h] = ""

        # Normalize Discord ID if present (non-UI safety/validation change)
        if "Discord ID" in data:
            data["Discord ID"] = normalize_discord_input(data.get("Discord ID", ""))

        token = tag_val.lower()
        if token:
            for tbl, row in self.load_all_rows():
                existing_tag = normalize_tag_input((row.get("Tag ID") or "")).strip().lower()
                if existing_tag == token:
                    details_lines = [f"{h}: {row.get(h,'')}" for h in TABLES[tbl]["headers"]]
                    details = "\n".join(details_lines)
                    messagebox.showerror("Duplicate Tag ID",
                                         f"Player Tag ID '{tag_val}' already exists in table '{tbl}'.\n\nExisting record details:\n\n{details}")
                    return

        # Enforce unique Discord ID across all tables (if provided and non-empty) - non-UI safety/validation change
        discord_val = data.get("Discord ID", "").strip()
        if discord_val:
            normalized = normalize_discord_input(discord_val).lower()
            for tbl, row in self.load_all_rows():
                existing = normalize_discord_input((row.get("Discord ID") or "").strip()).lower()
                if existing and existing == normalized:
                    existing_tag = normalize_tag_input(row.get("Tag ID") or "")
                    # If same tag and same table, allow (rare)
                    if existing_tag.lower() == tag_val.lower():
                        continue
                    details_lines = [f"{h}: {row.get(h,'')}" for h in TABLES[tbl]["headers"]]
                    details = "\n".join(details_lines)
                    messagebox.showerror("Duplicate Discord ID",
                                         f"Discord ID '{discord_val}' already exists in table '{tbl}'.\n\nExisting record details:\n\n{details}\n\nPlease resolve duplicates before adding.")
                    return

        self.ensure_csv(table_name)
        try:
            with open(TABLES[table_name]["file"], "a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=TABLES[table_name]["headers"])
                writer.writerow({h: data.get(h, "") for h in TABLES[table_name]["headers"]})
            self._set_tree_action_message(None, f"Saved {tag_val} to {table_name}", success=True)
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save record: {e}")
            return

        if not keep_open:
            self._unregister_and_close(win)
        else:
            # clear fields for next entry
            try:
                entries["Tag ID"].delete(0, "end")
                if "Name" in entries:
                    entries["Name"].delete(0, "end")
                if "Discord ID" in entries:
                    entries["Discord ID"].delete(0, "end")
                if "Note" in entries:
                    entries["Note"].delete(0, "end")
                if "Tags" in entries and isinstance(entries["Tags"], TagEditor):
                    entries["Tags"].set_tags_from_csv("")
                entries["Tag ID"].focus_set()
            except Exception:
                pass

    # ---------------- View & Manage Window ----------------
    def show_view_window(self):
        win = ctk.CTkToplevel(self)
        win.title("View & Manage Records")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color="#050505")

        header = ctk.CTkLabel(win, text="View & Manage Records", text_color="#f1c40f",
                              font=ctk.CTkFont(size=14, weight="bold"))
        header.pack(pady=(8, 6))

        top_frame = ctk.CTkFrame(win, fg_color="transparent")
        top_frame.pack(fill="x", padx=8)

        table_var = tk.StringVar(value="Clan")
        table_combo = ctk.CTkComboBox(top_frame, values=list(TABLES.keys()), variable=table_var, width=180)
        table_combo.pack(side="left", padx=(0,8))
        table_combo.configure(command=lambda v: refresh_table())

        filter_var = tk.StringVar(value="")
        filter_entry = ctk.CTkEntry(top_frame, textvariable=filter_var, width=220)
        filter_entry.pack(side="left", padx=(0,8))
        ctk.CTkLabel(top_frame, text="Filter (Tag/Name/Discord)", text_color="#e5e7eb").pack(side="left", padx=(0,8))

        tree_frame = ctk.CTkFrame(win, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=8, pady=8)

        tree = ttk.Treeview(tree_frame, show="headings", style="Custom.Treeview")
        tree.pack(fill="both", expand=True)
        tree._action_label = ctk.CTkLabel(win, text="", text_color="#86efac", fg_color="transparent")
        tree._action_label.pack(pady=(0,8))

        def refresh_table():
            tbl = table_var.get()
            rows = self.load_table(tbl)
            headers = TABLES[tbl]["headers"]
            tree["columns"] = tuple(headers)
            for h in headers:
                tree.heading(h, text=h)
                tree.column(h, width=120, anchor="w")
            for r in tree.get_children():
                tree.delete(r)
            f = filter_var.get().strip().lower()
            for r in rows:
                if f:
                    tag = (r.get("Tag ID") or "").lower()
                    name = (r.get("Name") or "").lower()
                    discord = (r.get("Discord ID") or "").lower()
                    if f not in tag and f not in name and f not in discord:
                        continue
                values = [r.get(h, "") for h in headers]
                tree.insert("", "end", values=values)

        def delete_selected():
            tbl = table_var.get()
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Delete", "Select a row to delete.")
                return
            if not messagebox.askyesno("Confirm Delete", "Delete selected rows?"):
                return
            rows = self.load_table(tbl)
            headers = TABLES[tbl]["headers"]
            to_delete = []
            for s in sel:
                vals = tree.item(s, "values")
                if "Tag ID" in headers:
                    try:
                        tag = vals[headers.index("Tag ID")]
                    except Exception:
                        tag = None
                else:
                    tag = None
                if tag:
                    to_delete.append(normalize_tag_input(tag))
            new_rows = [r for r in rows if normalize_tag_input(r.get("Tag ID") or "") not in to_delete]
            self.write_table(tbl, new_rows)
            refresh_table()
            self._set_tree_action_message(tree, "Deleted selected rows", success=True)

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=8, pady=(0,8))
        ctk.CTkButton(btn_frame, text="Delete Selected", fg_color="#991b1b", command=delete_selected).pack(side="left", padx=(0,8))
        ctk.CTkButton(btn_frame, text="Refresh", fg_color="#334155", command=refresh_table).pack(side="left", padx=(0,8))
        ctk.CTkButton(btn_frame, text="Export CSV", fg_color="#0f766e", command=lambda: self._export_table_csv(table_var.get())).pack(side="left", padx=(0,8))

        refresh_table()
        self._autosize_and_center(win, padding=(20, 20), min_size=(640, 480), center_on="screen")

    def _export_table_csv(self, table_name: str):
        rows = self.load_table(table_name)
        if not rows:
            messagebox.showinfo("Export", "No rows to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")], initialfile=f"{table_name}.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=TABLES[table_name]["headers"])
                writer.writeheader()
                for r in rows:
                    writer.writerow({h: r.get(h, "") for h in TABLES[table_name]["headers"]})
            messagebox.showinfo("Export", f"Exported {len(rows)} rows to {path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {e}")

    # ---------------- Duplicate helpers (non-UI safety/validation) ----------------
    def find_duplicate_discord_ids(self) -> Dict[str, List[Tuple[str, Dict]]]:
        mapping: Dict[str, List[Tuple[str, Dict]]] = {}
        for tbl in TABLES.keys():
            rows = self.load_table(tbl)
            for r in rows:
                d = (r.get("Discord ID") or "").strip()
                if not d:
                    continue
                key = normalize_discord_input(d)
                if not key:
                    continue
                mapping.setdefault(key, []).append((tbl, r))
        return {k: v for k, v in mapping.items() if len(v) > 1}

    def find_duplicate_tag_ids(self) -> Dict[str, List[Tuple[str, Dict]]]:
        mapping: Dict[str, List[Tuple[str, Dict]]] = {}
        for tbl in TABLES.keys():
            rows = self.load_table(tbl)
            for r in rows:
                t = normalize_tag_input(r.get("Tag ID") or "")
                if not t:
                    continue
                mapping.setdefault(t, []).append((tbl, r))
        return {k: v for k, v in mapping.items() if len(v) > 1}

    # ---------------- Global Search (including Discord ID) ----------------
    def show_search(self, event=None):
        win = ctk.CTkToplevel(self)
        win.title("Global Search")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color="#050505")

        header = ctk.CTkLabel(win, text="Global Search", text_color="#f1c40f",
                              font=ctk.CTkFont(size=14, weight="bold"))
        header.pack(pady=(8, 6))

        frame = ctk.CTkFrame(win, fg_color="transparent")
        frame.pack(fill="x", padx=8)

        ctk.CTkLabel(frame, text="Search by Tag ID, Name or Discord ID:", text_color="#e5e7eb").pack(anchor="w")
        qvar = tk.StringVar()
        qentry = ctk.CTkEntry(frame, textvariable=qvar, width=420)
        qentry.pack(fill="x", pady=(4,8))
        qentry.focus_set()

        tree = ttk.Treeview(win, columns=("Table","Tag ID","Name","Discord ID","Note"), show="headings", style="Custom.Treeview")
        tree.pack(fill="both", expand=True, padx=8, pady=8)
        for col in ("Table","Tag ID","Name","Discord ID","Note"):
            tree.heading(col, text=col)
            tree.column(col, width=140, anchor="w")

        def do_search():
            q = qvar.get().strip()
            if not q:
                messagebox.showinfo("Search", "Enter a search term.")
                return
            q_norm = q.lower()
            is_discord_like = ("#" in q) or any(ch.isdigit() for ch in q)
            results = []
            for tbl in TABLES.keys():
                rows = self.load_table(tbl)
                for r in rows:
                    tag = (r.get("Tag ID") or "")
                    name = (r.get("Name") or "")
                    discord = (r.get("Discord ID") or "")
                    if is_discord_like:
                        # normalize and compare
                        if q_norm in normalize_discord_input(discord).lower():
                            results.append((tbl, tag, name, discord, r.get("Note","")))
                    else:
                        if q_norm in tag.lower() or q_norm in name.lower() or q_norm in discord.lower():
                            results.append((tbl, tag, name, discord, r.get("Note","")))
            for it in tree.get_children():
                tree.delete(it)
            for r in results:
                tree.insert("", "end", values=r)
            self._set_tree_action_message(tree, f"Found {len(results)} result(s) for '{q}'", success=True)

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=8, pady=(0,8))
        ctk.CTkButton(btn_frame, text="Search", fg_color="#1e3a8a", command=do_search).pack(side="left", padx=(0,8))
        ctk.CTkButton(btn_frame, text="Close", fg_color="#334155", command=lambda: self._unregister_and_close(win)).pack(side="left")

        win.bind("<Return>", lambda e: do_search())
        self._autosize_and_center(win, padding=(20, 20), min_size=(640, 420), center_on="screen")

    # ---------------- Settings and Error Resolution (minimal UI additions) ----------------
    def show_settings(self):
        win = ctk.CTkToplevel(self)
        win.title("Settings")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color="#050505")

        header = ctk.CTkLabel(win, text="Settings & Error Resolution", text_color="#f1c40f",
                              font=ctk.CTkFont(size=14, weight="bold"))
        header.pack(pady=(8, 6))

        frame = ctk.CTkFrame(win, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=8, pady=8)

        ctk.CTkLabel(frame, text="Error Resolution Tools", text_color="#e5e7eb", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0,8))

        dup_discord = self.find_duplicate_discord_ids()
        dup_tag = self.find_duplicate_tag_ids()

        ctk.CTkButton(frame, text=f"Show Duplicate Discord IDs ({len(dup_discord)})", fg_color="#0f766e",
                      command=lambda: self._show_discord_duplicates(win)).pack(fill="x", pady=(4,4))
        ctk.CTkButton(frame, text=f"Show Duplicate Tag IDs ({len(dup_tag)})", fg_color="#b91c1c",
                      command=lambda: self._show_tag_duplicates(win)).pack(fill="x", pady=(4,4))
        ctk.CTkButton(frame, text="Rescan and Refresh", fg_color="#1e3a8a",
                      command=lambda: self._rescan_and_notify(win)).pack(fill="x", pady=(8,4))

        ctk.CTkLabel(frame, text="Use the duplicate viewers to inspect conflicting records. You can choose which record to keep or edit fields to resolve discrepancies.", text_color="#e5e7eb", wraplength=560, justify="left").pack(anchor="w", pady=(8,4))

        ctk.CTkButton(win, text="Close", fg_color="#334155", command=lambda: self._unregister_and_close(win)).pack(pady=(8,8))

        self._autosize_and_center(win, padding=(20, 20), min_size=(640, 420), center_on="screen")

    def _rescan_and_notify(self, parent_win):
        dup_discord = self.find_duplicate_discord_ids()
        dup_tag = self.find_duplicate_tag_ids()
        messagebox.showinfo("Rescan Complete", f"Found {len(dup_discord)} duplicate Discord ID groups and {len(dup_tag)} duplicate Tag ID groups.")
        self._set_tree_action_message(None, "Rescan complete", success=True)

    def _show_discord_duplicates(self, parent_win):
        dup = self.find_duplicate_discord_ids()
        if not dup:
            messagebox.showinfo("No Duplicates", "No duplicate Discord IDs found.")
            return
        win = ctk.CTkToplevel(parent_win)
        win.title("Duplicate Discord IDs")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color="#050505")

        header = ctk.CTkLabel(win, text="Duplicate Discord IDs — Resolve Conflicts", text_color="#f1c40f", font=ctk.CTkFont(size=12, weight="bold"))
        header.pack(pady=(8,6))

        listbox_frame = ctk.CTkFrame(win, fg_color="transparent")
        listbox_frame.pack(fill="x", padx=8, pady=(0,8))
        listbox = tk.Listbox(listbox_frame, width=80, height=8)
        listbox.pack(side="left", fill="x", expand=True)
        scrollbar = tk.Scrollbar(listbox_frame, orient="vertical", command=listbox.yview)
        scrollbar.pack(side="right", fill="y")
        listbox.config(yscrollcommand=scrollbar.set)

        keys = list(dup.keys())
        for k in keys:
            listbox.insert("end", f"{k} ({len(dup[k])} records)")

        detail_frame = ctk.CTkFrame(win, fg_color="transparent")
        detail_frame.pack(fill="both", expand=True, padx=8, pady=8)

        tree = ttk.Treeview(detail_frame, columns=("Table","Tag ID","Name","Discord ID","Note"), show="headings", style="Custom.Treeview")
        tree.pack(fill="both", expand=True)
        for col in ("Table","Tag ID","Name","Discord ID","Note"):
            tree.heading(col, text=col)
            tree.column(col, width=140, anchor="w")

        def on_select(evt=None):
            sel = listbox.curselection()
            if not sel:
                return
            idx = sel[0]
            key = keys[idx]
            rows = dup[key]
            for it in tree.get_children():
                tree.delete(it)
            for tbl, r in rows:
                tree.insert("", "end", values=(tbl, r.get("Tag ID",""), r.get("Name",""), r.get("Discord ID",""), r.get("Note","")))

        def resolve_keep_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Resolve", "Select the record you want to keep (others will be cleared of Discord ID).")
                return
            vals = tree.item(sel[0], "values")
            keep_table = vals[0]
            keep_tag = vals[1]
            keep_discord = vals[3]
            # For all other records with same discord, clear Discord ID
            normalized_keep = normalize_discord_input(keep_discord)
            for k, rows in dup.items():
                if normalize_discord_input(k) == normalized_keep:
                    for tbl, r in rows:
                        if tbl == keep_table and normalize_tag_input(r.get("Tag ID","")) == normalize_tag_input(keep_tag):
                            continue
                        all_rows = self.load_table(tbl)
                        changed = False
                        for rr in all_rows:
                            if normalize_tag_input(rr.get("Tag ID","")) == normalize_tag_input(r.get("Tag ID","")):
                                rr["Discord ID"] = ""
                                changed = True
                        if changed:
                            self.write_table(tbl, all_rows)
            messagebox.showinfo("Resolved", "Cleared Discord ID from other records. You may edit the kept record if needed.")
            win.destroy()
            self._set_tree_action_message(None, "Resolved duplicate Discord IDs", success=True)

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=8, pady=(8,8))
        ctk.CTkButton(btn_frame, text="Load Selected Group", fg_color="#1e3a8a", command=on_select).pack(side="left", padx=(0,8))
        ctk.CTkButton(btn_frame, text="Keep Selected (Clear others)", fg_color="#0f766e", command=resolve_keep_selected).pack(side="left", padx=(0,8))
        ctk.CTkButton(btn_frame, text="Close", fg_color="#334155", command=lambda: self._unregister_and_close(win)).pack(side="right")

        listbox.bind("<<ListboxSelect>>", lambda e: on_select())
        self._autosize_and_center(win, padding=(20, 20), min_size=(760, 520), center_on="screen")

    def _show_tag_duplicates(self, parent_win):
        dup = self.find_duplicate_tag_ids()
        if not dup:
            messagebox.showinfo("No Duplicates", "No duplicate Tag IDs found.")
            return
        win = ctk.CTkToplevel(parent_win)
        win.title("Duplicate Tag IDs")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color="#050505")

        header = ctk.CTkLabel(win, text="Duplicate Tag IDs — Resolve Conflicts", text_color="#f1c40f", font=ctk.CTkFont(size=12, weight="bold"))
        header.pack(pady=(8,6))

        listbox_frame = ctk.CTkFrame(win, fg_color="transparent")
        listbox_frame.pack(fill="x", padx=8, pady=(0,8))
        listbox = tk.Listbox(listbox_frame, width=80, height=8)
        listbox.pack(side="left", fill="x", expand=True)
        scrollbar = tk.Scrollbar(listbox_frame, orient="vertical", command=listbox.yview)
        scrollbar.pack(side="right", fill="y")
        listbox.config(yscrollcommand=scrollbar.set)

        keys = list(dup.keys())
        for k in keys:
            listbox.insert("end", f"{k} ({len(dup[k])} records)")

        detail_frame = ctk.CTkFrame(win, fg_color="transparent")
        detail_frame.pack(fill="both", expand=True, padx=8, pady=8)

        tree = ttk.Treeview(detail_frame, columns=("Table","Tag ID","Name","Discord ID","Note"), show="headings", style="Custom.Treeview")
        tree.pack(fill="both", expand=True)
        for col in ("Table","Tag ID","Name","Discord ID","Note"):
            tree.heading(col, text=col)
            tree.column(col, width=140, anchor="w")

        def on_select(evt=None):
            sel = listbox.curselection()
            if not sel:
                return
            idx = sel[0]
            key = keys[idx]
            rows = dup[key]
            for it in tree.get_children():
                tree.delete(it)
            for tbl, r in rows:
                tree.insert("", "end", values=(tbl, r.get("Tag ID",""), r.get("Name",""), r.get("Discord ID",""), r.get("Note","")))

        def resolve_keep_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Resolve", "Select the record you want to keep (others will be removed).")
                return
            vals = tree.item(sel[0], "values")
            keep_table = vals[0]
            keep_tag = vals[1]
            # Remove other records with same Tag ID
            for k, rows in dup.items():
                if normalize_tag_input(k) == normalize_tag_input(keep_tag):
                    for tbl, r in rows:
                        if tbl == keep_table and normalize_tag_input(r.get("Tag ID","")) == normalize_tag_input(keep_tag):
                            continue
                        all_rows = self.load_table(tbl)
                        new_rows = [rr for rr in all_rows if normalize_tag_input(rr.get("Tag ID","")) != normalize_tag_input(r.get("Tag ID",""))]
                        self.write_table(tbl, new_rows)
            messagebox.showinfo("Resolved", "Removed duplicate Tag ID records from other tables. Edit the kept record if needed.")
            win.destroy()
            self._set_tree_action_message(None, "Resolved duplicate Tag IDs", success=True)

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=8, pady=(8,8))
        ctk.CTkButton(btn_frame, text="Load Selected Group", fg_color="#1e3a8a", command=on_select).pack(side="left", padx=(0,8))
        ctk.CTkButton(btn_frame, text="Keep Selected (Remove others)", fg_color="#0f766e", command=resolve_keep_selected).pack(side="left", padx=(0,8))
        ctk.CTkButton(btn_frame, text="Close", fg_color="#334155", command=lambda: self._unregister_and_close(win)).pack(side="right")

        listbox.bind("<<ListboxSelect>>", lambda e: on_select())
        self._autosize_and_center(win, padding=(20, 20), min_size=(760, 520), center_on="screen")

    # ---------------- Monster Hunt placeholder ----------------
    def show_monster_hunt(self):
        messagebox.showinfo("Monster Hunt", "Monster Hunt UI not changed in this update.")

    # ---------------- Popup management ----------------
    def _register_popup(self, win):
        try:
            self._open_popups.add(win)
            win.protocol("WM_DELETE_WINDOW", lambda w=win: self._unregister_and_close(w))
        except Exception:
            pass

    def _unregister_and_close(self, win):
        try:
            if win in self._open_popups:
                self._open_popups.remove(win)
            win.destroy()
        except Exception:
            try:
                win.destroy()
            except Exception:
                pass

    # ---------------- Utility: autosize and center ----------------
    def _autosize_and_center(self, win, padding=(20,20), min_size=(400,300), center_on="screen"):
        try:
            win.update_idletasks()
            w = max(min_size[0], win.winfo_reqwidth() + padding[0])
            h = max(min_size[1], win.winfo_reqheight() + padding[1])
            if center_on == "screen":
                sw = win.winfo_screenwidth()
                sh = win.winfo_screenheight()
                x = (sw - w) // 2
                y = (sh - h) // 2
            else:
                x = 100
                y = 100
            win.geometry(f"{w}x{h}+{x}+{y}")
        except Exception:
            pass

    # ---------------- Close ----------------
    def on_close(self):
        if messagebox.askyesno("Exit", "Exit Desi Clan Manager?"):
            try:
                self.destroy()
            except Exception:
                os._exit(0)

# ---------------- Main ----------------
def main():
    app = DesiClanManager()
    app.mainloop()

if __name__ == "__main__":
    main()
