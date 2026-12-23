#!/usr/bin/env python3
import csv
import json
import os
import re
import sys
import math
import random
import calendar
import sqlite3
import datetime
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog, filedialog, colorchooser
from typing import Dict, List, Tuple, Optional, Set
import customtkinter as ctk

try:
    import pyperclip
except Exception:
    pyperclip = None

try:
    from PIL import Image, ImageTk
except Exception:
    Image = None
    ImageTk = None

# ---------------- Dark Medieval Theme ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

THEME = {
    "bg_dark": "#090807",
    "panel_bg": "#120f0d",
    "card_bg": "#1b1613",
    "gold_accent": "#c89d54",
    "gold_hover": "#fde68a",
    "torch_glow": "#f97316",
    "crimson_btn": "#7f1d1d",
    "crimson_hover": "#991b1b",
    "emerald_btn": "#14532d",
    "emerald_hover": "#166534",
    "purple_btn": "#4c1d95",
    "purple_hover": "#5b21b6",
    "slate_btn": "#26211d",
    "slate_hover": "#3a322c",
    "blue_btn": "#1e3a8a",
    "blue_hover": "#1d4ed8",
    "text_gold": "#f59e0b",
    "text_parchment": "#e7e5e4"
}


def get_data_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


DATA_DIR = get_data_dir()
DB_FILE = os.path.join(DATA_DIR, "clan_data.db")
LOG_DB_FILE = os.path.join(DATA_DIR, "clan_logs.db")
PAGE_SIZE = 30
MAX_SEARCH_DISPLAY = 150
TAG_ID_EXACT_LEN = 8
MAX_MEDALS_PER_MEMBER = 2

CLAN_TAGLINE = "Together, We All Rise and no one shall be left behind."
LATEST_FIRST_TABLES: Set[str] = {"Blacklisted", "Removed", "Left"}

CATEGORY_SPECS: List[Tuple[str, str, str]] = [
    ("Clan", "Clan", "#22c55e"),
    ("Other Clan", "Other Clan", "#3b82f6"),
    ("Removed", "Removed", "#ef4444"),
    ("Blacklisted", "Blacklisted", "#f3f4f6"),
    ("Left", "Left", "#a855f7"),
]

MEDAL_OPTIONS: List[Tuple[str, str]] = [
    ("🎓", "Know All Things"),
    ("🎖️", "Official Desi Member"),
    ("👁️‍🗨️", "Unofficial Member"),
    ("🌱", "Newbie"),
]
MEDAL_SYMBOLS: List[str] = [sym for sym, _ in MEDAL_OPTIONS]

UNDER_CHECK_REQUIRED_TAGS: List[str] = [
    "SharedRules",
    "KnowShareLocation",
    "KnowShareChampions",
    "KnowPvPConduct",
    "KnowAssist",
]

INDIAN_STATES = [
    "Unknown",
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
    "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
    "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"
]

MAPS = [f"Map {i}" for i in range(1, 14)]
SERVERS = ["ASIA", "EU", "TR", "USA", "SA"]

PREDEFINED_TAGS = [
    "SharedRules",
    "SharedDosAndDont",
    "KnowShareLocation",
    "KnowShareChampions",
    "KnowPvPConduct",
    "KnowAssist",
    "Communication",
    "SeenShareChampions",
    "SeenPvPConduct",
    "SeenClanSupport",
    "SeenShareLocation"
]

REASON_PRESETS = [
    "➕ Custom Karan (Reason)...",
    "Toxic Behavior",
    "Bad Language",
    "Bad Behavior",
    "Unwillingness to Follow SoB (Rules)",
    "Inactive",
    "Failed to Communicate",
    "Failed to Establish Communication Channel",
    "Failed at Screening"
]

UI_TO_DB_COL = {
    "Tag ID": "tag_id",
    "Name": "name",
    "State": "state",
    "Map": "map",
    "Role": "role",
    "Status": "status",
    "Discord ID": "discord_id",
    "Note": "note",
    "Tags": "tags",
    "Medals": "medals",
    "Date": "date",
    "Reason": "reason",
    "Proof": "proof",
    "Clan": "clan",
    "Joined Level": "joined_level",
    "Current Level": "current_level",
    "Joined Date": "clan_joined_date",
    "Frozen Days": "clan_frozen_days",
}
DB_TO_UI_COL = {v: k for k, v in UI_TO_DB_COL.items()}

MASTER_COLS = [
    "tag_id", "name", "state", "map", "role", "status",
    "discord_id", "clan", "reason", "note", "tags", "medals", "proof", "date",
    "joined_level", "current_level", "clan_joined_date", "clan_frozen_days"
]

TABLES = {
    "Clan": {
        "sql_table": "clan_table",
        "headers": ["Medals", "Tag ID", "Name", "State", "Map", "Role", "Status", "Discord ID", "Note", "Tags", "Date"],
        "db_cols": ["medals", "tag_id", "name", "state", "map", "role", "status", "discord_id", "note", "tags", "date"],
    },
    "Blacklisted": {
        "sql_table": "blacklisted_table",
        "headers": ["Tag ID", "Name", "Reason", "Note", "Tags", "Proof", "Date"],
        "db_cols": ["tag_id", "name", "reason", "note", "tags", "proof", "date"],
    },
    "Removed": {
        "sql_table": "removed_table",
        "headers": ["Tag ID", "Name", "Reason", "Note", "Tags", "Proof", "Date"],
        "db_cols": ["tag_id", "name", "reason", "note", "tags", "proof", "date"],
    },
    "Left": {
        "sql_table": "left_table",
        "headers": ["Tag ID", "Name", "Reason", "Note", "Tags", "Proof", "Date"],
        "db_cols": ["tag_id", "name", "reason", "note", "tags", "proof", "date"],
    },
    "Other Clan": {
        "sql_table": "other_clan_table",
        "headers": ["Tag ID", "Name", "Role", "Note", "Tags", "Clan", "Date"],
        "db_cols": ["tag_id", "name", "role", "note", "tags", "clan", "date"],
    },
}


def get_current_date_str() -> str:
    return datetime.date.today().strftime("%d-%m-%Y")


def parse_date_ddmmyyyy(date_str: Optional[str]) -> Optional[datetime.date]:
    if not date_str:
        return None
    s = date_str.strip()
    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def week_ending_sunday(d: datetime.date) -> datetime.date:
    days_until_sunday = (6 - d.weekday()) % 7
    return d + datetime.timedelta(days=days_until_sunday)


def compute_days_elapsed(start_date_str: Optional[str], end_date: Optional[datetime.date] = None) -> Optional[int]:
    d0 = parse_date_ddmmyyyy(start_date_str)
    if not d0:
        return None
    d1 = end_date or datetime.date.today()
    return max(0, (d1 - d0).days)


def format_level_growth(joined_lvl: Optional[str], current_lvl: Optional[str]) -> str:
    j_str = (joined_lvl or "").strip()
    c_str = (current_lvl or "").strip()
    if not j_str and not c_str:
        return "—"
    if j_str and not c_str:
        return f"Joined Lv. {j_str} (Current not set)"
    if c_str and not j_str:
        return f"Current Lv. {c_str} (Joined not recorded)"

    j_num_m = re.search(r"-?\d+(?:\.\d+)?", j_str)
    c_num_m = re.search(r"-?\d+(?:\.\d+)?", c_str)
    if j_num_m and c_num_m:
        j_val = float(j_num_m.group(0))
        c_val = float(c_num_m.group(0))
        diff = c_val - j_val
        diff_disp = str(int(diff)) if diff.is_integer() else f"{diff:+.1f}"
        sign_disp = f"+{diff_disp}" if diff > 0 else diff_disp
        return f"Lv. {j_str} → Lv. {c_str} ({sign_disp})"
    return f"Lv. {j_str} → Lv. {c_str}"


def normalize_tag_input(s: Optional[str]) -> str:
    if not s:
        return ""
    return re.sub(r"[^A-Za-z0-9]", "", s).upper()


def is_valid_8char_tag(tag: str) -> bool:
    return len(tag) == TAG_ID_EXACT_LEN and tag.isalnum()


def normalize_discord_input(s: Optional[str]) -> str:
    if not s:
        return ""
    return re.sub(r"[^A-Za-z0-9#\-_]", "", s.strip())


def has_all_predefined_tags(tags_csv: Optional[str]) -> bool:
    present = {t.strip().lower() for t in (tags_csv or "").split(",") if t.strip()}
    return all(req.lower() in present for req in PREDEFINED_TAGS)


def parse_medals_csv(raw_medals: Optional[str]) -> List[str]:
    if not raw_medals:
        return []
    parts = [p.strip() for p in re.split(r"[,\s]+", raw_medals) if p.strip()]
    cleaned: List[str] = []
    for p in parts:
        if p not in cleaned:
            cleaned.append(p)
        if len(cleaned) >= MAX_MEDALS_PER_MEMBER:
            break
    return cleaned


def format_medals_csv(medals_list: List[str]) -> str:
    deduped: List[str] = []
    for m in medals_list:
        ms = (m or "").strip()
        if ms and ms not in deduped:
            deduped.append(ms)
        if len(deduped) >= MAX_MEDALS_PER_MEMBER:
            break
    return "   ".join(deduped)


def _hex_to_rgba_tuple(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    hc = (hex_color or "#1b1613").lstrip("#")
    if len(hc) != 6:
        return (27, 22, 19, alpha)
    return (int(hc[0:2], 16), int(hc[2:4], 16), int(hc[4:6], 16), alpha)


def _default_order_sql(ui_table: str) -> str:
    return "rowid DESC" if ui_table in LATEST_FIRST_TABLES else "rowid ASC"


def apply_treeview_style():
    style = ttk.Style()
    try:
        style.theme_use("default")
    except Exception:
        pass
    style.configure(
        "Custom.Treeview",
        background="#0e0b09",
        fieldbackground="#0e0b09",
        foreground=THEME["text_parchment"],
        rowheight=34,
        font=("Segoe UI Emoji", 11),
        bordercolor="#382b1d",
        borderwidth=1,
        relief="flat"
    )
    style.configure(
        "Custom.Treeview.Heading",
        background="#1d1611",
        foreground=THEME["gold_accent"],
        font=("Georgia", 10, "bold"),
        relief="raised"
    )
    style.map(
        "Custom.Treeview",
        background=[("selected", "#4a1c18")],
        foreground=[("selected", "#fde68a")]
    )


# ---------------- Pop-Up Calendar Selector ----------------
class CalendarPopup(ctk.CTkToplevel):
    """Modal calendar picker returning a datetime.date."""

    def __init__(self, parent, initial_date: datetime.date):
        super().__init__(parent)
        self.title("Select Date")
        self.configure(fg_color=THEME["bg_dark"])
        self.resizable(False, False)
        self.grab_set()

        self.selected_date: Optional[datetime.date] = None
        self.view_year = initial_date.year
        self.view_month = initial_date.month
        self.active_date = initial_date

        hdr = ctk.CTkFrame(self, fg_color=THEME["panel_bg"], corner_radius=6)
        hdr.pack(fill="x", padx=10, pady=(10, 6))

        ctk.CTkButton(hdr, text="◀", width=36, height=28, fg_color=THEME["slate_btn"], command=self._prev_month).pack(side="left", padx=4, pady=4)
        self.month_lbl = ctk.CTkLabel(hdr, text="", text_color=THEME["gold_accent"], font=ctk.CTkFont(family="Georgia", size=13, weight="bold"))
        self.month_lbl.pack(side="left", expand=True)
        ctk.CTkButton(hdr, text="▶", width=36, height=28, fg_color=THEME["slate_btn"], command=self._next_month).pack(side="right", padx=4, pady=4)

        self.grid_frame = tk.Frame(self, bg=THEME["bg_dark"])
        self.grid_frame.pack(padx=10, pady=4)

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=10, pady=(4, 10))
        ctk.CTkButton(footer, text="Today", width=75, height=28, fg_color=THEME["blue_btn"], command=self._pick_today).pack(side="left")
        ctk.CTkButton(footer, text="Cancel", width=75, height=28, fg_color=THEME["slate_btn"], command=self.destroy).pack(side="right")

        self._render()
        self.update_idletasks()
        w, h = self.winfo_reqwidth() + 16, self.winfo_reqheight() + 12
        x = parent.winfo_rootx() + max(0, (parent.winfo_width() - w) // 2)
        y = parent.winfo_rooty() + max(0, (parent.winfo_height() - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _prev_month(self):
        if self.view_month == 1:
            self.view_month = 12
            self.view_year -= 1
        else:
            self.view_month -= 1
        self._render()

    def _next_month(self):
        if self.view_month == 12:
            self.view_month = 1
            self.view_year += 1
        else:
            self.view_month += 1
        self._render()

    def _pick_today(self):
        self.selected_date = datetime.date.today()
        self.destroy()

    def _choose(self, d: datetime.date):
        self.selected_date = d
        self.destroy()

    def _render(self):
        for w in list(self.grid_frame.winfo_children()):
            w.destroy()
        self.month_lbl.configure(text=f"{calendar.month_name[self.view_month]} {self.view_year}")

        days_hdr = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
        for c, dh in enumerate(days_hdr):
            fg = "#38bdf8" if c == 6 else "#c89d54"
            tk.Label(self.grid_frame, text=dh, fg=fg, bg=THEME["bg_dark"], font=("Segoe UI", 9, "bold"), width=4).grid(row=0, column=c, pady=2)

        for r, week in enumerate(calendar.monthcalendar(self.view_year, self.view_month), start=1):
            for c, day_num in enumerate(week):
                if day_num == 0:
                    tk.Label(self.grid_frame, text="", bg=THEME["bg_dark"], width=4).grid(row=r, column=c, padx=2, pady=2)
                    continue
                d_obj = datetime.date(self.view_year, self.view_month, day_num)
                is_sun = (c == 6)
                is_active = (d_obj == self.active_date)
                bg = "#1d4ed8" if is_active else ("#16263a" if is_sun else "#1b1613")
                fg = "#ffffff" if is_active else ("#93c5fd" if is_sun else "#e7e5e4")
                btn = tk.Button(
                    self.grid_frame, text=str(day_num), bg=bg, fg=fg,
                    activebackground="#38bdf8", activeforeground="#090807",
                    relief="ridge", bd=1, width=4, font=("Segoe UI", 9, "bold"),
                    command=lambda dd=d_obj: self._choose(dd)
                )
                btn.grid(row=r, column=c, padx=2, pady=2)


# ---------------- Weekly Bounty Points Blue Line Graph Section ----------------
class WeeklyBountyPointsSection(tk.Frame):
    """
    Shows member's Weekly Bounty Points as a blue line graph:
      - Y-axis: Points Earned
      - X-axis: Week (Sunday date)
      - Entry on any day with pop-up calendar + non-Sunday confirmation
      - Starts from first recorded week; 4-week / month-aligned viewport
      - Scroll left for previous months, scroll right for current data
    """

    def __init__(self, parent, manager, tag_id: str):
        super().__init__(parent, bg="#11151d", highlightbackground="#2563eb", highlightthickness=1)
        self.manager = manager
        self.tag_id = normalize_tag_input(tag_id)
        self.entries: List[Dict[str, object]] = []
        self.window_start_idx: int = 0
        self.window_size: int = 4
        self.view_mode: str = "4W"  # "4W" or "MONTH"
        self.active_month_key: Optional[str] = None
        self._hit_points: List[Tuple[float, float, str]] = []

        self._build_ui()
        self.reload_entries(reset_to_latest=True)

    def _build_ui(self):
        hdr = tk.Frame(self, bg="#11151d")
        hdr.pack(fill="x", padx=10, pady=(8, 4))

        tk.Label(
            hdr, text="📈 Weekly Bounty Points",
            bg="#11151d", fg="#60a5fa", font=("Georgia", 12, "bold")
        ).pack(side="left")

        self.summary_lbl = tk.Label(
            hdr, text="Weeks: 0 • Total: 0",
            bg="#11151d", fg="#cbd5e1", font=("Segoe UI", 9, "bold")
        )
        self.summary_lbl.pack(side="right")

        entry_row = tk.Frame(self, bg="#161c28", padx=8, pady=6)
        entry_row.pack(fill="x", padx=10, pady=(0, 6))

        tk.Label(entry_row, text="Points:", bg="#161c28", fg="#93c5fd", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.points_var = tk.StringVar(value="")
        self.points_entry = ctk.CTkEntry(entry_row, textvariable=self.points_var, width=90, height=28, placeholder_text="e.g. 1250")
        self.points_entry.pack(side="left", padx=(4, 10))

        tk.Label(entry_row, text="Date:", bg="#161c28", fg="#93c5fd", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.date_var = tk.StringVar(value=get_current_date_str())
        self.date_entry = ctk.CTkEntry(entry_row, textvariable=self.date_var, width=105, height=28)
        self.date_entry.pack(side="left", padx=(4, 4))

        ctk.CTkButton(
            entry_row, text="📅 Calendar", width=92, height=28,
            fg_color="#1e3a8a", hover_color="#1d4ed8",
            command=self._open_calendar
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            entry_row, text="+ Add Bounty", width=108, height=28,
            fg_color="#2563eb", hover_color="#3b82f6",
            command=self._submit_bounty
        ).pack(side="left")

        nav_row = tk.Frame(self, bg="#11151d")
        nav_row.pack(fill="x", padx=10, pady=(0, 4))

        ctk.CTkButton(
            nav_row, text="◀ Older (Scroll Left)", width=135, height=24,
            fg_color="#1e293b", hover_color="#334155",
            command=self.scroll_left
        ).pack(side="left", padx=(0, 4))

        ctk.CTkButton(
            nav_row, text="Newer (Scroll Right) ▶", width=145, height=24,
            fg_color="#1e293b", hover_color="#334155",
            command=self.scroll_right
        ).pack(side="left", padx=(0, 8))

        self.mode_btn = ctk.CTkButton(
            nav_row, text="Mode: 4-Week", width=110, height=24,
            fg_color="#172554", hover_color="#1e3a8a",
            command=self._toggle_mode
        )
        self.mode_btn.pack(side="left", padx=(0, 8))

        self.range_lbl = tk.Label(
            nav_row, text="", bg="#11151d", fg="#93c5fd",
            font=("Segoe UI", 9, "bold")
        )
        self.range_lbl.pack(side="right")

        self.canvas = tk.Canvas(
            self, bg="#0b0f17", height=210,
            highlightthickness=1, highlightbackground="#1d4ed8"
        )
        self.canvas.pack(fill="x", padx=10, pady=(0, 6))
        self.canvas.bind("<Configure>", lambda _e: self._redraw_graph())
        self.canvas.bind("<Motion>", self._on_hover)
        self.canvas.bind("<Leave>", lambda _e: self.canvas.delete("tip"))
        self.canvas.bind("<Shift-MouseWheel>", self._on_wheel)
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.canvas.bind("<Button-4>", lambda e: self.scroll_left() if (e.state & 0x1) else None)
        self.canvas.bind("<Button-5>", lambda e: self.scroll_right() if (e.state & 0x1) else None)

        self.list_frame = tk.Frame(self, bg="#11151d")
        self.list_frame.pack(fill="x", padx=10, pady=(0, 8))

    def _open_calendar(self):
        cur = parse_date_ddmmyyyy(self.date_var.get()) or datetime.date.today()
        dlg = CalendarPopup(self.winfo_toplevel(), cur)
        self.winfo_toplevel().wait_window(dlg)
        if dlg.selected_date:
            self.date_var.set(dlg.selected_date.strftime("%d-%m-%Y"))

    def _submit_bounty(self):
        raw_pts = (self.points_var.get() or "").strip()
        try:
            pts_val = int(float(raw_pts))
            if pts_val < 0:
                raise ValueError()
        except ValueError:
            messagebox.showwarning("Invalid Points", "Enter a non-negative bounty score.", parent=self.winfo_toplevel())
            return

        picked_date = parse_date_ddmmyyyy(self.date_var.get())
        if not picked_date:
            messagebox.showwarning("Invalid Date", "Select or enter a valid date (DD-MM-YYYY).", parent=self.winfo_toplevel())
            return

        sunday_date = week_ending_sunday(picked_date)
        if picked_date.weekday() != 6:
            ok = messagebox.askyesno(
                "Confirm Week-Ending Sunday",
                f"Selected date: {picked_date.strftime('%d-%m-%Y')} ({picked_date.strftime('%A')}).\n"
                f"Clan weeks end on Sunday.\n\n"
                f"Confirm publishing {pts_val:,} points under week ending Sunday {sunday_date.strftime('%d-%m-%Y')}?",
                parent=self.winfo_toplevel()
            )
            if not ok:
                return

        self.manager.upsert_weekly_bounty_points(
            tag_id=self.tag_id,
            week_sunday=sunday_date,
            entry_date=picked_date,
            points=pts_val
        )
        self.points_var.set("")
        self.reload_entries(reset_to_latest=True)

    def reload_entries(self, reset_to_latest: bool = False):
        self.entries = self.manager.load_weekly_bounty_points(self.tag_id)
        total_pts = sum(int(e["points"]) for e in self.entries)
        self.summary_lbl.configure(text=f"Weeks: {len(self.entries)} • Total: {total_pts:,}")

        if reset_to_latest:
            if self.view_mode == "4W":
                self.window_start_idx = max(0, len(self.entries) - self.window_size)
            elif self.entries:
                last_sun = parse_date_ddmmyyyy(str(self.entries[-1]["week_sunday"])) or datetime.date.today()
                self.active_month_key = f"{last_sun.year:04d}-{last_sun.month:02d}"

        self._render_list()
        self._redraw_graph()

    def _toggle_mode(self):
        if self.view_mode == "4W":
            self.view_mode = "MONTH"
            self.mode_btn.configure(text="Mode: Month")
            if self.entries:
                last_sun = parse_date_ddmmyyyy(str(self.entries[-1]["week_sunday"])) or datetime.date.today()
                self.active_month_key = f"{last_sun.year:04d}-{last_sun.month:02d}"
        else:
            self.view_mode = "4W"
            self.mode_btn.configure(text="Mode: 4-Week")
            self.window_start_idx = max(0, len(self.entries) - self.window_size)
        self._redraw_graph()

    def _months_present(self) -> List[str]:
        months: List[str] = []
        for e in self.entries:
            d = parse_date_ddmmyyyy(str(e["week_sunday"]))
            if d:
                mk = f"{d.year:04d}-{d.month:02d}"
                if mk not in months:
                    months.append(mk)
        return months

    def scroll_left(self):
        if not self.entries:
            return
        if self.view_mode == "MONTH":
            months = self._months_present()
            if self.active_month_key in months:
                idx = months.index(self.active_month_key)
                if idx > 0:
                    self.active_month_key = months[idx - 1]
        else:
            self.window_start_idx = max(0, self.window_start_idx - 1)
        self._redraw_graph()

    def scroll_right(self):
        if not self.entries:
            return
        if self.view_mode == "MONTH":
            months = self._months_present()
            if self.active_month_key in months:
                idx = months.index(self.active_month_key)
                if idx < len(months) - 1:
                    self.active_month_key = months[idx + 1]
        else:
            max_start = max(0, len(self.entries) - self.window_size)
            self.window_start_idx = min(max_start, self.window_start_idx + 1)
        self._redraw_graph()

    def _on_wheel(self, event):
        if getattr(event, "delta", 0) > 0:
            self.scroll_left()
            return "break"
        if getattr(event, "delta", 0) < 0:
            self.scroll_right()
            return "break"

    def _visible_entries(self) -> List[Dict[str, object]]:
        if not self.entries:
            return []
        if self.view_mode == "MONTH" and self.active_month_key:
            filtered = [
                e for e in self.entries
                if (parse_date_ddmmyyyy(str(e["week_sunday"])) or datetime.date.today()).strftime("%Y-%m") == self.active_month_key
            ]
            return filtered if filtered else self.entries[-self.window_size:]
        start = max(0, min(self.window_start_idx, max(0, len(self.entries) - self.window_size)))
        return self.entries[start:start + self.window_size]

    def _redraw_graph(self):
        if not self.canvas.winfo_exists():
            return
        self.canvas.delete("all")
        self._hit_points.clear()

        w = max(self.canvas.winfo_width(), 420)
        h = max(self.canvas.winfo_height(), 190)
        pad_l, pad_r, pad_t, pad_b = 58, 22, 22, 40
        plot_w = max(80, w - pad_l - pad_r)
        plot_h = max(60, h - pad_t - pad_b)

        vis = self._visible_entries()
        if not vis:
            self.range_lbl.configure(text="No bounty records yet")
            self.canvas.create_text(
                w / 2, h / 2,
                text="Enter points above to start the blue progress line (starts from first entry).",
                fill="#64748b", font=("Segoe UI", 10, "italic")
            )
            return

        first_sun = str(self.entries[0]["week_sunday"])
        vis_first = str(vis[0]["week_sunday"])
        vis_last = str(vis[-1]["week_sunday"])
        mode_tag = self.active_month_key if self.view_mode == "MONTH" else "4-Week Window"
        self.range_lbl.configure(text=f"{mode_tag}: {vis_first} → {vis_last}  (Since {first_sun})")

        max_pts = max(100, max(int(e["points"]) for e in vis))
        for step in range(5):
            frac = step / 4
            y = pad_t + plot_h - frac * plot_h
            self.canvas.create_line(pad_l, y, w - pad_r, y, fill="#1e293b", dash=(3, 3))
            self.canvas.create_text(
                pad_l - 8, y, anchor="e", fill="#94a3b8",
                text=f"{int(round(max_pts * frac)):,}", font=("Segoe UI", 8)
            )

        self.canvas.create_line(pad_l, pad_t, pad_l, pad_t + plot_h, fill="#334155", width=1.5)
        self.canvas.create_line(pad_l, pad_t + plot_h, w - pad_r, pad_t + plot_h, fill="#334155", width=1.5)

        n = len(vis)
        coords: List[Tuple[float, float, Dict[str, object]]] = []
        for idx, item in enumerate(vis):
            x = pad_l + (plot_w / 2 if n == 1 else (idx / (n - 1)) * plot_w)
            pts = int(item["points"])
            y = pad_t + plot_h - (pts / max_pts) * plot_h
            coords.append((x, y, item))
            sun_lbl = str(item["week_sunday"])
            self.canvas.create_text(x, pad_t + plot_h + 15, text=sun_lbl, fill="#93c5fd", font=("Segoe UI", 8, "bold"))
            self.canvas.create_text(x, y - 12, text=f"{pts:,}", fill="#dbeafe", font=("Segoe UI", 8, "bold"))

        if len(coords) >= 2:
            poly = [pad_l, pad_t + plot_h]
            for x, y, _ in coords:
                poly.extend([x, y])
            poly.extend([coords[-1][0], pad_t + plot_h])
            self.canvas.create_polygon(poly, fill="#172554", outline="")

            line_pts = []
            for x, y, _ in coords:
                line_pts.extend([x, y])
            self.canvas.create_line(line_pts, fill="#38bdf8", width=3, smooth=False)

        for x, y, item in coords:
            self.canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#2563eb", outline="#bfdbfe", width=2)
            tip = (
                f"Week Ending: {item['week_sunday']}\n"
                f"Entered On: {item['entry_date']}\n"
                f"Bounty Points: {int(item['points']):,}"
            )
            self._hit_points.append((x, y, tip))

    def _on_hover(self, event):
        self.canvas.delete("tip")
        for x, y, tip in self._hit_points:
            if math.hypot(event.x - x, event.y - y) <= 12:
                tx = min(max(event.x + 12, 8), max(8, self.canvas.winfo_width() - 190))
                ty = min(max(event.y - 45, 8), max(8, self.canvas.winfo_height() - 65))
                self.canvas.create_rectangle(tx, ty, tx + 182, ty + 54, fill="#0f172a", outline="#38bdf8", width=1, tags="tip")
                self.canvas.create_text(tx + 8, ty + 6, anchor="nw", fill="#e0f2fe", font=("Consolas", 8), text=tip, tags="tip")
                return

    def _render_list(self):
        for w in list(self.list_frame.winfo_children()):
            w.destroy()
        recent = list(reversed(self.entries[-6:]))
        if not recent:
            return
        for row in recent:
            chip = tk.Frame(self.list_frame, bg="#172033", padx=6, pady=2)
            chip.pack(side="left", padx=(0, 6), pady=2)
            lbl = f"Sun {row['week_sunday']}: {int(row['points']):,}"
            tk.Label(chip, text=lbl, bg="#172033", fg="#bfdbfe", font=("Segoe UI", 8, "bold")).pack(side="left")
            tk.Button(
                chip, text="✕", bg="#172033", fg="#f87171", bd=0, padx=4,
                font=("Arial", 8, "bold"),
                command=lambda wid=int(row["id"]): self._delete_entry(wid)
            ).pack(side="left")

    def _delete_entry(self, entry_id: int):
        self.manager.delete_weekly_bounty_entry(self.tag_id, entry_id)
        self.reload_entries(reset_to_latest=False)


# ---------------- Last 10 Days Per-Table Entries Graph ----------------
class Last10DaysTableEntriesGraph(tk.Frame):
    """Single graph showing number of entries in each table per day over the last 10 days."""

    def __init__(self, parent, daily_series: List[Dict[str, object]], height: int = 240):
        super().__init__(parent, bg="#14110e", highlightbackground="#5c471e", highlightthickness=1)
        self.daily_series = daily_series or []
        self.active_series = {k: True for k, _, _ in CATEGORY_SPECS}
        self._hit_boxes: List[Tuple[float, float, float, float, str]] = []

        self._build_legend()

        self.canvas = tk.Canvas(
            self,
            bg="#120f0c",
            height=height,
            highlightthickness=1,
            highlightbackground="#2c2418",
        )
        self.canvas.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        self.canvas.bind("<Configure>", lambda _e: self.redraw())
        self.canvas.bind("<Motion>", self._on_hover)
        self.canvas.bind("<Leave>", lambda _e: self._clear_tooltip())
        self.redraw()

    def _build_legend(self):
        self.legend_frame = tk.Frame(self, bg="#14110e")
        self.legend_frame.pack(fill="x", padx=10, pady=(8, 2))
        self.legend_btns: Dict[str, tk.Label] = {}

        tk.Label(
            self.legend_frame,
            text="Last 10 Days (Entries per Table / Day):",
            fg="#f5d77f",
            bg="#14110e",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 8))

        for key, label, color in CATEGORY_SPECS:
            lbl = tk.Label(
                self.legend_frame,
                text=f"● {label}",
                fg=color,
                bg="#14110e",
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
                padx=6,
            )
            lbl.pack(side="left")
            lbl.bind("<Button-1>", lambda _e, k=key: self._toggle_series(k))
            self.legend_btns[key] = lbl

    def _toggle_series(self, key: str):
        if self.active_series[key] and sum(self.active_series.values()) == 1:
            return
        self.active_series[key] = not self.active_series[key]
        color = dict((k, c) for k, _, c in CATEGORY_SPECS)[key]
        self.legend_btns[key].config(fg=color if self.active_series[key] else "#5a5246")
        self.redraw()

    def _clear_tooltip(self):
        self.canvas.delete("tooltip")

    def _on_hover(self, event):
        self._clear_tooltip()
        for x1, y1, x2, y2, text in self._hit_boxes:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self._draw_tooltip(event.x, event.y, text)
                return

    def _draw_tooltip(self, x: int, y: int, text: str):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        box_w, box_h = 225, 20 * (text.count("\n") + 1) + 12
        tx = min(max(x + 12, 8), max(8, w - box_w - 8))
        ty = min(max(y + 12, 8), max(8, h - box_h - 8))

        self.canvas.create_rectangle(
            tx, ty, tx + box_w, ty + box_h,
            fill="#1f1912", outline="#d4a64a", width=1, tags="tooltip"
        )
        self.canvas.create_text(
            tx + 8, ty + 6,
            anchor="nw", fill="#f3e5c2", font=("Consolas", 8),
            text=text, tags="tooltip"
        )

    def redraw(self):
        if not self.canvas.winfo_exists():
            return
        self.canvas.delete("all")
        self._hit_boxes.clear()
        w = max(self.canvas.winfo_width(), 440)
        h = max(self.canvas.winfo_height(), 190)

        series_list = [
            (k, lbl, col)
            for k, lbl, col in CATEGORY_SPECS
            if self.active_series[k]
        ]
        days_data = self.daily_series[-10:]
        if not series_list or not days_data:
            return

        pad_l, pad_r, pad_t, pad_b = 46, 20, 22, 34
        plot_w = max(w - pad_l - pad_r, 80)
        plot_h = max(h - pad_t - pad_b, 60)

        max_val = 1
        for day_row in days_data:
            for k, _, _ in series_list:
                max_val = max(max_val, int(day_row.get(k, 0) or 0))

        for step in range(5):
            frac = step / 4
            gy = pad_t + plot_h - frac * plot_h
            self.canvas.create_line(pad_l, gy, w - pad_r, gy, fill="#2b2319", dash=(3, 3))
            self.canvas.create_text(
                pad_l - 8, gy, anchor="e", fill="#9c8d6e",
                text=str(int(round(max_val * frac))), font=("Segoe UI", 8)
            )

        n = len(days_data)
        slot_w = plot_w / max(n, 1)
        group_w = min(slot_w * 0.78, 72)
        bar_w = max(4.0, group_w / max(len(series_list), 1))

        for idx, day_row in enumerate(days_data):
            day_lbl = str(day_row.get("day_label") or day_row.get("date") or f"Day {idx + 1}")
            group_cx = pad_l + (idx + 0.5) * slot_w
            self.canvas.create_text(
                group_cx, pad_t + plot_h + 14, text=day_lbl, fill="#cbb88c", font=("Segoe UI", 8)
            )

            tip_lines = [f"Date: {day_row.get('date', day_lbl)}"]
            start_x = group_cx - (bar_w * len(series_list)) / 2.0

            for s_idx, (k, lbl, col) in enumerate(series_list):
                val = int(day_row.get(k, 0) or 0)
                bh = (val / max_val) * plot_h
                x1 = start_x + s_idx * bar_w
                x2 = x1 + bar_w - 1
                y2 = pad_t + plot_h
                y1 = y2 - bh

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=col, outline="#120f0c")
                if val > 0 and bar_w >= 10:
                    self.canvas.create_text(
                        (x1 + x2) / 2, y1 - 7, text=str(val), fill="#f3e5c2", font=("Segoe UI", 7, "bold")
                    )
                tip_lines.append(f"{lbl}: {val}")

            hit_x1 = group_cx - group_w / 2.0
            hit_x2 = group_cx + group_w / 2.0
            self._hit_boxes.append((hit_x1, pad_t, hit_x2, pad_t + plot_h, "\n".join(tip_lines)))


# ---------------- Rune / Tag Editor ----------------
class TagEditor:
    def __init__(self, parent, initial: Optional[str] = "", on_change=None):
        self.frame = tk.Frame(parent, bg=THEME["panel_bg"], highlightbackground="#382b1d", highlightthickness=1)
        self._tags: List[str] = []
        self._on_change = on_change

        tk.Label(
            self.frame, text="✦ Kavach Runes (Tags):", bg=THEME["panel_bg"],
            fg=THEME["gold_accent"], font=("Georgia", 8, "bold")
        ).pack(anchor="w", padx=6, pady=(4, 2))

        pre_container = tk.Frame(self.frame, bg=THEME["panel_bg"])
        pre_container.pack(fill="x", padx=4, pady=(0, 4))

        col, row = 0, 0
        for pt in PREDEFINED_TAGS:
            btn = tk.Button(
                pre_container, text=pt, bg="#1d1611", fg="#fde68a", bd=1, relief="ridge",
                padx=5, pady=1, font=("Arial", 8, "bold"),
                activebackground="#4a1c18", activeforeground="#ffffff",
                command=lambda t=pt: self.add_tag(t)
            )
            btn.grid(row=row, column=col, padx=2, pady=2, sticky="w")
            col += 1
            if col > 3:
                col = 0
                row += 1

        self.box_frame = tk.Frame(self.frame, bg=THEME["bg_dark"], highlightbackground="#2c2219", highlightthickness=1)
        self.box_frame.pack(fill="x", expand=True, padx=6, pady=(0, 6))

        self._chips_frame = tk.Frame(self.box_frame, bg=THEME["bg_dark"])
        self._chips_frame.pack(fill="x", expand=True, padx=4, pady=4)

        if initial:
            for p in initial.split(","):
                if p.strip():
                    self.add_tag(p.strip(), notify=False)
        self._render_chips()

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def _notify_change(self):
        if callable(self._on_change):
            try:
                self._on_change(",".join(self._tags))
            except Exception:
                pass

    def _render_chips(self):
        for w in list(self._chips_frame.winfo_children()):
            w.destroy()

        col, row = 0, 0
        for t in self._tags:
            chip = tk.Frame(self._chips_frame, bg="#261c14", bd=1, relief="solid")
            chip.grid(row=row, column=col, padx=3, pady=2, sticky="w")

            tk.Label(chip, text=t, bg="#261c14", fg=THEME["text_parchment"], font=("Arial", 8, "bold"), padx=4).pack(side="left")
            tk.Button(
                chip, text="✕", bg="#261c14", fg="#ef4444", bd=0, padx=3,
                font=("Arial", 7, "bold"), command=lambda tt=t: self.remove_tag(tt)
            ).pack(side="left")

            col += 1
            if col >= 4:
                col = 0
                row += 1

        tk.Button(
            self._chips_frame, text="+ Rune", bg=THEME["emerald_btn"], fg="#ffffff",
            bd=0, padx=5, pady=1, font=("Arial", 8, "bold"), command=self._show_add_entry_dialog
        ).grid(row=row, column=col, padx=3, pady=2, sticky="w")

    def _show_add_entry_dialog(self):
        win = ctk.CTkToplevel(self.frame)
        win.title("Inscribe New Rune")
        win.geometry("260x115")
        win.grab_set()

        ctk.CTkLabel(
            win, text="Rune / Tag Name:", font=ctk.CTkFont(size=11, weight="bold"),
            text_color=THEME["gold_accent"]
        ).pack(pady=(10, 2))
        entry = ctk.CTkEntry(win, width=200)
        entry.pack(pady=2)
        entry.focus_set()

        def submit():
            val = entry.get().strip()
            if val:
                for p in val.split(","):
                    self.add_tag(p.strip(), notify=False)
                self._notify_change()
            win.destroy()

        entry.bind("<Return>", lambda e: submit())
        ctk.CTkButton(win, text="Inscribe", width=80, command=submit, fg_color=THEME["emerald_btn"]).pack(pady=6)

    def add_tag(self, tag: str, notify: bool = True):
        tag = tag.strip()
        if not tag or any(tag.lower() == t.lower() for t in self._tags):
            return
        self._tags.append(tag)
        self._render_chips()
        if notify:
            self._notify_change()

    def remove_tag(self, tag: str):
        self._tags = [t for t in self._tags if t.lower() != tag.lower()]
        self._render_chips()
        self._notify_change()

    def get_tags(self) -> List[str]:
        return list(self._tags)

    def set_tags_from_csv(self, csv_str: str):
        self._tags = [p.strip() for p in (csv_str or "").split(",") if p.strip()]
        self._render_chips()
        self._notify_change()


# ---------------- Medal Selector (Max 2 Medals) ----------------
class MedalEditor:
    def __init__(self, parent, initial: Optional[str] = ""):
        self.frame = tk.Frame(parent, bg=THEME["panel_bg"], highlightbackground="#5c4522", highlightthickness=1)
        self._medals: List[str] = parse_medals_csv(initial)

        top_bar = tk.Frame(self.frame, bg=THEME["panel_bg"])
        top_bar.pack(fill="x", padx=6, pady=(4, 2))

        tk.Label(
            top_bar, text="🏅 Clan Medals (Max 2):", bg=THEME["panel_bg"],
            fg=THEME["gold_accent"], font=("Georgia", 9, "bold")
        ).pack(side="left")

        self._count_lbl = tk.Label(
            top_bar, text="", bg=THEME["panel_bg"],
            fg="#fde68a", font=("Arial", 9, "bold")
        )
        self._count_lbl.pack(side="right")

        btn_row = tk.Frame(self.frame, bg=THEME["panel_bg"])
        btn_row.pack(fill="x", padx=4, pady=(0, 4))

        for sym, desc in MEDAL_OPTIONS:
            b = tk.Button(
                btn_row,
                text=f"{sym}  {desc}",
                bg="#1d1611",
                fg="#fde68a",
                bd=1,
                relief="ridge",
                padx=7,
                pady=4,
                font=("Segoe UI Emoji", 10, "bold"),
                activebackground="#4a1c18",
                activeforeground="#ffffff",
                command=lambda s=sym: self.toggle_medal(s)
            )
            b.pack(side="left", padx=2, pady=2)

        self._selected_bar = tk.Frame(self.frame, bg=THEME["bg_dark"], highlightbackground="#2c2219", highlightthickness=1)
        self._selected_bar.pack(fill="x", padx=6, pady=(0, 6))
        self._render_selected()

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def _render_selected(self):
        for w in list(self._selected_bar.winfo_children()):
            w.destroy()

        self._count_lbl.configure(
            text=f"{len(self._medals)}/{MAX_MEDALS_PER_MEMBER}",
            fg="#4ade80" if len(self._medals) <= MAX_MEDALS_PER_MEMBER else "#ef4444"
        )

        if not self._medals:
            tk.Label(
                self._selected_bar, text="No medals assigned",
                bg=THEME["bg_dark"], fg="#a8a29e", font=("Arial", 9), padx=6, pady=4
            ).pack(anchor="w")
            return

        for m in self._medals:
            chip = tk.Frame(self._selected_bar, bg="#261c14", bd=1, relief="solid")
            chip.pack(side="left", padx=5, pady=4)
            tk.Label(chip, text=m, bg="#261c14", fg="#fde68a", font=("Segoe UI Emoji", 15, "bold"), padx=8).pack(side="left")
            tk.Button(
                chip, text="✕", bg="#261c14", fg="#ef4444", bd=0, padx=5,
                font=("Arial", 9, "bold"), command=lambda mm=m: self.remove_medal(mm)
            ).pack(side="left")

    def toggle_medal(self, symbol: str):
        if symbol in self._medals:
            self.remove_medal(symbol)
            return
        if len(self._medals) >= MAX_MEDALS_PER_MEMBER:
            messagebox.showwarning(
                "Medal Limit Reached",
                f"A clan member can have at most {MAX_MEDALS_PER_MEMBER} medals. Remove one first."
            )
            return
        self._medals.append(symbol)
        self._render_selected()

    def remove_medal(self, symbol: str):
        self._medals = [m for m in self._medals if m != symbol]
        self._render_selected()

    def get_medals_csv(self) -> str:
        return format_medals_csv(self._medals)

    def set_medals_from_csv(self, raw_str: str):
        self._medals = parse_medals_csv(raw_str)
        self._render_selected()


# ---------------- SQLite-Backed Desi Clan Manager ----------------
class DesiClanManagerSQLite(ctk.CTk):
    def __init__(self, db_path: str = DB_FILE, log_db_path: str = LOG_DB_FILE):
        super().__init__()
        apply_treeview_style()
        self.db_path = db_path
        self.log_db_path = log_db_path

        self.title(f"{self.get_clan_name()} • CITADEL")
        self.geometry("1180x250")
        self.minsize(1040, 220)
        self.resizable(True, True)
        self.configure(fg_color=THEME["bg_dark"])

        self._open_popups: set = set()
        self._search_after_id: Optional[str] = None
        self._clan_icon_photo: Optional[object] = None

        self.init_database()
        self.init_log_database()
        self._build_action_panel()
        self.refresh_clan_icon_display()
        self.apply_main_screen_branding()

        self.bind("<F8>", lambda e: self.quick_add())
        self.bind_all("<Control-f>", lambda e: self.show_search(e))
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.record_history_snapshot()
        self.start_candle_flicker()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA busy_timeout = 5000;")
        return conn

    def _connect_logs(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.log_db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA busy_timeout = 5000;")
        return conn

    def init_database(self):
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS app_meta (
                    meta_key TEXT PRIMARY KEY,
                    meta_val TEXT
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    tag_id TEXT PRIMARY KEY,
                    name TEXT,
                    state TEXT,
                    map TEXT,
                    role TEXT,
                    status TEXT,
                    discord_id TEXT,
                    clan TEXT,
                    reason TEXT,
                    note TEXT,
                    tags TEXT,
                    medals TEXT,
                    proof TEXT,
                    date TEXT,
                    joined_level TEXT,
                    current_level TEXT,
                    clan_joined_date TEXT,
                    clan_frozen_days INTEGER
                )
            """)
            members_cols = [r["name"] for r in cur.execute("PRAGMA table_info(members)").fetchall()]
            for col_name, col_type in [
                ("medals", "TEXT"),
                ("joined_level", "TEXT"),
                ("current_level", "TEXT"),
                ("clan_joined_date", "TEXT"),
                ("clan_frozen_days", "INTEGER"),
            ]:
                if col_name not in members_cols:
                    cur.execute(f"ALTER TABLE members ADD COLUMN {col_name} {col_type};")

            cur.execute("""
                CREATE TABLE IF NOT EXISTS weekly_bounty_points (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tag_id TEXT NOT NULL,
                    week_sunday TEXT NOT NULL,
                    entry_date TEXT NOT NULL,
                    points INTEGER NOT NULL,
                    UNIQUE(tag_id, week_sunday),
                    FOREIGN KEY (tag_id) REFERENCES members(tag_id) ON UPDATE CASCADE ON DELETE CASCADE
                )
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_bounty_tag_sunday ON weekly_bounty_points(tag_id, week_sunday);")

            cur.execute("""
                CREATE TABLE IF NOT EXISTS clan_table (
                    medals TEXT,
                    tag_id TEXT PRIMARY KEY,
                    name TEXT,
                    state TEXT,
                    map TEXT,
                    role TEXT,
                    status TEXT,
                    discord_id TEXT,
                    note TEXT,
                    tags TEXT,
                    date TEXT,
                    FOREIGN KEY (tag_id) REFERENCES members(tag_id) ON UPDATE CASCADE ON DELETE CASCADE
                )
            """)
            clan_cols = [r["name"] for r in cur.execute("PRAGMA table_info(clan_table)").fetchall()]
            if "medals" not in clan_cols:
                cur.execute("ALTER TABLE clan_table ADD COLUMN medals TEXT;")

            for tbl in ("blacklisted_table", "removed_table", "left_table"):
                cur.execute(f"""
                    CREATE TABLE IF NOT EXISTS {tbl} (
                        tag_id TEXT PRIMARY KEY,
                        name TEXT,
                        reason TEXT,
                        note TEXT,
                        tags TEXT,
                        proof TEXT,
                        date TEXT,
                        FOREIGN KEY (tag_id) REFERENCES members(tag_id) ON UPDATE CASCADE ON DELETE CASCADE
                    )
                """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS other_clan_table (
                    tag_id TEXT PRIMARY KEY,
                    name TEXT,
                    role TEXT,
                    note TEXT,
                    tags TEXT,
                    clan TEXT,
                    date TEXT,
                    FOREIGN KEY (tag_id) REFERENCES members(tag_id) ON UPDATE CASCADE ON DELETE CASCADE
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS monster_hunt (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    month TEXT,
                    day INTEGER,
                    members INTEGER,
                    time TEXT,
                    map TEXT,
                    server TEXT,
                    done INTEGER,
                    note TEXT,
                    proof TEXT,
                    attendees TEXT
                )
            """)
            mh_cols = [r["name"] for r in cur.execute("PRAGMA table_info(monster_hunt)").fetchall()]
            if "attendees" not in mh_cols:
                cur.execute("ALTER TABLE monster_hunt ADD COLUMN attendees TEXT;")

            cur.execute("""
                CREATE TABLE IF NOT EXISTS roster_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    snap_label TEXT NOT NULL,
                    clan_count INTEGER NOT NULL,
                    other_clan_count INTEGER NOT NULL,
                    removed_count INTEGER NOT NULL,
                    blacklisted_count INTEGER NOT NULL,
                    left_count INTEGER NOT NULL,
                    total_count INTEGER NOT NULL
                )
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_clan_name_nocase ON clan_table(name COLLATE NOCASE);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_clan_discord_nocase ON clan_table(discord_id COLLATE NOCASE);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_bl_name_nocase ON blacklisted_table(name COLLATE NOCASE);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_rem_name_nocase ON removed_table(name COLLATE NOCASE);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_left_name_nocase ON left_table(name COLLATE NOCASE);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_other_name_nocase ON other_clan_table(name COLLATE NOCASE);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_hunt_month_day_time ON monster_hunt(month, day, time);")

    def init_log_database(self):
        with self._connect_logs() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS activity_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    log_type TEXT NOT NULL,
                    roster TEXT,
                    tag_id TEXT,
                    name TEXT,
                    details TEXT
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_activity_type_id ON activity_log(log_type, id DESC);")

    # ---------------- Weekly Bounty Points CRUD ----------------
    def upsert_weekly_bounty_points(
        self,
        tag_id: str,
        week_sunday: datetime.date,
        entry_date: datetime.date,
        points: int
    ):
        norm_tag = normalize_tag_input(tag_id)
        sun_str = week_sunday.strftime("%d-%m-%Y")
        entry_str = entry_date.strftime("%d-%m-%Y")
        with self._connect() as conn:
            conn.execute("INSERT OR IGNORE INTO members (tag_id) VALUES (?)", (norm_tag,))
            conn.execute(
                """
                INSERT INTO weekly_bounty_points (tag_id, week_sunday, entry_date, points)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(tag_id, week_sunday) DO UPDATE SET
                    entry_date = excluded.entry_date,
                    points = excluded.points
                """,
                (norm_tag, sun_str, entry_str, int(points))
            )
        self.write_activity_log(
            log_type="BOUNTY",
            roster="Weekly Bounty Points",
            tag_id=norm_tag,
            name=f"Week {sun_str}",
            details=f"Published {int(points):,} pts (entered {entry_str})"
        )

    def load_weekly_bounty_points(self, tag_id: str) -> List[Dict[str, object]]:
        norm_tag = normalize_tag_input(tag_id)
        rows_out: List[Dict[str, object]] = []
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT id, week_sunday, entry_date, points
                    FROM weekly_bounty_points
                    WHERE tag_id = ?
                    """,
                    (norm_tag,)
                ).fetchall()
                for r in rows:
                    d_sun = parse_date_ddmmyyyy(r["week_sunday"]) or datetime.date.min
                    rows_out.append({
                        "id": int(r["id"]),
                        "week_sunday": r["week_sunday"],
                        "entry_date": r["entry_date"],
                        "points": int(r["points"] or 0),
                        "_sort": d_sun,
                    })
                rows_out.sort(key=lambda item: item["_sort"])
        except Exception:
            pass
        return rows_out

    def delete_weekly_bounty_entry(self, tag_id: str, entry_id: int):
        norm_tag = normalize_tag_input(tag_id)
        with self._connect() as conn:
            conn.execute("DELETE FROM weekly_bounty_points WHERE id = ? AND tag_id = ?", (entry_id, norm_tag))
        self.write_activity_log(
            log_type="BOUNTY",
            roster="Weekly Bounty Points",
            tag_id=norm_tag,
            name=f"Entry #{entry_id}",
            details="Removed weekly bounty entry"
        )

    def _get_meta(self, key: str, default: str = "") -> str:
        try:
            with self._connect() as conn:
                row = conn.execute("SELECT meta_val FROM app_meta WHERE meta_key = ?", (key,)).fetchone()
                if row and row["meta_val"] is not None and str(row["meta_val"]) != "":
                    return str(row["meta_val"])
        except Exception:
            pass
        return default

    def _set_meta(self, key: str, val: str):
        try:
            with self._connect() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO app_meta (meta_key, meta_val) VALUES (?, ?)",
                    (key, val)
                )
        except Exception:
            pass

    def get_clan_name(self) -> str:
        return self._get_meta("clan_name", "DESI CLAN")

    def set_clan_name(self, name: str):
        cleaned = (name or "").strip() or "DESI CLAN"
        self._set_meta("clan_name", cleaned)
        self.apply_main_screen_branding()

    def get_clan_quote(self) -> str:
        return self._get_meta("clan_quote", CLAN_TAGLINE)

    def set_clan_quote(self, quote: str):
        cleaned = (quote or "").strip() or CLAN_TAGLINE
        self._set_meta("clan_quote", cleaned)
        self.apply_main_screen_branding()

    def get_main_ui_colors(self) -> Dict[str, str]:
        return {
            "clan_name_color": self._get_meta("main_clan_name_color", THEME["gold_accent"]),
            "clan_quote_color": self._get_meta("main_clan_quote_color", "#fde68a"),
            "main_panel_bg": self._get_meta("main_panel_bg", THEME["panel_bg"]),
            "main_panel_border": self._get_meta("main_panel_border", THEME["gold_accent"]),
        }

    def set_main_ui_colors(
        self,
        clan_name_color: Optional[str] = None,
        clan_quote_color: Optional[str] = None,
        main_panel_bg: Optional[str] = None,
        main_panel_border: Optional[str] = None,
    ):
        if clan_name_color:
            self._set_meta("main_clan_name_color", clan_name_color)
        if clan_quote_color:
            self._set_meta("main_clan_quote_color", clan_quote_color)
        if main_panel_bg:
            self._set_meta("main_panel_bg", main_panel_bg)
        if main_panel_border:
            self._set_meta("main_panel_border", main_panel_border)
        self.apply_main_screen_branding()

    def apply_main_screen_branding(self):
        clan_name = self.get_clan_name()
        clan_quote = self.get_clan_quote()
        colors = self.get_main_ui_colors()

        if self.winfo_exists():
            self.title(f"{clan_name} • CITADEL")
        if hasattr(self, "title_label") and self.title_label.winfo_exists():
            self.title_label.configure(text=clan_name, text_color=colors["clan_name_color"])
        if hasattr(self, "quote_label") and self.quote_label.winfo_exists():
            self.quote_label.configure(text=clan_quote, text_color=colors["clan_quote_color"])
        if hasattr(self, "main_panel") and self.main_panel.winfo_exists():
            self.main_panel.configure(
                fg_color=colors["main_panel_bg"],
                border_color=colors["main_panel_border"]
            )

    def get_last_10_days_table_entries(self) -> List[Dict[str, object]]:
        today = datetime.date.today()
        last_10_dates = [today - datetime.timedelta(days=offset) for offset in range(9, -1, -1)]
        iso_to_counts: Dict[str, Dict[str, int]] = {
            d.isoformat(): {k: 0 for k, _, _ in CATEGORY_SPECS} for d in last_10_dates
        }

        try:
            with self._connect() as conn:
                for ui_tbl, cfg in TABLES.items():
                    sql_tbl = cfg["sql_table"]
                    rows = conn.execute(f"SELECT COALESCE(date, '') AS dt FROM {sql_tbl}").fetchall()
                    for r in rows:
                        parsed = parse_date_ddmmyyyy(r["dt"])
                        if parsed and parsed.isoformat() in iso_to_counts:
                            iso_to_counts[parsed.isoformat()][ui_tbl] += 1
        except Exception:
            pass

        result: List[Dict[str, object]] = []
        for d in last_10_dates:
            iso_k = d.isoformat()
            row_obj: Dict[str, object] = {
                "date": iso_k,
                "day_label": d.strftime("%d %b"),
            }
            for k, _, _ in CATEGORY_SPECS:
                row_obj[k] = iso_to_counts[iso_k].get(k, 0)
            result.append(row_obj)
        return result

    def get_clan_icon_path(self) -> str:
        return self._get_meta("clan_icon_path", "")

    def set_clan_icon_path(self, img_path: str):
        self._set_meta("clan_icon_path", img_path)

    def refresh_clan_icon_display(self):
        if not hasattr(self, "clan_icon_holder") or not self.clan_icon_holder.winfo_exists():
            return
        for child in list(self.clan_icon_holder.winfo_children()):
            child.destroy()
        self._clan_icon_photo = None

        img_path = self.get_clan_icon_path()
        if not img_path or not os.path.exists(img_path):
            self.clan_icon_holder.configure(height=2)
            return

        self.clan_icon_holder.configure(height=36)
        if Image and ImageTk:
            try:
                rgba = Image.open(img_path).convert("RGBA").resize((32, 32), Image.Resampling.LANCZOS)
                bg_layer = Image.new("RGBA", rgba.size, _hex_to_rgba_tuple(THEME["card_bg"], 255))
                composited = Image.alpha_composite(bg_layer, rgba).convert("RGB")
                photo = ImageTk.PhotoImage(composited)
                self._clan_icon_photo = photo
                lbl = tk.Label(self.clan_icon_holder, image=photo, bg=THEME["card_bg"], bd=0, highlightthickness=0)
                lbl.pack(pady=(1, 0))
                return
            except Exception:
                pass

        try:
            tk_img = tk.PhotoImage(file=img_path)
            self._clan_icon_photo = tk_img
            lbl = tk.Label(self.clan_icon_holder, image=tk_img, bg=THEME["card_bg"], bd=0, highlightthickness=0)
            lbl.pack(pady=(1, 0))
        except Exception:
            self.clan_icon_holder.configure(height=2)

    def write_activity_log(
        self,
        log_type: str,
        roster: str = "",
        tag_id: str = "",
        name: str = "",
        details: str = ""
    ):
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with self._connect_logs() as conn:
                conn.execute(
                    """
                    INSERT INTO activity_log (timestamp, log_type, roster, tag_id, name, details)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (ts, log_type.upper(), roster, tag_id, name, details)
                )
        except Exception:
            pass

    def _format_diff(self, old_rec: Dict[str, str], new_rec: Dict[str, str]) -> str:
        changes: List[str] = []
        keys = list(dict.fromkeys(list(old_rec.keys()) + list(new_rec.keys())))
        for k in keys:
            if k in ("Date", "Joined Level", "Joined Date", "Frozen Days"):
                continue
            ov = (old_rec.get(k) or "").strip()
            nv = (new_rec.get(k) or "").strip()
            if ov != nv:
                changes.append(f"{k}: '{ov}' -> '{nv}'")
        return "; ".join(changes) if changes else "No field changes"

    def _get_existing_in_table(self, ui_table: str, tag_id: str) -> Optional[Dict[str, str]]:
        norm = normalize_tag_input(tag_id)
        if not norm or ui_table not in TABLES:
            return None
        cfg = TABLES[ui_table]
        cols_sql = ", ".join(cfg["db_cols"])
        try:
            with self._connect() as conn:
                row = conn.execute(
                    f"SELECT {cols_sql} FROM {cfg['sql_table']} WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?",
                    (norm,)
                ).fetchone()
                if row:
                    return self._row_to_ui_dict(row, cfg["db_cols"])
        except Exception:
            return None
        return None

    def _prompt_departure_reason(
        self,
        parent_win,
        tag_norm: str,
        dest_table: str,
        default_reason: str = ""
    ) -> Optional[str]:
        dialog = ctk.CTkToplevel(parent_win)
        dialog.title(f"Reason for {dest_table} — {tag_norm}")
        dialog.geometry("400x215")
        dialog.grab_set()
        dialog.configure(fg_color=THEME["bg_dark"])

        result: List[Optional[str]] = [None]

        ctk.CTkLabel(
            dialog,
            text=f"Select Karan (Reason) to move '{tag_norm}' -> {dest_table}:",
            text_color=THEME["gold_accent"],
            font=ctk.CTkFont(size=12, weight="bold"),
            wraplength=365
        ).pack(pady=(14, 6), padx=12)

        preset_choices = [r for r in REASON_PRESETS if not r.startswith("➕ Custom")] + ["➕ Custom Karan (Reason)..."]
        reason_var = tk.StringVar(
            value=default_reason if default_reason in preset_choices else (preset_choices[0] if preset_choices else "")
        )
        cb = ctk.CTkComboBox(dialog, values=preset_choices, variable=reason_var, width=340, height=30)
        cb.pack(pady=4, padx=12)

        def on_pick(choice: str):
            if choice.startswith("➕ Custom"):
                custom_val = simpledialog.askstring("Custom Karan", "Enter custom reason:", parent=dialog)
                if custom_val and custom_val.strip():
                    cleaned = custom_val.strip()
                    if cleaned not in preset_choices:
                        preset_choices.insert(-1, cleaned)
                        cb.configure(values=preset_choices)
                    reason_var.set(cleaned)
                else:
                    reason_var.set(preset_choices[0] if preset_choices else "")

        cb.configure(command=on_pick)

        btn_row = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_row.pack(pady=(14, 10))

        def confirm():
            chosen = reason_var.get().strip()
            if chosen.startswith("➕ Custom"):
                chosen = ""
            result[0] = chosen
            dialog.destroy()

        def cancel():
            result[0] = None
            dialog.destroy()

        ctk.CTkButton(
            btn_row, text="✓ Confirm Reason", width=135, height=32,
            fg_color=THEME["emerald_btn"], hover_color=THEME["emerald_hover"], command=confirm
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_row, text="Cancel", width=95, height=32,
            fg_color=THEME["slate_btn"], hover_color=THEME["slate_hover"], command=cancel
        ).pack(side="left", padx=6)

        dialog.protocol("WM_DELETE_WINDOW", cancel)
        dialog.bind("<Escape>", lambda e: cancel())
        parent_win.wait_window(dialog)
        return result[0]

    def _confirm_duplicate_shift(
        self,
        parent_win,
        source_table: str,
        dest_table: str,
        tag_norm: str,
        incoming_ui: Dict[str, str],
        existing_ui: Dict[str, str]
    ) -> bool:
        existing_tags = [t.strip() for t in (existing_ui.get("Tags") or "").split(",") if t.strip()]
        incoming_tags = [t.strip() for t in (incoming_ui.get("Tags") or "").split(",") if t.strip()]
        merged_tags = list(dict.fromkeys(existing_tags + incoming_tags))

        ex_note = (existing_ui.get("Note") or "").strip()
        in_note = (incoming_ui.get("Note") or "").strip()
        merged_note = ex_note if not in_note else (in_note if not ex_note or in_note.lower() in ex_note.lower() else f"{ex_note} | {in_note}")

        lines = [
            f"Tag '{tag_norm}' already exists in '{dest_table}'.",
            "Confirm or cancel before shifting:",
            "",
            f"• Existing ({dest_table}): Name='{existing_ui.get('Name', '')}' | Role='{existing_ui.get('Role', '')}' | Note='{ex_note or '-'}'",
            f"• Incoming ({source_table}): Name='{incoming_ui.get('Name', '')}' | Role='{incoming_ui.get('Role', '')}' | Note='{in_note or '-'}'",
            f"• Existing Tags ({len(existing_tags)}): {', '.join(existing_tags) or '-'}",
            f"• Incoming Tags ({len(incoming_tags)}): {', '.join(incoming_tags) or '-'}",
            f"• Combined Tags ({len(merged_tags)}): {', '.join(merged_tags) or '-'}",
            f"• Combined Note: {merged_note or '-'}",
        ]
        return messagebox.askyesno(
            "Duplicate Tag in Target Table — Merge Summary",
            "\n".join(lines),
            parent=parent_win
        )

    def _execute_shift_with_duplicate_check(
        self,
        parent_win,
        source_table: str,
        dest_table: str,
        tag_norm: str,
        incoming_ui: Dict[str, str]
    ) -> bool:
        if dest_table not in TABLES or dest_table == source_table:
            return False

        merged_incoming = dict(incoming_ui)
        m_row = None
        try:
            with self._connect() as conn:
                m_row = conn.execute(
                    """
                    SELECT reason, proof, joined_level, current_level, clan_joined_date, clan_frozen_days, date
                    FROM members WHERE tag_id = ?
                    """,
                    (tag_norm,)
                ).fetchone()
                if m_row:
                    if not (merged_incoming.get("Reason") or "").strip() and m_row["reason"]:
                        merged_incoming["Reason"] = str(m_row["reason"])
                    if not (merged_incoming.get("Proof") or "").strip() and m_row["proof"]:
                        merged_incoming["Proof"] = str(m_row["proof"])
        except Exception:
            m_row = None

        if source_table == "Clan" and dest_table in ("Left", "Blacklisted", "Removed"):
            chosen_reason = self._prompt_departure_reason(
                parent_win, tag_norm, dest_table, default_reason=merged_incoming.get("Reason", "")
            )
            if chosen_reason is None:
                return False
            merged_incoming["Reason"] = chosen_reason

        existing_dest = self._get_existing_in_table(dest_table, tag_norm)
        if existing_dest:
            confirmed = self._confirm_duplicate_shift(
                parent_win, source_table, dest_table, tag_norm, merged_incoming, existing_dest
            )
            if not confirmed:
                return False

        merged_ui = dict(merged_incoming)
        if existing_dest:
            for k, v in existing_dest.items():
                if not merged_ui.get(k) and v:
                    merged_ui[k] = v
            ex_tags = [t.strip() for t in (existing_dest.get("Tags") or "").split(",") if t.strip()]
            in_tags = [t.strip() for t in (merged_ui.get("Tags") or "").split(",") if t.strip()]
            merged_ui["Tags"] = ",".join(dict.fromkeys(ex_tags + in_tags))

            ex_note = (existing_dest.get("Note") or "").strip()
            in_note = (merged_ui.get("Note") or "").strip()
            if ex_note and in_note and in_note.lower() not in ex_note.lower():
                merged_ui["Note"] = f"{ex_note} | {in_note}"
            elif ex_note and not in_note:
                merged_ui["Note"] = ex_note

        merged_ui["Tag ID"] = tag_norm
        merged_ui["Date"] = get_current_date_str()
        db_rec = self._ui_dict_to_db_dict(merged_ui)
        db_rec["tag_id"] = tag_norm

        if source_table == "Clan" and dest_table in ("Removed", "Left", "Blacklisted"):
            anchor_date = (
                (m_row["clan_joined_date"] if m_row and m_row["clan_joined_date"] else None)
                or merged_ui.get("Joined Date")
                or (m_row["date"] if m_row and m_row["date"] else None)
                or merged_incoming.get("Date")
            )
            elapsed = compute_days_elapsed(anchor_date)
            frozen_val = elapsed if elapsed is not None else 0
            db_rec["clan_frozen_days"] = str(frozen_val)
            if anchor_date and not (m_row["clan_joined_date"] if m_row else None):
                db_rec["clan_joined_date"] = anchor_date
        elif dest_table == "Clan":
            today_str = get_current_date_str()
            db_rec["clan_joined_date"] = (
                (m_row["clan_joined_date"] if m_row and m_row["clan_joined_date"] else None)
                or today_str
            )
            db_rec["clan_frozen_days"] = None

        src_cfg = TABLES[source_table]
        dst_cfg = TABLES[dest_table]

        try:
            with self._connect() as conn:
                cur = conn.cursor()
                self._upsert_master_member(cur, db_rec)
                cur.execute(
                    f"DELETE FROM {src_cfg['sql_table']} WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?",
                    (tag_norm,)
                )
                dst_cols = dst_cfg["db_cols"]
                placeholders = ", ".join("?" for _ in dst_cols)
                cols_sql = ", ".join(dst_cols)
                cur.execute(
                    f"INSERT OR REPLACE INTO {dst_cfg['sql_table']} ({cols_sql}) VALUES ({placeholders})",
                    [db_rec.get(c) for c in dst_cols]
                )
            reason_note = f", reason='{merged_ui.get('Reason', '')}'" if merged_ui.get("Reason") else ""
            self.write_activity_log(
                log_type="SHIFT",
                roster=f"{source_table} -> {dest_table}",
                tag_id=tag_norm,
                name=merged_ui.get("Name", ""),
                details=f"Shifted from {source_table} to {dest_table}{reason_note}" + (" (merged duplicate)" if existing_dest else "")
            )
            self.record_history_snapshot()
            return True
        except Exception as e:
            messagebox.showerror("SQLite Shift Error", f"Failed to shift warrior: {e}", parent=parent_win)
            return False

    # ---------------- Curved Gold-Bracket Scroll Switcher ----------------
    def _create_table_reel_switcher(
        self,
        parent,
        table_var: tk.StringVar,
        on_change=None,
        flash_win=None
    ) -> tk.Canvas:
        table_names = list(TABLES.keys())
        canvas = tk.Canvas(
            parent,
            width=162,
            height=34,
            bg=THEME["bg_dark"],
            highlightthickness=0,
            bd=0,
            cursor="hand2"
        )

        def _draw_reel(*_):
            if not canvas.winfo_exists():
                return
            canvas.delete("all")
            w = max(140, int(canvas.cget("width")))
            h = max(30, int(canvas.cget("height")))
            cur_name = table_var.get()

            pad_x, pad_y = 6, 3
            r = 8
            x1, y1, x2, y2 = pad_x, pad_y, w - pad_x, h - pad_y
            pill_bg = "#1b1610"
            gold = "#c99c4e"

            canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=pill_bg, outline="")
            canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=pill_bg, outline="")
            canvas.create_oval(x1, y1, x1 + 2 * r, y1 + 2 * r, fill=pill_bg, outline="")
            canvas.create_oval(x2 - 2 * r, y1, x2, y1 + 2 * r, fill=pill_bg, outline="")
            canvas.create_oval(x1, y2 - 2 * r, x1 + 2 * r, y2, fill=pill_bg, outline="")
            canvas.create_oval(x2 - 2 * r, y2 - 2 * r, x2, y2, fill=pill_bg, outline="")

            canvas.create_arc(
                x1 - 2, y1 - 1, x1 + 14, y2 + 1,
                start=105, extent=150, style="arc", outline=gold, width=2.2
            )
            canvas.create_line(x1 + 26, y1, x1 + 33, y1, fill=gold, width=2)
            canvas.create_line(x1 + 26, y2, x1 + 33, y2, fill=gold, width=2)
            canvas.create_arc(
                x2 - 14, y1 - 1, x2 + 2, y2 + 1,
                start=-75, extent=150, style="arc", outline=gold, width=2.2
            )

            icx, icy = x1 + 17, h / 2
            canvas.create_oval(icx - 5.5, icy - 5.5, icx + 5.5, icy + 5.5, outline=gold, width=1.6)
            canvas.create_line(icx - 7, icy, icx + 7, icy, fill=gold, width=1.3)
            canvas.create_line(icx, icy - 7, icx, icy + 7, fill=gold, width=1.3)

            canvas.create_text(
                x1 + 38,
                h / 2 + 0.5,
                text=cur_name,
                fill="#e9c878",
                font=("Georgia", 11, "bold"),
                anchor="w"
            )

        def _cycle(step: int):
            if not table_names:
                return
            cur = table_var.get()
            idx = table_names.index(cur) if cur in table_names else 0
            nxt = table_names[(idx + step) % len(table_names)]
            table_var.set(nxt)
            _draw_reel()
            if callable(on_change):
                on_change(nxt)
            if flash_win is not None and flash_win.winfo_exists():
                self.flash_royal_seal(flash_win, f"📜 {nxt.upper()}")

        def _on_wheel(event):
            if getattr(event, "num", None) == 4 or getattr(event, "delta", 0) > 0:
                _cycle(-1)
            else:
                _cycle(1)
            return "break"

        canvas.bind("<Button-1>", lambda e: _cycle(1))
        canvas.bind("<MouseWheel>", _on_wheel)
        canvas.bind("<Button-4>", _on_wheel)
        canvas.bind("<Button-5>", _on_wheel)
        table_var.trace_add("write", _draw_reel)
        _draw_reel()
        return canvas

    # ---------------- Visual Polish & Animations ----------------
    def start_candle_flicker(self):
        def _flicker():
            if not self.winfo_exists():
                return
            if hasattr(self, "title_label") and self.title_label.winfo_exists():
                base_col = self.get_main_ui_colors().get("clan_name_color", THEME["gold_accent"])
                flicker_colors = [base_col, "#f97316", "#fde68a", base_col, "#ea580c"]
                self.title_label.configure(text_color=random.choice(flicker_colors))
            self.after(random.randint(140, 320), _flicker)

        _flicker()

    def flash_royal_seal(self, target_window, text="🔥 CITADEL SEAL"):
        if not target_window or not target_window.winfo_exists():
            return
        seal = ctk.CTkLabel(
            target_window,
            text=text,
            font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
            fg_color="#7f1d1d",
            text_color="#fde68a",
            corner_radius=8,
            width=128,
            height=30
        )
        seal.place(relx=0.80, rely=0.08, anchor="center")
        self.after(550, lambda: seal.destroy() if seal.winfo_exists() else None)

    def attach_shield_slashing(self, tree: ttk.Treeview):
        last_hovered = [None]

        def _clear_hover(item):
            if item and tree.winfo_exists() and tree.exists(item):
                tags = list(tree.item(item, "tags"))
                if "hover_slash" in tags:
                    tags.remove("hover_slash")
                    tree.item(item, tags=tuple(tags))

        def _on_hover(event):
            if not tree.winfo_exists():
                return
            item = tree.identify_row(event.y)
            if item != last_hovered[0]:
                _clear_hover(last_hovered[0])
                if item and tree.exists(item):
                    tags = list(tree.item(item, "tags"))
                    if "hover_slash" not in tags:
                        tags.append("hover_slash")
                        tree.item(item, tags=tuple(tags))
                    last_hovered[0] = item
                else:
                    last_hovered[0] = None

        def _on_leave(event):
            _clear_hover(last_hovered[0])
            last_hovered[0] = None

        tree.tag_configure("hover_slash", background="#2d1512", foreground="#fde68a")
        tree.bind("<Motion>", _on_hover)
        tree.bind("<Leave>", _on_leave)

    def animated_click(self, button, callback):
        orig_color = button.cget("fg_color")
        button.configure(fg_color=THEME["torch_glow"])

        def reset_and_exec():
            if button.winfo_exists():
                button.configure(fg_color=orig_color)
            if callback:
                callback()

        self.after(110, reset_and_exec)

    def copy_to_clipboard(self, text: str, label_hint: str = "Copied"):
        if not text:
            return
        try:
            if pyperclip:
                pyperclip.copy(text)
            else:
                self.clipboard_clear()
                self.clipboard_append(text)
            self.flash_royal_seal(self, f"📋 {label_hint}")
        except Exception:
            pass

    # ---------------- Dark Medieval Front Panel (3 Left • Crest Center • 3 Right) ----------------
    def _build_action_panel(self):
        self.main_panel = ctk.CTkFrame(
            self, fg_color=THEME["panel_bg"], corner_radius=8,
            border_width=2, border_color=THEME["gold_accent"]
        )
        self.main_panel.pack(fill="both", expand=True, padx=10, pady=10)

        top_body = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        top_body.pack(fill="both", expand=True, padx=8, pady=(8, 4))

        left_menus = ctk.CTkFrame(top_body, fg_color="transparent")
        left_menus.pack(side="left", fill="x", expand=True, padx=(0, 8))

        crest_bar = ctk.CTkFrame(
            top_body, fg_color=THEME["card_bg"], corner_radius=6,
            border_width=1, border_color="#382b1d", width=250
        )
        crest_bar.pack_propagate(False)
        crest_bar.pack(side="left", fill="y", padx=4)

        right_menus = ctk.CTkFrame(top_body, fg_color="transparent")
        right_menus.pack(side="left", fill="x", expand=True, padx=(8, 0))

        btn_quick = ctk.CTkButton(
            left_menus, text="🗡️ Quick Add (F8)",
            fg_color=THEME["crimson_btn"], hover_color=THEME["crimson_hover"],
            border_width=1, border_color="#5c4522", corner_radius=6,
            font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
            height=50
        )
        btn_quick.configure(command=lambda: self.animated_click(btn_quick, self.quick_add))
        btn_quick.pack(side="left", fill="x", expand=True, padx=(0, 5))

        btn_view = ctk.CTkButton(
            left_menus, text="📜 Citadel Codex",
            fg_color="#78350f", hover_color="#92400e",
            text_color="#fde68a",
            border_width=1, border_color=THEME["gold_accent"], corner_radius=6,
            font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
            height=50
        )
        btn_view.configure(command=lambda: self.animated_click(btn_view, self.show_view_window))
        btn_view.pack(side="left", fill="x", expand=True, padx=5)

        btn_search = ctk.CTkButton(
            left_menus, text="🔍 Realm Search (Ctrl+F)",
            fg_color=THEME["emerald_btn"], hover_color=THEME["emerald_hover"],
            text_color="#ffffff",
            border_width=1, border_color="#22c55e", corner_radius=6,
            font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
            height=50
        )
        btn_search.configure(command=lambda: self.animated_click(btn_search, self.show_search))
        btn_search.pack(side="left", fill="x", expand=True, padx=(5, 0))

        bg_icon = ctk.CTkLabel(
            crest_bar,
            text="🛡️",
            text_color="#2a2119",
            font=ctk.CTkFont(family="Georgia", size=48, weight="bold")
        )
        bg_icon.place(relx=0.5, rely=0.52, anchor="center")

        crest_stack = ctk.CTkFrame(crest_bar, fg_color="transparent")
        crest_stack.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.94)

        self.clan_icon_holder = tk.Frame(crest_stack, bg=THEME["card_bg"], height=2)
        self.clan_icon_holder.pack(fill="x")

        header_row = ctk.CTkFrame(crest_stack, fg_color="transparent")
        header_row.pack(fill="x", pady=(1, 1))

        india_emblem_lbl = ctk.CTkLabel(
            header_row,
            text="🇮🇳",
            text_color=THEME["gold_accent"],
            font=ctk.CTkFont(family="Georgia", size=16, weight="bold")
        )
        india_emblem_lbl.pack(side="left", padx=(4, 2))

        self.title_label = ctk.CTkLabel(
            header_row,
            text=self.get_clan_name(),
            text_color=THEME["gold_accent"],
            font=ctk.CTkFont(family="Georgia", size=16, weight="bold")
        )
        self.title_label.pack(side="left", expand=True)

        swords_lbl = ctk.CTkLabel(
            header_row,
            text="⚔️",
            text_color=THEME["gold_accent"],
            font=ctk.CTkFont(family="Georgia", size=16, weight="bold")
        )
        swords_lbl.pack(side="right", padx=(2, 4))

        self.quote_label = ctk.CTkLabel(
            crest_stack,
            text=self.get_clan_quote(),
            text_color=self.get_main_ui_colors()["clan_quote_color"],
            font=ctk.CTkFont(family="Georgia", size=8, slant="italic"),
            wraplength=225
        )
        self.quote_label.pack(pady=(1, 0))

        btn_monster = ctk.CTkButton(
            right_menus, text="🐉 Monster Hunt",
            fg_color=THEME["purple_btn"], hover_color=THEME["purple_hover"],
            border_width=1, border_color="#5c4522", corner_radius=6,
            font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
            height=50
        )
        btn_monster.configure(command=lambda: self.animated_click(btn_monster, self.show_monster_hunt))
        btn_monster.pack(side="left", fill="x", expand=True, padx=(0, 5))

        btn_under_check = ctk.CTkButton(
            right_menus, text="🛡️ Under Check",
            fg_color="#9a3412", hover_color="#c2410c",
            text_color="#fde68a",
            border_width=1, border_color=THEME["gold_accent"], corner_radius=6,
            font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
            height=50
        )
        btn_under_check.configure(command=lambda: self.animated_click(btn_under_check, self.show_under_check_window))
        btn_under_check.pack(side="left", fill="x", expand=True, padx=5)

        btn_settings = ctk.CTkButton(
            right_menus, text="🏰 Settings & Logs",
            fg_color=THEME["slate_btn"], hover_color=THEME["slate_hover"],
            border_width=1, border_color="#5c4522", corner_radius=6,
            font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
            height=50
        )
        btn_settings.configure(command=lambda: self.animated_click(btn_settings, self.show_settings))
        btn_settings.pack(side="left", fill="x", expand=True, padx=(5, 0))

        status_frame = ctk.CTkFrame(self.main_panel, fg_color="transparent")
        status_frame.pack(fill="x", pady=(2, 4))
        self.status = ctk.CTkLabel(
            status_frame, text="Citadel Online • 8-Char Tag • F8 Add",
            font=ctk.CTkFont(size=10), text_color=THEME["gold_accent"]
        )
        self.status.pack(side="left", padx=(10, 6))
        ctk.CTkButton(
            status_frame, text="☠️ Exit", width=80, height=32,
            fg_color=THEME["crimson_btn"], hover_color=THEME["crimson_hover"],
            command=self.on_close
        ).pack(side="right", padx=(6, 10))

    # ---------------- SQLite Helpers ----------------
    def _row_to_ui_dict(self, row: sqlite3.Row, db_cols: List[str]) -> Dict[str, str]:
        out: Dict[str, str] = {}
        for col in db_cols:
            val = row[col] if col in row.keys() and row[col] is not None else ""
            out[DB_TO_UI_COL.get(col, col)] = str(val)
        return out

    def _ui_dict_to_db_dict(self, ui_rec: Dict[str, str]) -> Dict[str, Optional[str]]:
        out: Dict[str, Optional[str]] = {}
        for k, v in ui_rec.items():
            db_col = UI_TO_DB_COL.get(k, k)
            cleaned = (v or "").strip()
            out[db_col] = cleaned if cleaned != "" else None
        return out

    def _upsert_master_member(self, cur: sqlite3.Cursor, db_fields: Dict[str, Optional[str]]):
        tag_id = normalize_tag_input(db_fields.get("tag_id"))
        if not tag_id:
            return
        cur.execute("SELECT * FROM members WHERE tag_id = ?", (tag_id,))
        existing = cur.fetchone()

        merged: Dict[str, Optional[str]] = {c: None for c in MASTER_COLS}
        if existing:
            for c in MASTER_COLS:
                if c in existing.keys():
                    merged[c] = existing[c]
        merged["tag_id"] = tag_id

        for col in MASTER_COLS:
            if col == "tag_id":
                continue
            incoming_v = db_fields.get(col)
            if incoming_v is None or str(incoming_v).strip() == "":
                continue
            inc_str = str(incoming_v).strip()
            old_str = str(merged[col]).strip() if merged[col] is not None else ""

            if col == "joined_level":
                if not old_str:
                    merged[col] = inc_str
            elif col == "clan_joined_date":
                if not old_str:
                    merged[col] = inc_str
            elif col == "clan_frozen_days":
                merged[col] = inc_str
            elif not old_str:
                merged[col] = inc_str
            elif col in ("note", "reason") and inc_str.lower() not in old_str.lower():
                merged[col] = f"{old_str} | {inc_str}"
            elif col == "tags":
                old_tags = [t.strip() for t in old_str.split(",") if t.strip()]
                new_tags = [t.strip() for t in inc_str.split(",") if t.strip()]
                merged[col] = ",".join(dict.fromkeys(old_tags + new_tags))
            elif col == "medals":
                merged[col] = format_medals_csv(parse_medals_csv(inc_str))
            else:
                merged[col] = inc_str

        placeholders = ", ".join("?" for _ in MASTER_COLS)
        col_sql = ", ".join(MASTER_COLS)
        cur.execute(
            f"INSERT OR REPLACE INTO members ({col_sql}) VALUES ({placeholders})",
            [merged[c] for c in MASTER_COLS]
        )

    def find_record_by_tag(self, tag_id: str) -> Optional[Tuple[str, Dict[str, str]]]:
        norm = normalize_tag_input(tag_id)
        if not norm:
            return None
        try:
            with self._connect() as conn:
                for ui_tbl, cfg in TABLES.items():
                    sql_tbl = cfg["sql_table"]
                    cols_sql = ", ".join(cfg["db_cols"])
                    row = conn.execute(
                        f"SELECT {cols_sql} FROM {sql_tbl} WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?",
                        (norm,)
                    ).fetchone()
                    if row:
                        return ui_tbl, self._row_to_ui_dict(row, cfg["db_cols"])
        except Exception:
            return None
        return None

    def query_table_page(
        self,
        ui_table: str,
        search_q: str = "",
        role_filter: str = "All Roles",
        status_filter: str = "All Statuses",
        sort_ui_col: str = "",
        sort_desc: bool = False,
        page: int = 1,
        page_size: int = PAGE_SIZE
    ) -> Tuple[List[Dict[str, str]], int, int]:
        cfg = TABLES[ui_table]
        sql_tbl = cfg["sql_table"]
        db_cols = cfg["db_cols"]

        where_clauses: List[str] = []
        params: List[object] = []

        q = search_q.strip().lower()
        if q:
            like_q = f"%{q}%"
            searchable = ["tag_id", "name"]
            if "discord_id" in db_cols:
                searchable.append("discord_id")
            or_parts = [f"LOWER(COALESCE({c}, '')) LIKE ?" for c in searchable]
            where_clauses.append("(" + " OR ".join(or_parts) + ")")
            params.extend([like_q] * len(searchable))

        if role_filter != "All Roles" and "role" in db_cols:
            where_clauses.append("LOWER(TRIM(COALESCE(role, ''))) = ?")
            params.append(role_filter.lower())

        if status_filter != "All Statuses" and "status" in db_cols:
            where_clauses.append("LOWER(TRIM(COALESCE(status, ''))) = ?")
            params.append(status_filter.lower())

        where_sql = (" WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        sort_db_col = UI_TO_DB_COL.get(sort_ui_col, "")
        if sort_db_col in db_cols:
            direction = "DESC" if sort_desc else "ASC"
            order_sql = f" ORDER BY LOWER(COALESCE({sort_db_col}, '')) {direction}, {_default_order_sql(ui_table)}"
        else:
            order_sql = f" ORDER BY {_default_order_sql(ui_table)}"

        with self._connect() as conn:
            total_matches = conn.execute(
                f"SELECT COUNT(*) FROM {sql_tbl}{where_sql}", params
            ).fetchone()[0]

            tot_pages = max(1, (total_matches + page_size - 1) // page_size)
            safe_page = min(max(1, page), tot_pages)
            offset = (safe_page - 1) * page_size

            cols_sql = ", ".join(db_cols)
            rows = conn.execute(
                f"SELECT {cols_sql} FROM {sql_tbl}{where_sql}{order_sql} LIMIT ? OFFSET ?",
                params + [page_size, offset]
            ).fetchall()

        return [self._row_to_ui_dict(r, db_cols) for r in rows], total_matches, safe_page

    def query_table_records(
        self,
        ui_table: str,
        search_q: str = "",
        role_filter: str = "All Roles",
        status_filter: str = "All Statuses",
        sort_ui_col: str = "",
        sort_desc: bool = False
    ) -> List[Dict[str, str]]:
        cfg = TABLES[ui_table]
        sql_tbl = cfg["sql_table"]
        db_cols = cfg["db_cols"]

        where_clauses: List[str] = []
        params: List[object] = []

        q = search_q.strip().lower()
        if q:
            like_q = f"%{q}%"
            searchable = ["tag_id", "name"]
            if "discord_id" in db_cols:
                searchable.append("discord_id")
            or_parts = [f"LOWER(COALESCE({c}, '')) LIKE ?" for c in searchable]
            where_clauses.append("(" + " OR ".join(or_parts) + ")")
            params.extend([like_q] * len(searchable))

        if role_filter != "All Roles" and "role" in db_cols:
            where_clauses.append("LOWER(TRIM(COALESCE(role, ''))) = ?")
            params.append(role_filter.lower())

        if status_filter != "All Statuses" and "status" in db_cols:
            where_clauses.append("LOWER(TRIM(COALESCE(status, ''))) = ?")
            params.append(status_filter.lower())

        where_sql = (" WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        sort_db_col = UI_TO_DB_COL.get(sort_ui_col, "")
        if sort_db_col in db_cols:
            direction = "DESC" if sort_desc else "ASC"
            order_sql = f" ORDER BY LOWER(COALESCE({sort_db_col}, '')) {direction}, {_default_order_sql(ui_table)}"
        else:
            order_sql = f" ORDER BY {_default_order_sql(ui_table)}"

        cols_sql = ", ".join(db_cols)
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT {cols_sql} FROM {sql_tbl}{where_sql}{order_sql}",
                params
            ).fetchall()

        return [self._row_to_ui_dict(r, db_cols) for r in rows]

    def get_under_check_members(self) -> List[Dict[str, str]]:
        cfg = TABLES["Clan"]
        cols_sql = ", ".join(cfg["db_cols"])
        results: List[Dict[str, str]] = []
        try:
            with self._connect() as conn:
                rows = conn.execute(f"SELECT {cols_sql} FROM clan_table ORDER BY rowid ASC").fetchall()
                for r in rows:
                    rec = self._row_to_ui_dict(r, cfg["db_cols"])
                    member_tags: Set[str] = {
                        t.strip().lower() for t in (rec.get("Tags") or "").split(",") if t.strip()
                    }
                    missing = [req for req in UNDER_CHECK_REQUIRED_TAGS if req.lower() not in member_tags]
                    if missing:
                        rec["Missing Tags"] = ", ".join(missing)
                        results.append(rec)
        except Exception:
            pass
        return results

    def get_table_counts(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        try:
            with self._connect() as conn:
                for ui_tbl, cfg in TABLES.items():
                    counts[ui_tbl] = conn.execute(f"SELECT COUNT(*) FROM {cfg['sql_table']}").fetchone()[0]
        except Exception:
            for ui_tbl in TABLES:
                counts[ui_tbl] = 0
        return counts

    def get_all_rosters_snapshot(self) -> Dict[str, List[Dict[str, str]]]:
        snapshot: Dict[str, List[Dict[str, str]]] = {}
        try:
            with self._connect() as conn:
                for ui_tbl, cfg in TABLES.items():
                    cols_sql = ", ".join(cfg["db_cols"])
                    rows = conn.execute(f"SELECT {cols_sql} FROM {cfg['sql_table']} ORDER BY {_default_order_sql(ui_tbl)}").fetchall()
                    snapshot[ui_tbl] = [self._row_to_ui_dict(r, cfg["db_cols"]) for r in rows]
        except Exception:
            for ui_tbl in TABLES:
                snapshot[ui_tbl] = []
        return snapshot

    def get_clan_map_distribution(
        self,
    ) -> Tuple[Dict[str, int], Dict[str, List[Dict[str, str]]], Dict[str, Dict[str, int]]]:
        counts: Dict[str, int] = {m: 0 for m in MAPS}
        members_by_map: Dict[str, List[Dict[str, str]]] = {m: [] for m in MAPS}
        role_counts_by_map: Dict[str, Dict[str, int]] = {
            m: {"Elder": 0, "Under Check": 0, "Member": 0} for m in MAPS
        }
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT COALESCE(medals, '') AS medals, tag_id, COALESCE(name, '') AS name,
                           TRIM(COALESCE(map, '')) AS map, COALESCE(role, '') AS role,
                           COALESCE(status, '') AS status
                    FROM clan_table
                    ORDER BY LOWER(COALESCE(name, tag_id)) ASC
                    """
                ).fetchall()
                for r in rows:
                    m_raw = (r["map"] or "").strip()
                    matched_key = next((k for k in MAPS if k.lower() == m_raw.lower()), None)
                    if matched_key:
                        role_clean = (r["role"] or "").strip()
                        counts[matched_key] += 1
                        members_by_map[matched_key].append({
                            "Medals": r["medals"],
                            "Tag ID": r["tag_id"],
                            "Name": r["name"],
                            "Map": matched_key,
                            "Role": role_clean,
                            "Status": r["status"],
                        })
                        r_key = next(
                            (rk for rk in ("Elder", "Under Check", "Member") if rk.lower() == role_clean.lower()),
                            None
                        )
                        if r_key:
                            role_counts_by_map[matched_key][r_key] += 1
        except Exception:
            pass
        return counts, members_by_map, role_counts_by_map

    def record_history_snapshot(self, force_append: bool = False):
        counts = self.get_table_counts()
        c_clan = counts.get("Clan", 0)
        c_other = counts.get("Other Clan", 0)
        c_rem = counts.get("Removed", 0)
        c_bl = counts.get("Blacklisted", 0)
        c_left = counts.get("Left", 0)
        c_tot = sum(counts.values())
        now_label = datetime.datetime.now().strftime("%m-%d %H:%M:%S")

        try:
            with self._connect() as conn:
                last = conn.execute(
                    """
                    SELECT clan_count, other_clan_count, removed_count, blacklisted_count, left_count, total_count
                    FROM roster_history ORDER BY id DESC LIMIT 1
                    """
                ).fetchone()
                unchanged = (
                    last is not None
                    and last["clan_count"] == c_clan
                    and last["other_clan_count"] == c_other
                    and last["removed_count"] == c_rem
                    and last["blacklisted_count"] == c_bl
                    and last["left_count"] == c_left
                    and last["total_count"] == c_tot
                )
                if unchanged and not force_append:
                    return
                conn.execute(
                    """
                    INSERT INTO roster_history
                    (snap_label, clan_count, other_clan_count, removed_count, blacklisted_count, left_count, total_count)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (now_label, c_clan, c_other, c_rem, c_bl, c_left, c_tot)
                )
        except Exception:
            pass

    def get_all_clan_members_brief(self) -> List[Dict[str, str]]:
        out: List[Dict[str, str]] = []
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT tag_id, COALESCE(name, '') AS name, COALESCE(role, '') AS role, COALESCE(map, '') AS map
                    FROM clan_table
                    ORDER BY LOWER(COALESCE(name, tag_id)) ASC
                    """
                ).fetchall()
                for r in rows:
                    label = r["name"].strip() if r["name"].strip() else r["tag_id"]
                    out.append({
                        "tag_id": r["tag_id"],
                        "name": r["name"],
                        "label": label,
                        "role": r["role"],
                        "map": r["map"],
                    })
        except Exception:
            pass
        return out

    # ---------------- Monster Hunt SQLite Operations ----------------
    def load_monster_day_sessions(self, month_str: str, day_num: int) -> List[Dict]:
        sessions: List[Dict] = []
        try:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT id, time, map, server, members, done, note, proof, COALESCE(attendees, '') AS attendees
                    FROM monster_hunt
                    WHERE month = ? AND day = ?
                    ORDER BY time ASC, id ASC
                    """,
                    (month_str, day_num)
                ).fetchall()
                for r in rows:
                    att_list = [t.strip() for t in (r["attendees"] or "").split(",") if t.strip()]
                    sessions.append({
                        "id": r["id"],
                        "time": r["time"] or "18:00",
                        "map": r["map"] or "Map 1",
                        "server": r["server"] or "ASIA",
                        "members": "" if r["members"] is None else str(r["members"]),
                        "done": bool(r["done"]),
                        "note": r["note"] or "",
                        "proof": r["proof"] or "",
                        "attendees": att_list,
                    })
        except Exception:
            pass
        return sessions

    def load_monster_month_days_with_data(self, month_str: str) -> set:
        days = set()
        try:
            with self._connect() as conn:
                rows = conn.execute("SELECT DISTINCT day FROM monster_hunt WHERE month = ?", (month_str,)).fetchall()
                for r in rows:
                    days.add(str(r["day"]))
        except Exception:
            pass
        return days

    def save_monster_session(self, month_str: str, day_num: int, payload: Dict, session_id: Optional[int] = None) -> int:
        att_list = list(dict.fromkeys([normalize_tag_input(t) for t in payload.get("attendees", []) if normalize_tag_input(t)]))
        mem_val = len(att_list)
        done_val = 1 if payload.get("done") else 0
        att_csv = ",".join(att_list)
        t_str = (payload.get("time") or "18:00").strip()
        m_str = (payload.get("map") or "Map 1").strip()
        s_str = (payload.get("server") or "ASIA").strip()
        n_str = (payload.get("note") or "").strip()
        p_str = (payload.get("proof") or "").strip()

        with self._connect() as conn:
            cur = conn.cursor()
            if session_id is not None:
                cur.execute(
                    """
                    UPDATE monster_hunt
                    SET time = ?, map = ?, server = ?, members = ?, done = ?, note = ?, proof = ?, attendees = ?
                    WHERE id = ?
                    """,
                    (t_str, m_str, s_str, mem_val, done_val, n_str, p_str, att_csv, session_id)
                )
                self.write_activity_log(
                    log_type="HUNT",
                    roster="Monster Hunt",
                    tag_id=f"SESS-{session_id}",
                    name=f"{month_str}-{day_num:02d} {t_str}",
                    details=f"Updated {m_str} ({s_str}), joined={mem_val}"
                )
                return session_id
            else:
                cur.execute(
                    """
                    INSERT INTO monster_hunt (month, day, members, time, map, server, done, note, proof, attendees)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (month_str, day_num, mem_val, t_str, m_str, s_str, done_val, n_str, p_str, att_csv)
                )
                new_id = int(cur.lastrowid)
                self.write_activity_log(
                    log_type="HUNT",
                    roster="Monster Hunt",
                    tag_id=f"SESS-{new_id}",
                    name=f"{month_str}-{day_num:02d} {t_str}",
                    details=f"Created {m_str} ({s_str}), joined={mem_val}"
                )
                return new_id

    def delete_monster_session(self, session_id: int, month_str: str = "", day_num: int = 0, time_str: str = ""):
        with self._connect() as conn:
            conn.execute("DELETE FROM monster_hunt WHERE id = ?", (session_id,))
        label_name = f"{month_str}-{day_num:02d} {time_str}".strip() if month_str and day_num else f"Session {session_id}"
        self.write_activity_log(
            log_type="DELETE",
            roster="Monster Hunt",
            tag_id=f"SESS-{session_id}",
            name=label_name,
            details=f"Deleted Monster Hunt session #{session_id}"
        )

    # ---------------- Quick Register ----------------
    def quick_add(self):
        win = ctk.CTkToplevel(self)
        win.title("Darj Yoddha — Quick Register")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])

        ctk.CTkLabel(
            win, text="⚔️ Darj Naya Yoddha (Quick Register) ⚔️",
            text_color=THEME["gold_accent"],
            font=ctk.CTkFont(family="Georgia", size=14, weight="bold")
        ).pack(pady=(10, 6), padx=12)

        table_var = tk.StringVar(value="Clan")
        table_names = list(TABLES.keys())

        table_row = ctk.CTkFrame(win, fg_color="transparent")
        table_row.pack(pady=(0, 8), padx=12)

        ctk.CTkComboBox(
            table_row, values=table_names, variable=table_var, width=190, height=34
        ).pack(side="left", padx=(0, 8))

        reel_canvas = self._create_table_reel_switcher(
            table_row, table_var=table_var, flash_win=win
        )
        reel_canvas.pack(side="left")

        scroll = ctk.CTkScrollableFrame(win, height=455, fg_color=THEME["panel_bg"])
        scroll.pack(fill="both", expand=True, padx=12, pady=8)

        def _scroll_form_wheel(event):
            try:
                inner = getattr(scroll, "_parent_canvas", None)
                if inner is not None:
                    if getattr(event, "num", None) == 4:
                        inner.yview_scroll(-3, "units")
                    elif getattr(event, "num", None) == 5:
                        inner.yview_scroll(3, "units")
                    else:
                        delta = int(-1 * (event.delta / 120)) if event.delta else 0
                        if delta == 0 and event.delta:
                            delta = -1 if event.delta > 0 else 1
                        inner.yview_scroll(delta * 2, "units")
            except Exception:
                pass

        def _bind_form_scroll(widget):
            widget.bind("<MouseWheel>", _scroll_form_wheel, add="+")
            widget.bind("<Button-4>", _scroll_form_wheel, add="+")
            widget.bind("<Button-5>", _scroll_form_wheel, add="+")
            for child in widget.winfo_children():
                _bind_form_scroll(child)

        entries: Dict[str, object] = {}

        def create_fields():
            for w in scroll.winfo_children():
                w.destroy()
            entries.clear()

            sel = table_var.get()

            if sel == "Clan":
                medals_container = tk.Frame(scroll, bg=THEME["panel_bg"])
                medals_container.pack(fill="x", pady=(4, 8))
                medal_editor = MedalEditor(medals_container, initial="")
                medal_editor.pack(fill="x")
                entries["Medals"] = medal_editor

            ctk.CTkLabel(scroll, text="Yoddha Tag ID * (Strictly 8 chars)", text_color=THEME["gold_accent"]).pack(anchor="w", pady=(6, 4))
            tagf = ctk.CTkFrame(scroll, fg_color="transparent")
            tagf.pack(fill="x", pady=(0, 6))

            tag_var = tk.StringVar(value="")
            tag_status_lbl = ctk.CTkLabel(tagf, text="", font=ctk.CTkFont(size=11, weight="bold"))

            count_box_var = tk.StringVar(value="0/8")
            count_box = ctk.CTkLabel(
                tagf, textvariable=count_box_var,
                font=ctk.CTkFont(family="Courier", size=12, weight="bold"),
                fg_color="#1c1917", text_color="#ef4444",
                corner_radius=4, width=45, height=28
            )

            found_rec_info: List[object] = [None, None]
            action_btn = ctk.CTkButton(tagf, text="📋 Paste", width=72, height=30)
            action_btn.pack(side="left", padx=(0, 6))

            def paste_or_go_action():
                if found_rec_info[0]:
                    tbl, rec = found_rec_info[0], found_rec_info[1]
                    self._unregister_and_close(win)
                    self.show_edit_record_window(tbl, rec, lambda: None)
                elif pyperclip:
                    try:
                        tag_var.set(normalize_tag_input(pyperclip.paste() or "")[:TAG_ID_EXACT_LEN])
                    except Exception:
                        pass

            action_btn.configure(command=paste_or_go_action)

            def _run_slot_counter_animation(target_len: int, step: int = 0):
                if not win.winfo_exists():
                    return
                if step < 4:
                    count_box_var.set(f"{random.randint(0, 9)}/8")
                    win.after(40, lambda: _run_slot_counter_animation(target_len, step + 1))
                else:
                    count_box_var.set(f"{target_len}/8")
                    if target_len == TAG_ID_EXACT_LEN:
                        count_box.configure(text_color="#22c55e", fg_color="#14532d")
                    else:
                        count_box.configure(text_color="#ef4444", fg_color="#1c1917")

            def _on_tag_change(*_):
                cur = tag_var.get()
                norm = normalize_tag_input(cur)
                if cur != norm:
                    tag_var.set(norm)
                _run_slot_counter_animation(len(norm))

                if not norm:
                    tag_status_lbl.configure(text="", text_color="#9ca3af")
                    action_btn.configure(text="📋 Paste", fg_color="#3b82f6")
                    found_rec_info[0] = None
                    return

                match = self.find_record_by_tag(norm)
                if match:
                    found_rec_info[0], found_rec_info[1] = match[0], match[1]
                    is_warn = match[0] in ("Blacklisted", "Removed")
                    tag_status_lbl.configure(
                        text=f"⚠ In {match[0]}" if is_warn else f"Maujood in {match[0]}",
                        text_color="#ef4444" if is_warn else "#f59e0b"
                    )
                    action_btn.configure(text="🚀 Kholo", fg_color=THEME["emerald_btn"])
                elif len(norm) != TAG_ID_EXACT_LEN:
                    found_rec_info[0] = None
                    tag_status_lbl.configure(text=f"Need {TAG_ID_EXACT_LEN} chars", text_color="#f59e0b")
                    action_btn.configure(text="📋 Paste", fg_color="#3b82f6")
                else:
                    found_rec_info[0] = None
                    tag_status_lbl.configure(text="✓ Khali (8-char OK)", text_color="#22c55e")
                    action_btn.configure(text="📋 Paste", fg_color="#3b82f6")

            tag_var.trace_add("write", lambda *a: _on_tag_change())

            entries["Tag ID"] = ctk.CTkEntry(tagf, width=140, height=30, textvariable=tag_var)
            entries["Tag ID"].pack(side="left", padx=(0, 6))
            count_box.pack(side="left", padx=(0, 6))
            tag_status_lbl.pack(side="left")

            ctk.CTkLabel(scroll, text="Yoddha Naam (In-game Name)", text_color=THEME["gold_accent"]).pack(anchor="w", pady=(8, 4))
            entries["Name"] = ctk.CTkEntry(scroll, width=420, height=30)
            entries["Name"].pack(pady=4)

            if sel == "Clan":
                lvl_row = ctk.CTkFrame(scroll, fg_color="transparent")
                lvl_row.pack(fill="x", pady=(6, 4))

                j_col = ctk.CTkFrame(lvl_row, fg_color="transparent")
                j_col.pack(side="left", fill="x", expand=True, padx=(0, 6))
                ctk.CTkLabel(j_col, text="Joined Level (Locked)", text_color=THEME["gold_accent"]).pack(anchor="w")
                e_joined_lvl = ctk.CTkEntry(j_col, height=30, placeholder_text="Optional e.g. 45")
                e_joined_lvl.pack(fill="x", pady=2)
                entries["Joined Level"] = e_joined_lvl

                c_col = ctk.CTkFrame(lvl_row, fg_color="transparent")
                c_col.pack(side="left", fill="x", expand=True, padx=(6, 0))
                ctk.CTkLabel(c_col, text="Current Level", text_color=THEME["gold_accent"]).pack(anchor="w")
                e_curr_lvl = ctk.CTkEntry(c_col, height=30, placeholder_text="Optional e.g. 45")
                e_curr_lvl.pack(fill="x", pady=2)
                entries["Current Level"] = e_curr_lvl

                for label, key, vals, default in [
                    ("Prant / State", "State", INDIAN_STATES, "Unknown"),
                    ("Farming Bhoomi (Map)", "Map", MAPS, "Map 1"),
                    ("Padvi / Role", "Role", ["Under Check", "Member", "Elder", "Co-Leader", "Leader"], "Under Check"),
                    ("Sthiti / Status", "Status", ["Active", "On Leave"], "Active")
                ]:
                    ctk.CTkLabel(scroll, text=label, text_color=THEME["gold_accent"]).pack(anchor="w", pady=(8, 4))
                    cb = ctk.CTkComboBox(scroll, values=vals, width=420)
                    cb.set(default)
                    cb.pack(pady=4)
                    entries[key] = cb
                for lbl, key in [("Discord ID", "Discord ID"), ("Tippanee (Note)", "Note")]:
                    ctk.CTkLabel(scroll, text=lbl, text_color=THEME["gold_accent"]).pack(anchor="w", pady=(8, 4))
                    e = ctk.CTkEntry(scroll, width=420, height=30)
                    e.pack(pady=4)
                    entries[key] = e
            elif sel == "Other Clan":
                ctk.CTkLabel(scroll, text="Padvi / Role", text_color=THEME["gold_accent"]).pack(anchor="w", pady=(8, 4))
                cb = ctk.CTkComboBox(scroll, values=["Member", "Elder", "Co-Leader", "Leader"], width=420)
                cb.set("Member")
                cb.pack(pady=4)
                entries["Role"] = cb

                for lbl, key in [("Tippanee (Note)", "Note"), ("Anya Dal (Clan)", "Clan")]:
                    ctk.CTkLabel(scroll, text=lbl, text_color=THEME["gold_accent"]).pack(anchor="w", pady=(8, 4))
                    e = ctk.CTkEntry(scroll, width=420, height=30)
                    e.pack(pady=4)
                    entries[key] = e
            else:
                for lbl, key in [("Karan (Reason)", "Reason"), ("Tippanee (Note)", "Note"), ("Pramaan / Proof", "Proof")]:
                    ctk.CTkLabel(scroll, text=lbl, text_color=THEME["gold_accent"]).pack(anchor="w", pady=(8, 4))
                    if key == "Reason":
                        cb = ctk.CTkComboBox(scroll, values=REASON_PRESETS, width=420)

                        def on_reason_select(choice):
                            if choice.startswith("➕ Custom"):
                                custom_val = simpledialog.askstring("Custom Karan", "Enter custom reason:", parent=win)
                                if custom_val and custom_val.strip():
                                    cleaned = custom_val.strip()
                                    if cleaned not in REASON_PRESETS:
                                        REASON_PRESETS.append(cleaned)
                                    cb.configure(values=REASON_PRESETS)
                                    cb.set(cleaned)
                                else:
                                    cb.set(REASON_PRESETS[1] if len(REASON_PRESETS) > 1 else "")

                        cb.configure(command=on_reason_select)
                        cb.set(REASON_PRESETS[1] if len(REASON_PRESETS) > 1 else REASON_PRESETS[0])
                        cb.pack(pady=4)
                        entries[key] = cb
                    else:
                        e = ctk.CTkEntry(scroll, width=420, height=30)
                        e.pack(pady=4)
                        entries[key] = e

            ctk.CTkLabel(scroll, text="Kavach Runes Box", text_color=THEME["gold_accent"]).pack(anchor="w", pady=(8, 4))
            tags_container = tk.Frame(scroll, bg=THEME["panel_bg"])
            tags_container.pack(fill="x", pady=(0, 6))
            tag_editor = TagEditor(tags_container, initial="")
            tag_editor.pack(fill="x")
            entries["Tags"] = tag_editor

            win.after(20, lambda: _bind_form_scroll(scroll) if scroll.winfo_exists() else None)

            try:
                entries["Tag ID"].focus_set()
            except Exception:
                pass

        table_var.trace_add("write", lambda *a: create_fields())
        create_fields()

        keep_open_var = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            win, text="Keep Durbar Darj open after saving",
            variable=keep_open_var, onvalue=True, offvalue=False
        ).pack(anchor="w", padx=12, pady=(4, 0))

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(8, 10), padx=12)

        save_btn = ctk.CTkButton(
            btn_frame, text="🛡️ DARJ KARO (RECORD)", height=36,
            fg_color=THEME["crimson_btn"], hover_color=THEME["crimson_hover"]
        )
        save_btn.configure(command=lambda: self.animated_click(save_btn, lambda: self.save_quick(win, entries, table_var.get(), keep_open_var.get())))
        save_btn.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_frame, text="← Wapas", height=36, fg_color=THEME["slate_btn"],
            command=lambda: self._unregister_and_close(win)
        ).pack(side="left")

        win.bind("<Return>", lambda e: self.save_quick(win, entries, table_var.get(), keep_open_var.get()))
        win.bind("<Escape>", lambda e: self._unregister_and_close(win))
        self._autosize_and_center(win, padding=(20, 20), min_size=(560, 530), center_on="screen")

    def save_quick(self, win, entries: Dict[str, object], table_name: str, keep_open: bool = False):
        tag_widget = entries.get("Tag ID")
        tag_val = normalize_tag_input(tag_widget.get() if tag_widget else "")
        if not is_valid_8char_tag(tag_val):
            messagebox.showerror(
                "Strict 8-Char Tag Rule",
                f"Only Tag IDs with exact {TAG_ID_EXACT_LEN} alphanumeric characters are accepted (got {len(tag_val)})."
            )
            return

        match = self.find_record_by_tag(tag_val)
        if match:
            tbl, row = match
            warn_prefix = "⚠ WARNING: Tag is in " if tbl in ("Blacklisted", "Removed") else "Tag is already in "
            if messagebox.askyesno(
                "Yoddha Pehle Se Maujood",
                f"{warn_prefix}'{tbl}'.\n\nOpen its Patra card to view, edit, or shift?"
            ):
                self._unregister_and_close(win)
                self.show_edit_record_window(tbl, row, lambda: None)
            return

        cfg = TABLES[table_name]
        ui_data = {h: "" for h in cfg["headers"]}
        ui_data["Tag ID"] = tag_val
        ui_data["Name"] = entries["Name"].get().strip() if "Name" in entries else ""
        today_str = get_current_date_str()
        ui_data["Date"] = today_str

        for h in cfg["headers"]:
            if h in entries and h not in ("Tag ID", "Name", "Date"):
                widget = entries[h]
                if isinstance(widget, TagEditor):
                    ui_data[h] = ",".join(widget.get_tags())
                elif isinstance(widget, MedalEditor):
                    ui_data[h] = widget.get_medals_csv()
                elif isinstance(widget, (ctk.CTkComboBox, ctk.CTkEntry)):
                    val = widget.get().strip()
                    if val.startswith("➕ Custom"):
                        val = ""
                    ui_data[h] = val

        if "Discord ID" in ui_data:
            ui_data["Discord ID"] = normalize_discord_input(ui_data["Discord ID"])

        db_rec = self._ui_dict_to_db_dict(ui_data)
        db_rec["tag_id"] = tag_val

        if table_name == "Clan":
            j_lvl = entries["Joined Level"].get().strip() if "Joined Level" in entries else ""
            c_lvl = entries["Current Level"].get().strip() if "Current Level" in entries else ""
            if j_lvl:
                db_rec["joined_level"] = j_lvl
            if c_lvl:
                db_rec["current_level"] = c_lvl
            elif j_lvl:
                db_rec["current_level"] = j_lvl
            db_rec["clan_joined_date"] = today_str
            db_rec["clan_frozen_days"] = None

        try:
            with self._connect() as conn:
                cur = conn.cursor()
                self._upsert_master_member(cur, db_rec)
                cols_sql = ", ".join(cfg["db_cols"])
                placeholders = ", ".join("?" for _ in cfg["db_cols"])
                cur.execute(
                    f"INSERT OR REPLACE INTO {cfg['sql_table']} ({cols_sql}) VALUES ({placeholders})",
                    [db_rec.get(c) for c in cfg["db_cols"]]
                )
            self.write_activity_log(
                log_type="ADD",
                roster=table_name,
                tag_id=tag_val,
                name=ui_data.get("Name", ""),
                details=f"Added to {table_name}"
            )
            self.record_history_snapshot()
        except Exception as e:
            messagebox.showerror("SQLite Save Error", f"Failed to save warrior: {e}")
            return

        self.flash_royal_seal(self, "📜 DARJ HUA")

        if not keep_open:
            self._unregister_and_close(win)
        else:
            tag_widget.delete(0, "end")
            if "Name" in entries:
                entries["Name"].delete(0, "end")
            if "Joined Level" in entries:
                entries["Joined Level"].delete(0, "end")
            if "Current Level" in entries:
                entries["Current Level"].delete(0, "end")
            if "Discord ID" in entries:
                entries["Discord ID"].delete(0, "end")
            if "Note" in entries:
                entries["Note"].delete(0, "end")
            if "Tags" in entries and isinstance(entries["Tags"], TagEditor):
                entries["Tags"].set_tags_from_csv("")
            if "Medals" in entries and isinstance(entries["Medals"], MedalEditor):
                entries["Medals"].set_medals_from_csv("")
            tag_widget.focus_set()

    # ---------------- Member Detail / Edit + Weekly Bounty Points + Scrollable Body ----------------
    def show_edit_record_window(
        self,
        source_table: str,
        record: Dict[str, str],
        on_save_callback,
        records_list: Optional[List[Dict[str, str]]] = None,
        current_index: int = 0,
        on_navigate=None
    ):
        nav_list: List[Dict[str, str]] = list(records_list) if records_list else [record]
        nav_idx: List[int] = [max(0, min(current_index, len(nav_list) - 1))]

        def _hydrate(rec: Dict[str, str]) -> Dict[str, str]:
            t_norm = normalize_tag_input(rec.get("Tag ID", ""))
            out = dict(rec)
            try:
                with self._connect() as conn:
                    m_row = conn.execute("SELECT * FROM members WHERE tag_id = ?", (t_norm,)).fetchone()
                    if m_row:
                        for col in MASTER_COLS:
                            ui_k = DB_TO_UI_COL.get(col, col)
                            if col in m_row.keys() and m_row[col] is not None:
                                if not out.get(ui_k) or ui_k in ("Joined Level", "Current Level", "Joined Date", "Frozen Days"):
                                    out[ui_k] = str(m_row[col])
            except Exception:
                pass
            return out

        hydrated = _hydrate(nav_list[nav_idx[0]])
        tag_norm = normalize_tag_input(hydrated.get("Tag ID", ""))
        baseline_ui = dict(hydrated)

        win = ctk.CTkToplevel(self)
        win.title(f"Yoddha Patra ({source_table}) — {tag_norm}")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])
        win.geometry("790x780")

        top_hdr = ctk.CTkFrame(win, fg_color="transparent")
        top_hdr.pack(fill="x", padx=12, pady=(10, 4))

        complete_badge_lbl = ctk.CTkLabel(
            top_hdr,
            text="✅",
            text_color="#22c55e",
            font=ctk.CTkFont(family="Segoe UI Emoji", size=18, weight="bold")
        )

        def _sync_complete_badge(tags_csv: Optional[str]):
            if not top_hdr.winfo_exists():
                return
            if has_all_predefined_tags(tags_csv):
                complete_badge_lbl.pack(side="left", padx=(0, 6))
            else:
                complete_badge_lbl.pack_forget()

        title_lbl = ctk.CTkLabel(
            top_hdr, text=f"📜 Yoddha Patra — {tag_norm} ({source_table})",
            text_color=THEME["gold_accent"],
            font=ctk.CTkFont(family="Georgia", size=14, weight="bold")
        )
        title_lbl.pack(side="left")

        _sync_complete_badge(hydrated.get("Tags", ""))

        nav_pos_lbl = ctk.CTkLabel(
            top_hdr,
            text=f"  [{nav_idx[0] + 1}/{len(nav_list)} • Scroll Pill for Records]",
            text_color="#fde68a",
            font=ctk.CTkFont(size=10, weight="bold")
        )
        nav_pos_lbl.pack(side="left", padx=(6, 0))

        record_reel_canvas = tk.Canvas(
            top_hdr,
            width=156,
            height=32,
            bg=THEME["bg_dark"],
            highlightthickness=0,
            bd=0,
            cursor="hand2"
        )
        record_reel_canvas.pack(side="right", padx=(6, 0))

        btn_prev_rec = ctk.CTkButton(top_hdr, text="▲ Prev", width=62, height=26, fg_color=THEME["slate_btn"])
        btn_prev_rec.pack(side="right", padx=(3, 0))

        btn_next_rec = ctk.CTkButton(top_hdr, text="▼ Next", width=62, height=26, fg_color=THEME["slate_btn"])
        btn_next_rec.pack(side="right", padx=(3, 0))

        btn_copy_tag = ctk.CTkButton(
            top_hdr, text="📋 Tag", width=56, height=26, fg_color=THEME["slate_btn"]
        )
        btn_copy_tag.pack(side="right", padx=(3, 0))

        btn_copy_disc = ctk.CTkButton(
            top_hdr, text="📋 Discord", width=70, height=26, fg_color=THEME["slate_btn"]
        )
        btn_copy_disc.pack(side="right", padx=(3, 0))

        body_outer = tk.Frame(win, bg=THEME["bg_dark"])
        body_outer.pack(fill="both", expand=True, padx=12, pady=2)

        body_canvas = tk.Canvas(
            body_outer,
            bg=THEME["bg_dark"],
            highlightthickness=0,
            bd=0
        )
        body_vbar = ttk.Scrollbar(body_outer, orient="vertical", command=body_canvas.yview)
        body_canvas.configure(yscrollcommand=body_vbar.set)

        body_vbar.pack(side="right", fill="y")
        body_canvas.pack(side="left", fill="both", expand=True)

        body_inner = tk.Frame(body_canvas, bg=THEME["bg_dark"])
        body_win_id = body_canvas.create_window((0, 0), window=body_inner, anchor="nw")

        def _sync_scrollregion(_event=None):
            if body_canvas.winfo_exists() and body_inner.winfo_exists():
                body_canvas.configure(scrollregion=body_canvas.bbox("all"))

        def _sync_inner_width(event):
            if body_canvas.winfo_exists() and event.width > 10:
                body_canvas.itemconfigure(body_win_id, width=event.width)

        body_inner.bind("<Configure>", _sync_scrollregion)
        body_canvas.bind("<Configure>", _sync_inner_width)

        tenure_card = ctk.CTkFrame(
            body_inner, fg_color="#17120e", corner_radius=8,
            border_width=1, border_color="#5c4522"
        )
        tenure_card.pack(fill="x", pady=(2, 4))

        tenure_top = ctk.CTkFrame(tenure_card, fg_color="transparent")
        tenure_top.pack(fill="x", padx=10, pady=(6, 4))

        joined_lvl_lbl = ctk.CTkLabel(
            tenure_top, text="", text_color="#fde68a",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        joined_lvl_lbl.pack(side="left", padx=(0, 14))

        joined_date_lbl = ctk.CTkLabel(
            tenure_top, text="", text_color="#d6d3d1",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        joined_date_lbl.pack(side="left", padx=(0, 14))

        days_in_clan_lbl = ctk.CTkLabel(
            tenure_top, text="", text_color="#4ade80",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        days_in_clan_lbl.pack(side="right")

        tenure_bot = ctk.CTkFrame(tenure_card, fg_color="transparent")
        tenure_bot.pack(fill="x", padx=10, pady=(0, 6))

        ctk.CTkLabel(
            tenure_bot, text="Current Level:", text_color=THEME["gold_accent"],
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="left", padx=(0, 6))

        curr_lvl_var = tk.StringVar(value="")
        curr_lvl_entry = ctk.CTkEntry(
            tenure_bot, textvariable=curr_lvl_var, width=90, height=26,
            placeholder_text="e.g. 58"
        )
        curr_lvl_entry.pack(side="left", padx=(0, 10))

        growth_lbl = ctk.CTkLabel(
            tenure_bot, text="", text_color="#93c5fd",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        growth_lbl.pack(side="left")

        def _refresh_tenure_card(rec_data: Dict[str, str]):
            if not tenure_card.winfo_exists():
                return
            j_lvl = (rec_data.get("Joined Level") or "").strip()
            j_date = (rec_data.get("Joined Date") or rec_data.get("Date") or "").strip()
            frozen_raw = (rec_data.get("Frozen Days") or "").strip()

            joined_lvl_lbl.configure(
                text=f"🔒 Joined Lv: {j_lvl}" if j_lvl else "🔒 Joined Lv: —"
            )
            joined_date_lbl.configure(
                text=f"📅 Joined: {j_date}" if j_date else "📅 Joined: —"
            )

            if source_table == "Clan":
                live_days = compute_days_elapsed(j_date)
                if live_days is not None:
                    days_in_clan_lbl.configure(text=f"⏳ Days in Clan: {live_days}d", text_color="#4ade80")
                else:
                    days_in_clan_lbl.configure(text="⏳ Days in Clan: —", text_color="#a8a29e")
            else:
                if frozen_raw != "":
                    days_in_clan_lbl.configure(
                        text=f"🧊 Frozen Days in Clan: {frozen_raw}d ({source_table})",
                        text_color="#f59e0b"
                    )
                else:
                    computed_prev = compute_days_elapsed(j_date)
                    if computed_prev is not None:
                        days_in_clan_lbl.configure(
                            text=f"🧊 Days in Clan: {computed_prev}d ({source_table})",
                            text_color="#f59e0b"
                        )
                    else:
                        days_in_clan_lbl.configure(
                            text=f"🧊 Days in Clan: — ({source_table})",
                            text_color="#a8a29e"
                        )

            growth_lbl.configure(text=f"📈 {format_level_growth(j_lvl, curr_lvl_var.get())}")

        curr_lvl_var.trace_add("write", lambda *a: growth_lbl.configure(
            text=f"📈 {format_level_growth(hydrated.get('Joined Level'), curr_lvl_var.get())}"
        ) if growth_lbl.winfo_exists() else None)

        shift_banner = ctk.CTkFrame(
            body_inner, fg_color=THEME["card_bg"], corner_radius=8,
            border_width=1, border_color=THEME["gold_accent"]
        )
        shift_banner.pack(fill="x", pady=(4, 4))

        ctk.CTkLabel(
            shift_banner, text="⇄ Shift Warrior to Table:",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="left", padx=(10, 6), pady=6)

        other_tables = [t for t in TABLES.keys() if t != source_table]
        shift_target_var = tk.StringVar(value=other_tables[0] if other_tables else source_table)
        shift_combo = ctk.CTkComboBox(
            shift_banner, values=other_tables if other_tables else list(TABLES.keys()),
            variable=shift_target_var, width=165, height=28
        )
        shift_combo.pack(side="left", padx=(0, 8), pady=6)

        dup_hint_lbl = ctk.CTkLabel(
            shift_banner, text="", text_color="#f59e0b",
            font=ctk.CTkFont(size=10, weight="bold")
        )
        dup_hint_lbl.pack(side="left", padx=4)

        def _refresh_dup_hint(*_):
            if not dup_hint_lbl.winfo_exists():
                return
            dest_t = shift_target_var.get()
            dup = self._get_existing_in_table(dest_t, tag_norm)
            if dup:
                dup_hint_lbl.configure(text=f"⚠ Already in {dest_t}")
            else:
                dup_hint_lbl.configure(text="")

        shift_target_var.trace_add("write", lambda *a: _refresh_dup_hint())

        msg_lbl = ctk.CTkLabel(body_inner, text="", text_color="#22c55e", font=ctk.CTkFont(size=11, weight="bold"))
        msg_lbl.pack(pady=1)

        form_container = ctk.CTkFrame(body_inner, fg_color=THEME["panel_bg"], corner_radius=8)
        form_container.pack(fill="x", pady=4)

        bounty_holder = tk.Frame(body_inner, bg=THEME["bg_dark"])
        bounty_holder.pack(fill="x", pady=(6, 8))
        bounty_section_ref: List[Optional[WeeklyBountyPointsSection]] = [None]

        entries: Dict[str, object] = {}

        def _scroll_body_units(steps: int):
            if body_canvas.winfo_exists():
                body_canvas.yview_scroll(steps, "units")

        def _bind_normal_scroll_to_subtree(widget):
            if widget == record_reel_canvas:
                return
            if isinstance(widget, tk.Canvas) and widget != body_canvas:
                return

            def _on_wheel(event):
                w_cls = event.widget.winfo_class() if event.widget else ""
                if w_cls in ("TCombobox", "Entry", "TEntry", "Listbox"):
                    return
                if getattr(event, "num", None) == 4:
                    _scroll_body_units(-3)
                    return "break"
                if getattr(event, "num", None) == 5:
                    _scroll_body_units(3)
                    return "break"
                delta = int(-1 * (event.delta / 120)) if getattr(event, "delta", 0) else 0
                if delta == 0 and getattr(event, "delta", 0):
                    delta = -1 if event.delta > 0 else 1
                if delta != 0:
                    _scroll_body_units(delta * 3)
                    return "break"

            widget.bind("<MouseWheel>", _on_wheel, add="+")
            widget.bind("<Button-4>", _on_wheel, add="+")
            widget.bind("<Button-5>", _on_wheel, add="+")
            for child in widget.winfo_children():
                _bind_normal_scroll_to_subtree(child)

        def _build_bounty_section(cur_tag: str):
            for w in list(bounty_holder.winfo_children()):
                w.destroy()
            sec = WeeklyBountyPointsSection(bounty_holder, manager=self, tag_id=cur_tag)
            sec.pack(fill="x")
            bounty_section_ref[0] = sec

        def _build_record_fields(rec_data: Dict[str, str]):
            for w in list(form_container.winfo_children()):
                w.destroy()
            entries.clear()

            curr_lvl_var.set(rec_data.get("Current Level", ""))
            _refresh_tenure_card(rec_data)

            if "Medals" in TABLES[source_table]["headers"]:
                medals_frame = ctk.CTkFrame(form_container, fg_color="transparent")
                medals_frame.pack(fill="x", padx=8, pady=(6, 4))
                medal_editor = MedalEditor(medals_frame, initial=rec_data.get("Medals", ""))
                medal_editor.pack(fill="x")
                entries["Medals"] = medal_editor

            grid_frame = ctk.CTkFrame(form_container, fg_color="transparent")
            grid_frame.pack(fill="x", padx=8, pady=4)
            grid_frame.grid_columnconfigure(0, weight=1)
            grid_frame.grid_columnconfigure(1, weight=1)

            tags_frame = ctk.CTkFrame(form_container, fg_color="transparent")
            tags_frame.pack(fill="x", padx=8, pady=(2, 8))

            headers = [h for h in TABLES[source_table]["headers"] if h not in ("Tags", "Medals", "Date")]

            row_idx = 0
            for i, h in enumerate(headers):
                col = i % 2
                cell = ctk.CTkFrame(grid_frame, fg_color="transparent")
                cell.grid(row=row_idx, column=col, sticky="ew", padx=6, pady=2)

                ctk.CTkLabel(
                    cell, text=h, text_color=THEME["gold_accent"],
                    font=ctk.CTkFont(size=11, weight="bold")
                ).pack(anchor="w")

                if h == "State":
                    cb = ctk.CTkComboBox(cell, values=INDIAN_STATES, height=28)
                    cb.set(rec_data.get("State") or "Unknown")
                    cb.pack(fill="x")
                    entries[h] = cb
                elif h == "Map":
                    cb = ctk.CTkComboBox(cell, values=MAPS, height=28)
                    cb.set(rec_data.get("Map") or "Map 1")
                    cb.pack(fill="x")
                    entries[h] = cb
                elif h == "Role":
                    roles = ["Member", "Elder", "Co-Leader", "Leader"] if source_table == "Other Clan" else ["Under Check", "Member", "Elder", "Co-Leader", "Leader"]
                    cb = ctk.CTkComboBox(cell, values=roles, height=28)
                    cb.set(rec_data.get("Role") or roles[0])
                    cb.pack(fill="x")
                    entries[h] = cb
                elif h == "Status":
                    cb = ctk.CTkComboBox(cell, values=["Active", "On Leave"], height=28)
                    cb.set(rec_data.get("Status") or "Active")
                    cb.pack(fill="x")
                    entries[h] = cb
                elif h == "Reason" and source_table in ("Removed", "Blacklisted", "Left"):
                    cb = ctk.CTkComboBox(cell, values=REASON_PRESETS, height=28)

                    def on_edit_reason_select(choice):
                        if choice.startswith("➕ Custom"):
                            custom_val = simpledialog.askstring("Custom Karan", "Enter custom reason:", parent=win)
                            if custom_val and custom_val.strip():
                                cleaned = custom_val.strip()
                                if cleaned not in REASON_PRESETS:
                                    REASON_PRESETS.append(cleaned)
                                cb.configure(values=REASON_PRESETS)
                                cb.set(cleaned)
                            else:
                                cb.set(REASON_PRESETS[1] if len(REASON_PRESETS) > 1 else "")

                    cb.configure(command=on_edit_reason_select)
                    cur_r = rec_data.get("Reason", "")
                    if cur_r and cur_r not in REASON_PRESETS:
                        REASON_PRESETS.append(cur_r)
                        cb.configure(values=REASON_PRESETS)
                    cb.set(cur_r if cur_r else (REASON_PRESETS[1] if len(REASON_PRESETS) > 1 else ""))
                    cb.pack(fill="x")
                    entries[h] = cb
                else:
                    e = ctk.CTkEntry(cell, height=28)
                    e.insert(0, rec_data.get(h, ""))
                    e.pack(fill="x")
                    entries[h] = e

                if col == 1:
                    row_idx += 1

            ctk.CTkLabel(
                tags_frame, text="Kavach Runes Box (Chosen tags appear below — scroll down to see all)",
                text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
            ).pack(anchor="w", pady=(2, 2))
            tag_editor = TagEditor(tags_frame, initial=rec_data.get("Tags", ""), on_change=_sync_complete_badge)
            tag_editor.pack(fill="x")
            entries["Tags"] = tag_editor

            _build_bounty_section(normalize_tag_input(rec_data.get("Tag ID", "")))

            win.after(15, lambda: (_sync_scrollregion(), _bind_normal_scroll_to_subtree(body_inner)) if win.winfo_exists() else None)

        def _draw_record_reel():
            if not record_reel_canvas.winfo_exists():
                return
            record_reel_canvas.delete("all")
            w = max(136, int(record_reel_canvas.cget("width")))
            h = max(28, int(record_reel_canvas.cget("height")))
            pad_x, pad_y = 4, 3
            r = 8
            x1, y1, x2, y2 = pad_x, pad_y, w - pad_x, h - pad_y
            pill_bg = "#1b1610"
            gold = "#c99c4e"

            record_reel_canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=pill_bg, outline="")
            record_reel_canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=pill_bg, outline="")
            record_reel_canvas.create_oval(x1, y1, x1 + 2 * r, y1 + 2 * r, fill=pill_bg, outline="")
            record_reel_canvas.create_oval(x2 - 2 * r, y1, x2, y1 + 2 * r, fill=pill_bg, outline="")
            record_reel_canvas.create_oval(x1, y2 - 2 * r, x1 + 2 * r, y2, fill=pill_bg, outline="")
            record_reel_canvas.create_oval(x2 - 2 * r, y2 - 2 * r, x2, y2, fill=pill_bg, outline="")

            record_reel_canvas.create_arc(
                x1 - 2, y1 - 1, x1 + 14, y2 + 1,
                start=105, extent=150, style="arc", outline=gold, width=2.0
            )
            record_reel_canvas.create_arc(
                x2 - 14, y1 - 1, x2 + 2, y2 + 1,
                start=-75, extent=150, style="arc", outline=gold, width=2.0
            )

            icx, icy = x1 + 16, h / 2
            record_reel_canvas.create_text(
                icx, icy, text="⇅", fill=gold, font=("Segoe UI Symbol", 11, "bold")
            )
            record_reel_canvas.create_text(
                x1 + 30,
                h / 2 + 0.5,
                text=f"Rec {nav_idx[0] + 1}/{len(nav_list)}",
                fill="#e9c878",
                font=("Georgia", 10, "bold"),
                anchor="w"
            )

        def _load_record_at_index(new_idx: int):
            nonlocal hydrated, tag_norm, baseline_ui
            if not nav_list:
                return
            clamped = max(0, min(new_idx, len(nav_list) - 1))
            nav_idx[0] = clamped
            hydrated = _hydrate(nav_list[clamped])
            tag_norm = normalize_tag_input(hydrated.get("Tag ID", ""))
            baseline_ui = dict(hydrated)

            win.title(f"Yoddha Patra ({source_table}) — {tag_norm}")
            title_lbl.configure(text=f"📜 Yoddha Patra — {tag_norm} ({source_table})")
            nav_pos_lbl.configure(text=f"  [{clamped + 1}/{len(nav_list)} • Scroll Pill for Records]")
            _draw_record_reel()
            _sync_complete_badge(hydrated.get("Tags", ""))
            _refresh_dup_hint()
            msg_lbl.configure(text="")
            _build_record_fields(hydrated)
            if body_canvas.winfo_exists():
                body_canvas.yview_moveto(0.0)
            if callable(on_navigate):
                try:
                    on_navigate(tag_norm)
                except Exception:
                    pass

        def go_prev_record():
            if nav_idx[0] > 0:
                _load_record_at_index(nav_idx[0] - 1)

        def go_next_record():
            if nav_idx[0] < len(nav_list) - 1:
                _load_record_at_index(nav_idx[0] + 1)

        def _on_record_reel_wheel(event):
            if getattr(event, "num", None) == 4 or getattr(event, "delta", 0) > 0:
                go_prev_record()
                return "break"
            if getattr(event, "num", None) == 5 or getattr(event, "delta", 0) < 0:
                go_next_record()
                return "break"

        record_reel_canvas.bind("<Button-1>", lambda e: go_next_record() if nav_idx[0] < len(nav_list) - 1 else _load_record_at_index(0))
        record_reel_canvas.bind("<MouseWheel>", _on_record_reel_wheel)
        record_reel_canvas.bind("<Button-4>", _on_record_reel_wheel)
        record_reel_canvas.bind("<Button-5>", _on_record_reel_wheel)

        btn_prev_rec.configure(command=go_prev_record)
        btn_next_rec.configure(command=go_next_record)
        btn_copy_tag.configure(command=lambda: self.copy_to_clipboard(tag_norm, "TAG"))
        btn_copy_disc.configure(command=lambda: self.copy_to_clipboard(hydrated.get("Discord ID", ""), "DISCORD"))

        win.bind("<Left>", lambda e: go_prev_record())
        win.bind("<Right>", lambda e: go_next_record())
        win.bind("<Up>", lambda e: go_prev_record() if win.focus_get() not in (curr_lvl_entry,) else None)
        win.bind("<Down>", lambda e: go_next_record() if win.focus_get() not in (curr_lvl_entry,) else None)

        _draw_record_reel()
        _build_record_fields(hydrated)
        _refresh_dup_hint()
        _bind_normal_scroll_to_subtree(body_inner)

        def _read_current_form_ui() -> Optional[Dict[str, str]]:
            merged_ui = dict(hydrated)
            for k, w in entries.items():
                if isinstance(w, TagEditor):
                    merged_ui[k] = ",".join(w.get_tags())
                elif isinstance(w, MedalEditor):
                    merged_ui[k] = w.get_medals_csv()
                elif isinstance(w, (ctk.CTkEntry, ctk.CTkComboBox)):
                    val = w.get().strip()
                    if val.startswith("➕ Custom"):
                        val = ""
                    merged_ui[k] = val
            merged_ui["Current Level"] = curr_lvl_var.get().strip()
            new_tag = normalize_tag_input(merged_ui.get("Tag ID"))
            if not is_valid_8char_tag(new_tag):
                messagebox.showerror(
                    "Strict 8-Char Tag Rule",
                    f"Only Tag IDs with exact {TAG_ID_EXACT_LEN} alphanumeric characters are accepted (got {len(new_tag)})."
                )
                return None
            merged_ui["Tag ID"] = new_tag
            if "Discord ID" in merged_ui:
                merged_ui["Discord ID"] = normalize_discord_input(merged_ui["Discord ID"])
            return merged_ui

        def shift_now():
            dest_tbl = shift_target_var.get()
            if not dest_tbl or dest_tbl == source_table:
                return
            ui_rec = _read_current_form_ui()
            if not ui_rec:
                return

            new_tag = ui_rec["Tag ID"]
            shifted = self._execute_shift_with_duplicate_check(win, source_table, dest_tbl, new_tag, ui_rec)
            if not shifted:
                return

            self.flash_royal_seal(self, f"⇄ {dest_tbl.upper()}")
            if on_save_callback:
                on_save_callback()
            self._unregister_and_close(win)

        btn_shift_now = ctk.CTkButton(
            shift_banner, text="⇄ Shift Now", width=115, height=28,
            fg_color=THEME["purple_btn"], hover_color=THEME["purple_hover"]
        )
        btn_shift_now.configure(command=lambda: self.animated_click(btn_shift_now, shift_now))
        btn_shift_now.pack(side="right", padx=(6, 10), pady=6)

        def delete_record_now():
            if not messagebox.askyesno(
                "Confirm Delete",
                f"Delete '{tag_norm}' ({baseline_ui.get('Name', '')}) from '{source_table}'?"
            ):
                return
            cfg = TABLES[source_table]
            try:
                with self._connect() as conn:
                    cur = conn.cursor()
                    cur.execute(
                        f"DELETE FROM {cfg['sql_table']} WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?",
                        (tag_norm,)
                    )
                    still_present = False
                    for _, t_cfg in TABLES.items():
                        cnt = cur.execute(
                            f"SELECT COUNT(*) FROM {t_cfg['sql_table']} WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?",
                            (tag_norm,)
                        ).fetchone()[0]
                        if cnt > 0:
                            still_present = True
                            break
                    if not still_present:
                        cur.execute(
                            "DELETE FROM members WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?",
                            (tag_norm,)
                        )
                self.write_activity_log(
                    log_type="DELETE",
                    roster=source_table,
                    tag_id=tag_norm,
                    name=baseline_ui.get("Name", ""),
                    details=f"Deleted from {source_table}"
                )
                self.record_history_snapshot()
            except Exception as e:
                messagebox.showerror("Delete Error", f"Failed to delete warrior: {e}")
                return

            self.flash_royal_seal(self, "🗑️ DELETED")
            if on_save_callback:
                on_save_callback()
            self._unregister_and_close(win)

        def save_edited_record(close_after: bool = True):
            ui_rec = _read_current_form_ui()
            if not ui_rec:
                return
            new_tag = ui_rec["Tag ID"]
            ui_rec["Date"] = hydrated.get("Date") or get_current_date_str()
            db_rec = self._ui_dict_to_db_dict(ui_rec)
            db_rec["tag_id"] = new_tag
            db_rec.pop("joined_level", None)
            db_rec.pop("clan_joined_date", None)

            cfg = TABLES[source_table]
            try:
                with self._connect() as conn:
                    cur = conn.cursor()
                    self._upsert_master_member(cur, db_rec)
                    cur.execute(
                        f"DELETE FROM {cfg['sql_table']} WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?",
                        (tag_norm,)
                    )
                    cols_sql = ", ".join(cfg["db_cols"])
                    placeholders = ", ".join("?" for _ in cfg["db_cols"])
                    cur.execute(
                        f"INSERT OR REPLACE INTO {cfg['sql_table']} ({cols_sql}) VALUES ({placeholders})",
                        [db_rec.get(c) for c in cfg["db_cols"]]
                    )
                diff_text = self._format_diff(baseline_ui, ui_rec)
                self.write_activity_log(
                    log_type="EDIT",
                    roster=source_table,
                    tag_id=new_tag,
                    name=ui_rec.get("Name", ""),
                    details=diff_text
                )
                self.record_history_snapshot()
            except Exception as e:
                messagebox.showerror("SQLite Update Error", f"Failed to save record: {e}")
                return

            self.flash_royal_seal(self, "✨ MOHAR LAGAI")
            nav_list[nav_idx[0]] = dict(ui_rec)
            if on_save_callback:
                on_save_callback()
            if close_after:
                self._unregister_and_close(win)
            else:
                msg_lbl.configure(text="✓ Patra surakshit (saved)!", text_color="#22c55e")

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(6, 10), padx=12)

        save_btn = ctk.CTkButton(
            btn_frame, text="💾 Save Changes (Enter)", height=34,
            fg_color=THEME["emerald_btn"], hover_color=THEME["emerald_hover"]
        )
        save_btn.configure(command=lambda: self.animated_click(save_btn, lambda: save_edited_record(close_after=True)))
        save_btn.pack(side="left", padx=(0, 8))

        del_btn = ctk.CTkButton(
            btn_frame, text="🗑️ Delete", height=34, width=90,
            fg_color=THEME["crimson_btn"], hover_color=THEME["crimson_hover"]
        )
        del_btn.configure(command=lambda: self.animated_click(del_btn, delete_record_now))
        del_btn.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_frame, text="Band Karein (Close)", height=34, fg_color=THEME["slate_btn"],
            command=lambda: self._unregister_and_close(win)
        ).pack(side="left")

        win.bind("<Return>", lambda event: save_edited_record(close_after=True))
        win.bind("<Escape>", lambda event: self._unregister_and_close(win))
        self._autosize_and_center(win, padding=(20, 20), min_size=(780, 680), center_on="screen")

    # ---------------- Under Check List Popup ----------------
    def show_under_check_window(self):
        win = ctk.CTkToplevel(self)
        win.title("Under Check — Missing Core Tags")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])

        ctk.CTkLabel(
            win, text="🛡️ Clan Members Under Check",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(family="Georgia", size=14, weight="bold")
        ).pack(pady=(10, 2))

        ctk.CTkLabel(
            win,
            text="Missing any of: SharedRules, KnowShareLocation, KnowShareChampions, KnowPvPConduct, KnowAssist",
            text_color="#d6d3d1", font=ctk.CTkFont(size=10)
        ).pack(pady=(0, 6))

        cols = ("Medals", "Tag ID", "Name", "Role", "Missing Tags")
        tree = ttk.Treeview(win, columns=cols, show="headings", style="Custom.Treeview")
        tree.pack(fill="both", expand=True, padx=12, pady=4)
        self.attach_shield_slashing(tree)

        col_widths = {"Medals": 120, "Tag ID": 100, "Name": 150, "Role": 115, "Missing Tags": 380}
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=col_widths.get(c, 120), anchor="center" if c == "Medals" else "w")

        records_by_iid: Dict[str, Dict[str, str]] = {}
        ordered_records: List[Dict[str, str]] = []
        count_lbl = ctk.CTkLabel(win, text="", text_color="#fde68a", font=ctk.CTkFont(size=11, weight="bold"))
        count_lbl.pack(anchor="w", padx=14, pady=(2, 4))

        def refresh_under_check():
            if not tree.winfo_exists():
                return
            records_by_iid.clear()
            ordered_records.clear()
            for item in tree.get_children():
                tree.delete(item)
            members = self.get_under_check_members()
            for m in members:
                ordered_records.append(m)
                iid = tree.insert(
                    "", "end",
                    values=(
                        m.get("Medals", ""),
                        m.get("Tag ID", ""),
                        m.get("Name", ""),
                        m.get("Role", ""),
                        m.get("Missing Tags", ""),
                    )
                )
                records_by_iid[iid] = m
            count_lbl.configure(text=f"Total Under Check: {len(members)} (Double-click row to edit • Scroll inside viewer)")

        def on_row_double_click(event):
            sel = tree.selection()
            if not sel:
                return
            rec = records_by_iid.get(sel[0])
            if rec:
                idx = next((i for i, item in enumerate(ordered_records) if normalize_tag_input(item.get("Tag ID")) == normalize_tag_input(rec.get("Tag ID"))), 0)
                self.show_edit_record_window(
                    "Clan", rec, refresh_under_check,
                    records_list=ordered_records, current_index=idx
                )

        tree.bind("<Double-1>", on_row_double_click)

        bot_bar = ctk.CTkFrame(win, fg_color="transparent")
        bot_bar.pack(fill="x", padx=12, pady=(2, 10))
        ctk.CTkButton(
            bot_bar, text="🔄 Refresh", fg_color=THEME["slate_btn"], width=100, command=refresh_under_check
        ).pack(side="left")
        ctk.CTkButton(
            bot_bar, text="Close", fg_color=THEME["slate_btn"],
            command=lambda: self._unregister_and_close(win)
        ).pack(side="right")

        refresh_under_check()
        win.bind("<Escape>", lambda event: self._unregister_and_close(win))
        self._autosize_and_center(win, padding=(20, 20), min_size=(870, 460), center_on="screen")

    # ---------------- Paged Table View ----------------
    def show_view_window(self, initial_table: str = "Clan", highlight_tag: Optional[str] = None):
        win = ctk.CTkToplevel(self)
        win.title("Citadel Codex — Clan Members")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])

        ctk.CTkLabel(
            win, text="📜 Citadel Codex — Clan Members (SQLite) 📜",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(family="Georgia", size=15, weight="bold")
        ).pack(pady=(8, 4))

        sort_column = tk.StringVar(value="")
        sort_reverse = tk.BooleanVar(value=False)
        current_page = tk.IntVar(value=1)
        total_pages = tk.IntVar(value=1)
        active_jump_tag: List[Optional[str]] = [normalize_tag_input(highlight_tag) if highlight_tag else None]

        top_frame = ctk.CTkFrame(win, fg_color="transparent")
        top_frame.pack(fill="x", padx=12, pady=4)

        table_var = tk.StringVar(value=initial_table if initial_table in TABLES else "Clan")
        table_combo = ctk.CTkComboBox(top_frame, values=list(TABLES.keys()), variable=table_var, width=130)
        table_combo.pack(side="left", padx=(0, 6))
        table_combo.configure(command=lambda v: reset_and_refresh())

        reel_switcher = self._create_table_reel_switcher(
            top_frame,
            table_var=table_var,
            on_change=lambda _v: reset_and_refresh()
        )
        reel_switcher.pack(side="left", padx=(0, 8))

        filter_var = tk.StringVar(value="")
        filter_entry = ctk.CTkEntry(top_frame, textvariable=filter_var, width=155, placeholder_text="Search Tag / Name / Discord")
        filter_entry.pack(side="left", padx=(0, 6))

        role_filter_var = tk.StringVar(value="All Roles")
        role_combo = ctk.CTkComboBox(
            top_frame, values=["All Roles", "Leader", "Co-Leader", "Elder", "Member", "Under Check"],
            variable=role_filter_var, width=112
        )
        role_combo.configure(command=lambda v: reset_and_refresh())

        status_filter_var = tk.StringVar(value="All Statuses")
        status_combo = ctk.CTkComboBox(
            top_frame, values=["All Statuses", "Active", "On Leave"],
            variable=status_filter_var, width=112
        )
        status_combo.configure(command=lambda v: reset_and_refresh())

        def _sync_table_filter_widgets(tbl_name: str):
            has_role = tbl_name in ("Clan", "Other Clan")
            has_status = tbl_name == "Clan"

            if not has_role:
                role_filter_var.set("All Roles")
            if not has_status:
                status_filter_var.set("All Statuses")

            if role_combo.winfo_exists():
                if has_role:
                    role_combo.pack(side="left", padx=(0, 6))
                else:
                    role_combo.pack_forget()

            if status_combo.winfo_exists():
                if has_status:
                    status_combo.pack(side="left", padx=(0, 6))
                else:
                    status_combo.pack_forget()

        page_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        page_frame.pack(side="right")

        btn_prev = ctk.CTkButton(page_frame, text="◄", width=28, height=26, fg_color=THEME["slate_btn"])
        btn_prev.pack(side="left", padx=(0, 2))
        lbl_page_info = ctk.CTkLabel(page_frame, text="1/1", text_color=THEME["text_parchment"], font=ctk.CTkFont(size=11))
        lbl_page_info.pack(side="left", padx=4)
        btn_next = ctk.CTkButton(page_frame, text="►", width=28, height=26, fg_color=THEME["slate_btn"])
        btn_next.pack(side="left", padx=(2, 0))

        tree_frame = ctk.CTkFrame(win, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=12, pady=4)

        tree = ttk.Treeview(tree_frame, show="headings", style="Custom.Treeview")
        tree.pack(fill="both", expand=True)
        self.attach_shield_slashing(tree)

        blue_line_overlay = tk.Canvas(
            tree,
            height=4,
            bg="#38bdf8",
            highlightthickness=0,
            bd=0
        )

        def _position_blue_line(item_id: Optional[str]):
            if not tree.winfo_exists() or not blue_line_overlay.winfo_exists():
                return
            if not item_id or not tree.exists(item_id):
                blue_line_overlay.place_forget()
                return
            bbox = tree.bbox(item_id)
            if not bbox:
                blue_line_overlay.place_forget()
                return
            bx, by, bw, bh = bbox
            if bw <= 0 or bh <= 0:
                blue_line_overlay.place_forget()
                return
            tree.update_idletasks()
            tw = max(bw, tree.winfo_width())
            blue_line_overlay.configure(width=tw, height=3)
            blue_line_overlay.place(x=0, y=max(0, by + bh - 3))
            tk.Misc.lift(blue_line_overlay)

        tree.tag_configure("role_leader", background="#b45309", foreground="#ffffff")
        tree.tag_configure("role_coleader", background="#1e3a8a", foreground="#ffffff")
        tree.tag_configure("role_member", background="#14532d", foreground="#ffffff")
        tree.tag_configure("role_undercheck", background="#7f1d1d", foreground="#ffffff")
        tree.tag_configure("search_green_blue", background="#15803d", foreground="#eff6ff")

        def on_header_click(col):
            if sort_column.get() == col:
                sort_reverse.set(not sort_reverse.get())
            else:
                sort_column.set(col)
                sort_reverse.set(False)
            refresh_table()

        def _highlight_tag_in_tree(tag_to_find: Optional[str]):
            if not tree.winfo_exists():
                return
            norm = normalize_tag_input(tag_to_find)
            active_jump_tag[0] = norm if norm else None
            if not norm:
                _position_blue_line(None)
                return
            tbl = table_var.get()
            headers = TABLES[tbl]["headers"]
            tag_idx = headers.index("Tag ID") if "Tag ID" in headers else -1
            if tag_idx < 0:
                return
            for iid in tree.get_children():
                vals = tree.item(iid, "values")
                if tag_idx < len(vals) and normalize_tag_input(vals[tag_idx]) == norm:
                    tree.item(iid, tags=("search_green_blue",))
                    tree.selection_set(iid)
                    tree.see(iid)
                    tree.after(30, lambda _i=iid: _position_blue_line(_i) if tree.winfo_exists() else None)
                    break

        def refresh_table(initial_jump: bool = False):
            if not tree.winfo_exists():
                return
            if blue_line_overlay.winfo_exists():
                blue_line_overlay.place_forget()
            tbl = table_var.get()
            _sync_table_filter_widgets(tbl)
            headers = TABLES[tbl]["headers"]
            tree["columns"] = tuple(headers)

            for h in headers:
                arrow = (" ▼" if sort_reverse.get() else " ▲") if sort_column.get() == h else ""
                tree.heading(h, text=f"{h}{arrow}", command=lambda _h=h: on_header_click(_h))
                col_w = 120 if h == "Medals" else 105
                tree.column(h, width=col_w, anchor="center" if h == "Medals" else "w")

            for r in tree.get_children():
                tree.delete(r)

            target_page = current_page.get()
            target_norm = active_jump_tag[0] if (active_jump_tag[0] and initial_jump) else None

            if target_norm:
                all_matching = self.query_table_records(
                    ui_table=tbl,
                    search_q=filter_var.get(),
                    role_filter=role_filter_var.get(),
                    status_filter=status_filter_var.get(),
                    sort_ui_col=sort_column.get(),
                    sort_desc=sort_reverse.get()
                )
                for idx, rec_item in enumerate(all_matching):
                    if normalize_tag_input(rec_item.get("Tag ID", "")) == target_norm:
                        target_page = (idx // PAGE_SIZE) + 1
                        break

            page_rows, total_matches, safe_page = self.query_table_page(
                ui_table=tbl,
                search_q=filter_var.get(),
                role_filter=role_filter_var.get(),
                status_filter=status_filter_var.get(),
                sort_ui_col=sort_column.get(),
                sort_desc=sort_reverse.get(),
                page=target_page,
                page_size=PAGE_SIZE
            )

            tot = max(1, (total_matches + PAGE_SIZE - 1) // PAGE_SIZE)
            total_pages.set(tot)
            current_page.set(safe_page)
            order_hint = " • Latest First" if tbl in LATEST_FIRST_TABLES and not sort_column.get() else ""
            lbl_page_info.configure(text=f"{safe_page}/{tot} ({total_matches}){order_hint} • Scroll Pages")

            target_item_id = None
            for r in page_rows:
                vals = [r.get(h, "") for h in headers]
                row_tag = ()
                rec_norm = normalize_tag_input(r.get("Tag ID", ""))
                if active_jump_tag[0] and rec_norm == active_jump_tag[0]:
                    row_tag = ("search_green_blue",)
                elif tbl == "Clan":
                    role = (r.get("Role") or "").strip().lower()
                    if role == "leader":
                        row_tag = ("role_leader",)
                    elif role in ("co-leader", "elder"):
                        row_tag = ("role_coleader",)
                    elif role == "member":
                        row_tag = ("role_member",)
                    elif role == "under check":
                        row_tag = ("role_undercheck",)

                iid = tree.insert("", "end", values=vals, tags=row_tag)
                if active_jump_tag[0] and rec_norm == active_jump_tag[0]:
                    target_item_id = iid

            if target_item_id:
                tree.selection_set(target_item_id)
                tree.see(target_item_id)
                tree.after(40, lambda _i=target_item_id: _position_blue_line(_i) if tree.winfo_exists() else None)

        def reset_and_refresh():
            if confirm_msg_lbl.winfo_exists():
                confirm_msg_lbl.configure(text="")
            current_page.set(1)
            refresh_table()

        def _go_prev_page():
            if current_page.get() > 1:
                current_page.set(current_page.get() - 1)
                refresh_table()
                children = tree.get_children()
                if children:
                    tree.see(children[-1])

        def _go_next_page():
            if current_page.get() < total_pages.get():
                current_page.set(current_page.get() + 1)
                refresh_table()
                children = tree.get_children()
                if children:
                    tree.see(children[0])

        def _on_tree_wheel(event):
            if not tree.winfo_exists():
                return
            going_up = (getattr(event, "num", None) == 4) or (getattr(event, "delta", 0) > 0)
            going_down = (getattr(event, "num", None) == 5) or (getattr(event, "delta", 0) < 0)

            children = tree.get_children()
            if not children:
                return

            first_vis = tree.identify_row(2)
            last_vis = tree.identify_row(max(4, tree.winfo_height() - 6))

            if going_up and current_page.get() > 1 and (first_vis == children[0] or not first_vis):
                _go_prev_page()
                return "break"
            if going_down and current_page.get() < total_pages.get() and (last_vis == children[-1] or not last_vis):
                _go_next_page()
                return "break"
            tree.after(25, lambda: _position_blue_line(next(
                (i for i in tree.get_children() if "search_green_blue" in tree.item(i, "tags")),
                None
            )) if tree.winfo_exists() else None)

        def _on_page_bar_wheel(event):
            if getattr(event, "num", None) == 4 or getattr(event, "delta", 0) > 0:
                _go_prev_page()
                return "break"
            if getattr(event, "num", None) == 5 or getattr(event, "delta", 0) < 0:
                _go_next_page()
                return "break"

        for w_pg in (page_frame, btn_prev, lbl_page_info, btn_next):
            w_pg.bind("<MouseWheel>", _on_page_bar_wheel)
            w_pg.bind("<Button-4>", _on_page_bar_wheel)
            w_pg.bind("<Button-5>", _on_page_bar_wheel)

        tree.bind("<MouseWheel>", _on_tree_wheel)
        tree.bind("<Button-4>", _on_tree_wheel)
        tree.bind("<Button-5>", _on_tree_wheel)

        filter_entry.bind("<KeyRelease>", lambda e: reset_and_refresh())
        btn_prev.configure(command=_go_prev_page)
        btn_next.configure(command=_go_next_page)

        def get_selected_record():
            sel = tree.selection()
            if not sel:
                return None, None
            vals = tree.item(sel[0], "values")
            tbl = table_var.get()
            headers = TABLES[tbl]["headers"]
            return tbl, {headers[i]: vals[i] for i in range(min(len(headers), len(vals)))}

        def _open_selected_viewer():
            tbl, rec_dict = get_selected_record()
            if not rec_dict:
                return
            all_recs = self.query_table_records(
                ui_table=tbl,
                search_q=filter_var.get(),
                role_filter=role_filter_var.get(),
                status_filter=status_filter_var.get(),
                sort_ui_col=sort_column.get(),
                sort_desc=sort_reverse.get()
            )
            target_tag = normalize_tag_input(rec_dict.get("Tag ID", ""))
            start_idx = next(
                (i for i, item in enumerate(all_recs) if normalize_tag_input(item.get("Tag ID", "")) == target_tag),
                0
            )
            self.show_edit_record_window(
                tbl,
                rec_dict,
                on_record_saved,
                records_list=all_recs,
                current_index=start_idx,
                on_navigate=_highlight_tag_in_tree
            )

        def on_record_saved():
            refresh_table()
            if confirm_msg_lbl.winfo_exists():
                confirm_msg_lbl.configure(text="✓ Table updated in SQLite!")

        tree.bind("<Double-1>", lambda e: _open_selected_viewer())

        def shift_selected_record():
            tbl, record_dict = get_selected_record()
            if not record_dict:
                messagebox.showwarning("Select Warrior", "Please select a warrior from the table first!")
                return

            shift_win = ctk.CTkToplevel(win)
            shift_win.title("Shift Warrior")
            shift_win.geometry("330x185")
            shift_win.grab_set()

            tag_norm = normalize_tag_input(record_dict.get("Tag ID", ""))
            ctk.CTkLabel(
                shift_win, text=f"Shift '{tag_norm}' to Table:",
                font=ctk.CTkFont(size=12, weight="bold"), text_color=THEME["gold_accent"]
            ).pack(pady=(12, 4))

            choices = [t for t in TABLES.keys() if t != tbl]
            target_var = tk.StringVar(value=choices[0])
            cb_target = ctk.CTkComboBox(shift_win, values=choices, variable=target_var, width=220)
            cb_target.pack(pady=4)

            dup_lbl = ctk.CTkLabel(shift_win, text="", font=ctk.CTkFont(size=10, weight="bold"), text_color="#f59e0b")
            dup_lbl.pack(pady=(2, 0))

            def _update_dup_lbl(*_):
                if not dup_lbl.winfo_exists():
                    return
                if self._get_existing_in_table(target_var.get(), tag_norm):
                    dup_lbl.configure(text=f"⚠ '{tag_norm}' already exists in {target_var.get()}")
                else:
                    dup_lbl.configure(text="")

            target_var.trace_add("write", lambda *a: _update_dup_lbl())
            _update_dup_lbl()

            def confirm_shift():
                dest_table = target_var.get()
                shifted = self._execute_shift_with_duplicate_check(
                    shift_win, tbl, dest_table, tag_norm, dict(record_dict)
                )
                if not shifted:
                    return
                self.flash_royal_seal(self, f"⇄ {dest_table.upper()}")
                shift_win.destroy()
                refresh_table()
                if confirm_msg_lbl.winfo_exists():
                    confirm_msg_lbl.configure(text=f"✓ Shifted '{tag_norm}' -> {dest_table}!")

            btn_confirm = ctk.CTkButton(
                shift_win, text="⇄ Confirm Shift",
                fg_color=THEME["emerald_btn"], hover_color=THEME["emerald_hover"]
            )
            btn_confirm.configure(command=lambda: self.animated_click(btn_confirm, confirm_shift))
            btn_confirm.pack(pady=8)

        def delete_selected_record():
            tbl, record_dict = get_selected_record()
            if not record_dict:
                messagebox.showwarning("Select Warrior", "Please select a warrior from the table first!")
                return
            tag_norm = normalize_tag_input(record_dict.get("Tag ID", ""))
            name_str = record_dict.get("Name", "")
            if not messagebox.askyesno("Confirm Delete", f"Delete '{tag_norm}' ({name_str}) from '{tbl}'?"):
                return
            cfg = TABLES[tbl]
            with self._connect() as conn:
                cur = conn.cursor()
                cur.execute(f"DELETE FROM {cfg['sql_table']} WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?", (tag_norm,))
                still_present = False
                for _, t_cfg in TABLES.items():
                    cnt = cur.execute(
                        f"SELECT COUNT(*) FROM {t_cfg['sql_table']} WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?",
                        (tag_norm,)
                    ).fetchone()[0]
                    if cnt > 0:
                        still_present = True
                        break
                if not still_present:
                    cur.execute("DELETE FROM members WHERE UPPER(REPLACE(tag_id, ' ', '')) = ?", (tag_norm,))
            self.write_activity_log(
                log_type="DELETE",
                roster=tbl,
                tag_id=tag_norm,
                name=name_str,
                details=f"Deleted from {tbl}"
            )
            self.record_history_snapshot()
            self.flash_royal_seal(self, "🗑️ DELETED")
            refresh_table()
            if confirm_msg_lbl.winfo_exists():
                confirm_msg_lbl.configure(text=f"✓ Deleted '{tag_norm}' from {tbl}!")

        bottom_bar = ctk.CTkFrame(win, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=12, pady=(4, 10))

        btn_shift = ctk.CTkButton(
            bottom_bar, text="⇄ Shift Record", fg_color=THEME["purple_btn"],
            hover_color=THEME["purple_hover"], width=120
        )
        btn_shift.configure(command=lambda: self.animated_click(btn_shift, shift_selected_record))
        btn_shift.pack(side="left", padx=(0, 6))

        btn_del = ctk.CTkButton(
            bottom_bar, text="🗑️ Delete", fg_color=THEME["crimson_btn"],
            hover_color=THEME["crimson_hover"], width=100
        )
        btn_del.configure(command=lambda: self.animated_click(btn_del, delete_selected_record))
        btn_del.pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            bottom_bar, text="Close", fg_color=THEME["slate_btn"],
            command=lambda: self._unregister_and_close(win), width=100
        ).pack(side="left")

        ctk.CTkButton(
            bottom_bar, text="Refresh", fg_color=THEME["slate_btn"],
            width=110, command=refresh_table
        ).pack(side="right")

        confirm_msg_lbl = ctk.CTkLabel(bottom_bar, text="", text_color="#22c55e", font=ctk.CTkFont(size=12, weight="bold"))
        confirm_msg_lbl.pack(side="top", expand=True, pady=(2, 0))

        refresh_table(initial_jump=True)
        self._autosize_and_center(win, padding=(20, 20), min_size=(940, 530), center_on="screen")

    # ---------------- Monster Hunt Calendar + Instant Clock + Fast Member Picker ----------------
    def show_monster_hunt(self):
        win = ctk.CTkToplevel(self)
        win.title("Monster Hunt — Raid Calendar, Clock & Party Picker")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])

        today = datetime.date.today()
        selected_day_var = tk.IntVar(value=today.day)
        selected_month_var = tk.StringVar(value=f"{today.year:04d}-{today.month:02d}")

        ctk.CTkLabel(
            win, text=f"🐉 Monster Hunt — {calendar.month_name[today.month]} {today.year}",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(family="Georgia", size=15, weight="bold")
        ).pack(pady=(8, 2))

        body = ctk.CTkFrame(win, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=10, pady=4)

        left_col = ctk.CTkFrame(body, fg_color=THEME["panel_bg"], corner_radius=8, width=220)
        left_col.pack_propagate(False)
        left_col.pack(side="left", fill="y", padx=(0, 6))

        ctk.CTkLabel(
            left_col, text="📅 Hunt Calendar",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
        ).pack(pady=(6, 2))

        cal_grid = ctk.CTkFrame(left_col, fg_color="transparent")
        cal_grid.pack(fill="x", padx=6, pady=2)

        for idx, dname in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
            ctk.CTkLabel(cal_grid, text=dname, text_color="#a8a29e", font=ctk.CTkFont(size=9, weight="bold")).grid(row=0, column=idx, padx=1, pady=1)

        month_str = selected_month_var.get()
        month_cal = calendar.monthcalendar(today.year, today.month)
        days_with_hunts = self.load_monster_month_days_with_data(month_str)
        day_buttons: Dict[int, ctk.CTkButton] = {}

        def _paint_calendar():
            cur_d = selected_day_var.get()
            for d_num, btn in day_buttons.items():
                has_d = str(d_num) in days_with_hunts
                if d_num == cur_d:
                    btn.configure(fg_color=THEME["torch_glow"], text_color="#090807")
                elif has_d:
                    btn.configure(fg_color=THEME["emerald_btn"], text_color="#ffffff")
                elif d_num == today.day:
                    btn.configure(fg_color=THEME["blue_btn"], text_color="#ffffff")
                else:
                    btn.configure(fg_color=THEME["slate_btn"], text_color="#e7e5e4")

        for r_idx, week in enumerate(month_cal, start=1):
            for c_idx, day_num in enumerate(week):
                if day_num == 0:
                    ctk.CTkLabel(cal_grid, text="").grid(row=r_idx, column=c_idx, padx=1, pady=1)
                else:
                    btn = ctk.CTkButton(
                        cal_grid, text=str(day_num), width=27, height=23,
                        font=ctk.CTkFont(size=10, weight="bold"),
                        command=lambda d=day_num: _select_day(d)
                    )
                    btn.grid(row=r_idx, column=c_idx, padx=1, pady=1)
                    day_buttons[day_num] = btn

        ctk.CTkLabel(
            left_col, text="📊 Top Hunt Maps",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
        ).pack(pady=(8, 2))
        map_counts = {m: 0 for m in MAPS}
        try:
            with self._connect() as conn:
                for mr in conn.execute("SELECT TRIM(COALESCE(map, '')) AS m, COUNT(*) AS cnt FROM clan_table GROUP BY m"):
                    if mr["m"] in map_counts:
                        map_counts[mr["m"]] = int(mr["cnt"] or 0)
        except Exception:
            pass
        top_maps = [x for x in sorted(map_counts.items(), key=lambda i: i[1], reverse=True) if x[1] > 0][:3]
        for rank, (m_name, cnt) in enumerate(top_maps, 1):
            ctk.CTkLabel(
                left_col, text=f"#{rank} {m_name} ({cnt})",
                text_color="#4ade80", font=ctk.CTkFont(size=10, weight="bold")
            ).pack(anchor="w", padx=10, pady=1)

        right_col = ctk.CTkFrame(body, fg_color=THEME["panel_bg"], corner_radius=8)
        right_col.pack(side="right", fill="both", expand=True)

        sess_bar = ctk.CTkFrame(right_col, fg_color=THEME["card_bg"], corner_radius=6)
        sess_bar.pack(fill="x", padx=8, pady=(8, 4))

        day_title_lbl = ctk.CTkLabel(
            sess_bar, text="", text_color=THEME["gold_accent"],
            font=ctk.CTkFont(size=11, weight="bold")
        )
        day_title_lbl.pack(side="left", padx=(8, 6), pady=6)

        session_combo_var = tk.StringVar(value="New Session")
        session_combo = ctk.CTkComboBox(sess_bar, values=["New Session"], variable=session_combo_var, width=165, height=26)
        session_combo.pack(side="left", padx=4, pady=6)

        time_var = tk.StringVar(value="19:30")
        time_entry = ctk.CTkEntry(sess_bar, textvariable=time_var, width=66, height=26)
        time_entry.pack(side="left", padx=4, pady=6)

        map_var = tk.StringVar(value="Map 1")
        ctk.CTkComboBox(sess_bar, values=MAPS, variable=map_var, width=88, height=26).pack(side="left", padx=4, pady=6)

        server_var = tk.StringVar(value="ASIA")
        ctk.CTkComboBox(sess_bar, values=SERVERS, variable=server_var, width=72, height=26).pack(side="left", padx=4, pady=6)

        stage = ctk.CTkFrame(right_col, fg_color="transparent")
        stage.pack(fill="both", expand=True, padx=8, pady=4)

        clock_box = ctk.CTkFrame(stage, fg_color=THEME["card_bg"], corner_radius=8, width=176)
        clock_box.pack_propagate(False)
        clock_box.pack(side="left", fill="y", padx=(0, 6))

        ctk.CTkLabel(
            clock_box, text="🕰️ Raid Clock",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
        ).pack(pady=(6, 2))

        clock_canvas = tk.Canvas(clock_box, width=152, height=152, bg="#120f0d", highlightthickness=0)
        clock_canvas.pack(pady=2)

        ctk.CTkLabel(
            clock_box, textvariable=time_var,
            text_color=THEME["torch_glow"], font=ctk.CTkFont(family="Courier", size=14, weight="bold")
        ).pack(pady=2)

        ctk.CTkLabel(
            clock_box, text="Inner = Hour • Outer = Min\nClick or drag (instant)",
            text_color="#a8a29e", font=ctk.CTkFont(size=9)
        ).pack(pady=(2, 6))

        picker_box = ctk.CTkFrame(stage, fg_color=THEME["card_bg"], corner_radius=8)
        picker_box.pack(side="right", fill="both", expand=True)

        picker_hdr = ctk.CTkFrame(picker_box, fg_color="transparent")
        picker_hdr.pack(fill="x", padx=8, pady=(6, 4))

        ctk.CTkLabel(
            picker_hdr, text="⚔️ Add Joined Clan Members",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="left")

        att_count_lbl = ctk.CTkLabel(
            picker_hdr, text="Joined: 0",
            text_color="#4ade80", font=ctk.CTkFont(size=11, weight="bold")
        )
        att_count_lbl.pack(side="right")

        filter_row = ctk.CTkFrame(picker_box, fg_color="transparent")
        filter_row.pack(fill="x", padx=8, pady=(0, 4))

        search_var = tk.StringVar(value="")
        search_entry = ctk.CTkEntry(
            filter_row, textvariable=search_var, height=26,
            placeholder_text="Type name or tag, press Enter to add..."
        )
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        role_var = tk.StringVar(value="All Roles")
        role_cb = ctk.CTkComboBox(
            filter_row, values=["All Roles", "Leader", "Co-Leader", "Elder", "Member", "Under Check"],
            variable=role_var, width=112, height=26
        )
        role_cb.pack(side="right")

        cols_frame = ctk.CTkFrame(picker_box, fg_color="transparent")
        cols_frame.pack(fill="both", expand=True, padx=8, pady=(2, 8))

        avail_col = ctk.CTkFrame(cols_frame, fg_color="#120f0d", corner_radius=6)
        avail_col.pack(side="left", fill="both", expand=True)

        mid_col = ctk.CTkFrame(cols_frame, fg_color="transparent", width=76)
        mid_col.pack(side="left", fill="y", padx=4)

        joined_col = ctk.CTkFrame(cols_frame, fg_color="#120f0d", corner_radius=6)
        joined_col.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(avail_col, text="Clan Table", text_color="#fde68a", font=ctk.CTkFont(size=10, weight="bold")).pack(pady=(4, 2))
        avail_listbox = tk.Listbox(
            avail_col, bg="#0e0b09", fg="#e7e5e4", selectbackground="#7f1d1d",
            selectforeground="#fde68a", highlightthickness=0, bd=0, font=("Arial", 10), exportselection=False
        )
        avail_listbox.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        ctk.CTkLabel(joined_col, text="Joined Hunt", text_color="#4ade80", font=ctk.CTkFont(size=10, weight="bold")).pack(pady=(4, 2))
        joined_listbox = tk.Listbox(
            joined_col, bg="#0e0b09", fg="#4ade80", selectbackground="#14532d",
            selectforeground="#ffffff", highlightthickness=0, bd=0, font=("Arial", 10), exportselection=False
        )
        joined_listbox.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        clan_members = self.get_all_clan_members_brief()
        member_lookup = {m["tag_id"]: m for m in clan_members}
        attended_tags: List[str] = []
        avail_shown_tags: List[str] = []
        current_session_id: List[Optional[int]] = [None]
        day_sessions_cache: List[Dict] = []

        def _parse_hhmm(s: str) -> Tuple[int, int]:
            digits = re.sub(r"[^0-9]", "", s or "")
            if len(digits) >= 4:
                return min(23, max(0, int(digits[:2]))), min(59, max(0, int(digits[2:4])))
            if len(digits) == 3:
                return min(23, max(0, int(digits[:1]))), min(59, max(0, int(digits[1:3])))
            if len(digits) in (1, 2):
                return min(23, max(0, int(digits))), 0
            return 19, 30

        def _render_clock_now(hhmm_str: str):
            if not clock_canvas.winfo_exists():
                return
            hh, mm = _parse_hhmm(hhmm_str)
            hr_deg = -90.0 + ((hh % 12) + mm / 60.0) * 30.0
            min_deg = -90.0 + (mm / 60.0) * 360.0

            clock_canvas.delete("all")
            cx, cy, r = 76, 76, 60
            clock_canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#1b1613", outline=THEME["gold_accent"], width=2)
            clock_canvas.create_oval(cx - 35, cy - 35, cx + 35, cy + 35, outline="#382b1d", width=1, dash=(2, 2))

            for h_mark in range(0, 24, 3):
                ang = math.radians(-90.0 + h_mark * (360.0 / 24.0))
                tx = cx + (r - 12) * math.cos(ang)
                ty = cy + (r - 12) * math.sin(ang)
                clock_canvas.create_text(tx, ty, text=f"{h_mark:02d}", fill="#d6d3d1", font=("Arial", 7, "bold"))

            m_rad = math.radians(min_deg)
            mx = cx + (r - 17) * math.cos(m_rad)
            my = cy + (r - 17) * math.sin(m_rad)
            clock_canvas.create_line(cx, cy, mx, my, fill="#38bdf8", width=2.5)

            h_rad = math.radians(hr_deg)
            hx = cx + (r - 31) * math.cos(h_rad)
            hy = cy + (r - 31) * math.sin(h_rad)
            clock_canvas.create_line(cx, cy, hx, hy, fill=THEME["gold_accent"], width=4)

            clock_canvas.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=THEME["torch_glow"], outline="")

        def _on_clock_dial_click(event):
            cx, cy = 76, 76
            dx, dy = event.x - cx, event.y - cy
            dist = math.hypot(dx, dy)
            if dist < 6:
                return
            deg = (math.degrees(math.atan2(dy, dx)) + 90.0) % 360.0
            hh, mm = _parse_hhmm(time_var.get())
            if dist < 35:
                hh = int(round(deg / (360.0 / 24.0))) % 24
            else:
                mm = int(round(deg / 6.0)) % 60
            new_t = f"{hh:02d}:{mm:02d}"
            time_var.set(new_t)
            _render_clock_now(new_t)

        clock_canvas.bind("<Button-1>", _on_clock_dial_click)
        clock_canvas.bind("<B1-Motion>", _on_clock_dial_click)
        time_entry.bind("<KeyRelease>", lambda e: _render_clock_now(time_var.get()))

        def _refresh_lists(*_):
            if not avail_listbox.winfo_exists() or not joined_listbox.winfo_exists():
                return
            q = search_var.get().strip().lower()
            rf = role_var.get()
            att_set = set(attended_tags)

            avail_listbox.delete(0, "end")
            avail_shown_tags.clear()
            for m in clan_members:
                if m["tag_id"] in att_set:
                    continue
                if rf != "All Roles" and m["role"].strip().lower() != rf.lower():
                    continue
                if q and (q not in m["label"].lower() and q not in m["tag_id"].lower()):
                    continue
                role_tag = f" [{m['role']}]" if m["role"] else ""
                avail_listbox.insert("end", f"{m['label']}{role_tag}")
                avail_shown_tags.append(m["tag_id"])

            joined_listbox.delete(0, "end")
            for tid in attended_tags:
                info = member_lookup.get(tid, {"label": tid, "tag_id": tid})
                joined_listbox.insert("end", f"✓ {info['label']}")

            att_count_lbl.configure(text=f"Joined: {len(attended_tags)}")

        def _add_selected_avail(event=None):
            sel = avail_listbox.curselection()
            if sel:
                idx = sel[0]
                if 0 <= idx < len(avail_shown_tags):
                    tid = avail_shown_tags[idx]
                    if tid not in attended_tags:
                        attended_tags.append(tid)
                    _refresh_lists()
                    return
            if avail_shown_tags:
                tid = avail_shown_tags[0]
                if tid not in attended_tags:
                    attended_tags.append(tid)
                search_var.set("")
                _refresh_lists()

        def _remove_selected_joined(event=None):
            sel = joined_listbox.curselection()
            if not sel:
                return
            idx = sel[0]
            if 0 <= idx < len(attended_tags):
                attended_tags.pop(idx)
                _refresh_lists()

        def _clear_joined():
            attended_tags.clear()
            _refresh_lists()

        ctk.CTkButton(
            mid_col, text="Add ▶", width=66, height=28,
            fg_color=THEME["emerald_btn"], hover_color=THEME["emerald_hover"],
            command=_add_selected_avail
        ).pack(pady=(28, 6))

        ctk.CTkButton(
            mid_col, text="◀ Rem", width=66, height=28,
            fg_color=THEME["crimson_btn"], hover_color=THEME["crimson_hover"],
            command=_remove_selected_joined
        ).pack(pady=6)

        ctk.CTkButton(
            mid_col, text="Clear", width=66, height=26,
            fg_color=THEME["slate_btn"], hover_color=THEME["slate_hover"],
            command=_clear_joined
        ).pack(pady=(16, 4))

        search_var.trace_add("write", _refresh_lists)
        role_cb.configure(command=lambda _v: _refresh_lists())
        search_entry.bind("<Return>", _add_selected_avail)
        avail_listbox.bind("<Double-1>", _add_selected_avail)
        joined_listbox.bind("<Double-1>", _remove_selected_joined)

        def _load_session_into_ui(choice: str):
            for s in day_sessions_cache:
                lbl = f"Session {s['id']} ({s['time']} • {s['map']})"
                if lbl == choice:
                    current_session_id[0] = s["id"]
                    time_var.set(s["time"])
                    map_var.set(s["map"] if s["map"] in MAPS else "Map 1")
                    server_var.set(s["server"] if s["server"] in SERVERS else "ASIA")
                    attended_tags.clear()
                    attended_tags.extend(s["attendees"])
                    _render_clock_now(s["time"])
                    _refresh_lists()
                    return
            current_session_id[0] = None
            attended_tags.clear()
            _render_clock_now(time_var.get())
            _refresh_lists()

        session_combo.configure(command=_load_session_into_ui)

        def _select_day(d_num: int):
            selected_day_var.set(d_num)
            day_title_lbl.configure(text=f"Day {d_num:02d}")
            _paint_calendar()
            sess_list = self.load_monster_day_sessions(month_str, d_num)
            day_sessions_cache.clear()
            day_sessions_cache.extend(sess_list)

            labels = ["New Session"] + [f"Session {s['id']} ({s['time']} • {s['map']})" for s in sess_list]
            session_combo.configure(values=labels)
            if sess_list:
                first_lbl = labels[1]
                session_combo_var.set(first_lbl)
                _load_session_into_ui(first_lbl)
            else:
                session_combo_var.set("New Session")
                current_session_id[0] = None
                attended_tags.clear()
                _render_clock_now(time_var.get())
                _refresh_lists()

        bot_bar = ctk.CTkFrame(right_col, fg_color="transparent")
        bot_bar.pack(fill="x", padx=8, pady=(0, 8))

        def _save_current_session():
            d_num = selected_day_var.get()
            saved_id = self.save_monster_session(
                month_str=month_str,
                day_num=d_num,
                payload={
                    "time": time_var.get().strip(),
                    "map": map_var.get(),
                    "server": server_var.get(),
                    "done": True,
                    "note": f"Session ({len(attended_tags)} joined)",
                    "proof": "",
                    "attendees": list(attended_tags),
                },
                session_id=current_session_id[0]
            )
            current_session_id[0] = saved_id
            days_with_hunts.add(str(d_num))
            _paint_calendar()
            self.flash_royal_seal(self, "🐉 RAID SAVED")
            sess_list = self.load_monster_day_sessions(month_str, d_num)
            day_sessions_cache.clear()
            day_sessions_cache.extend(sess_list)
            labels = ["New Session"] + [f"Session {s['id']} ({s['time']} • {s['map']})" for s in sess_list]
            session_combo.configure(values=labels)
            session_combo_var.set(f"Session {saved_id} ({time_var.get().strip()} • {map_var.get()})")

        def _delete_current_session():
            sid = current_session_id[0]
            if sid is None:
                messagebox.showinfo("No Saved Session", "Select a saved session from the dropdown to delete.", parent=win)
                return
            d_num = selected_day_var.get()
            if not messagebox.askyesno("Delete Raid Session", f"Delete Session {sid} on Day {d_num:02d}?", parent=win):
                return
            self.delete_monster_session(sid, month_str=month_str, day_num=d_num, time_str=time_var.get().strip())
            current_session_id[0] = None
            attended_tags.clear()
            remaining = self.load_monster_day_sessions(month_str, d_num)
            if not remaining:
                days_with_hunts.discard(str(d_num))
            _paint_calendar()
            self.flash_royal_seal(self, "🗑️ HUNT DELETED")
            _select_day(d_num)

        btn_save_sess = ctk.CTkButton(
            bot_bar, text="💾 Save Raid Session", fg_color=THEME["emerald_btn"],
            hover_color=THEME["emerald_hover"], height=32
        )
        btn_save_sess.configure(command=lambda: self.animated_click(btn_save_sess, _save_current_session))
        btn_save_sess.pack(side="left", padx=(0, 8))

        btn_del_sess = ctk.CTkButton(
            bot_bar, text="🗑️ Delete Session", fg_color=THEME["crimson_btn"],
            hover_color=THEME["crimson_hover"], height=32
        )
        btn_del_sess.configure(command=lambda: self.animated_click(btn_del_sess, _delete_current_session))
        btn_del_sess.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            bot_bar, text="Close", fg_color=THEME["slate_btn"], height=32,
            command=lambda: self._unregister_and_close(win)
        ).pack(side="right")

        _select_day(today.day)
        self.after(50, lambda: (_render_clock_now(time_var.get()), _refresh_lists()) if win.winfo_exists() else None)
        win.bind("<Escape>", lambda event: self._unregister_and_close(win))
        self._autosize_and_center(win, padding=(20, 20), min_size=(940, 590), center_on="screen")

    # ---------------- Filterable Activity Logs Popup ----------------
    def show_activity_logs_window(self, parent_win=None):
        win = ctk.CTkToplevel(parent_win or self)
        win.title("Activity Logs — All Edits, Shifts & Deletes")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])

        ctk.CTkLabel(
            win, text="📜 Citadel Activity Logs (clan_logs.db)",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(family="Georgia", size=14, weight="bold")
        ).pack(pady=(10, 4))

        ctrl_row = ctk.CTkFrame(win, fg_color="transparent")
        ctrl_row.pack(fill="x", padx=12, pady=4)

        type_var = tk.StringVar(value="All Types")
        type_cb = ctk.CTkComboBox(
            ctrl_row,
            values=["All Types", "ADD", "EDIT", "SHIFT", "DELETE", "HUNT", "BOUNTY"],
            variable=type_var,
            width=140
        )
        type_cb.pack(side="left", padx=(0, 8))

        search_var = tk.StringVar(value="")
        search_entry = ctk.CTkEntry(
            ctrl_row, textvariable=search_var, width=260,
            placeholder_text="Filter by Tag ID, Name or Details..."
        )
        search_entry.pack(side="left", padx=(0, 8))

        count_lbl = ctk.CTkLabel(
            ctrl_row, text="0 logs", text_color="#a8a29e",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        count_lbl.pack(side="right")

        cols = ("Time", "Type", "Table", "Tag ID", "Name", "Details")
        tree = ttk.Treeview(win, columns=cols, show="headings", style="Custom.Treeview")
        tree.pack(fill="both", expand=True, padx=12, pady=6)
        self.attach_shield_slashing(tree)

        widths = {"Time": 145, "Type": 80, "Table": 135, "Tag ID": 95, "Name": 130, "Details": 320}
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=widths.get(c, 120), anchor="w")

        tree.tag_configure("log_add", foreground="#4ade80")
        tree.tag_configure("log_edit", foreground="#fde68a")
        tree.tag_configure("log_shift", foreground="#93c5fd")
        tree.tag_configure("log_delete", foreground="#f87171")
        tree.tag_configure("log_hunt", foreground="#c084fc")
        tree.tag_configure("log_bounty", foreground="#38bdf8")

        def refresh_logs(*_):
            if not tree.winfo_exists():
                return
            for item in tree.get_children():
                tree.delete(item)

            ltype = type_var.get()
            q = search_var.get().strip().lower()
            where_parts: List[str] = []
            params: List[object] = []

            if ltype != "All Types":
                where_parts.append("log_type = ?")
                params.append(ltype)

            if q:
                like_q = f"%{q}%"
                where_parts.append(
                    "(LOWER(COALESCE(tag_id, '')) LIKE ? OR LOWER(COALESCE(name, '')) LIKE ? OR LOWER(COALESCE(details, '')) LIKE ? OR LOWER(COALESCE(roster, '')) LIKE ?)"
                )
                params.extend([like_q, like_q, like_q, like_q])

            where_sql = (" WHERE " + " AND ".join(where_parts)) if where_parts else ""

            try:
                with self._connect_logs() as conn:
                    rows = conn.execute(
                        f"""
                        SELECT timestamp, log_type, COALESCE(roster, '') AS roster,
                               COALESCE(tag_id, '') AS tag_id, COALESCE(name, '') AS name,
                               COALESCE(details, '') AS details
                        FROM activity_log
                        {where_sql}
                        ORDER BY id DESC
                        LIMIT 400
                        """,
                        params
                    ).fetchall()
            except Exception:
                rows = []

            for r in rows:
                t_val = (r["log_type"] or "").upper()
                tag_style = {
                    "ADD": ("log_add",),
                    "EDIT": ("log_edit",),
                    "SHIFT": ("log_shift",),
                    "DELETE": ("log_delete",),
                    "HUNT": ("log_hunt",),
                    "BOUNTY": ("log_bounty",),
                }.get(t_val, ())
                tree.insert(
                    "", "end",
                    values=(r["timestamp"], t_val, r["roster"], r["tag_id"], r["name"], r["details"]),
                    tags=tag_style
                )

            count_lbl.configure(text=f"{len(rows)} log(s)")

        type_cb.configure(command=lambda _v: refresh_logs())
        search_var.trace_add("write", refresh_logs)

        bot_bar = ctk.CTkFrame(win, fg_color="transparent")
        bot_bar.pack(fill="x", padx=12, pady=(0, 10))

        ctk.CTkButton(
            bot_bar, text="🔄 Refresh", fg_color=THEME["slate_btn"],
            hover_color=THEME["slate_hover"], width=100, command=refresh_logs
        ).pack(side="left")

        ctk.CTkButton(
            bot_bar, text="Close", fg_color=THEME["slate_btn"],
            command=lambda: self._unregister_and_close(win)
        ).pack(side="right")

        refresh_logs()
        win.bind("<Escape>", lambda event: self._unregister_and_close(win))
        self._autosize_and_center(win, padding=(20, 20), min_size=(940, 480), center_on="screen")

    # ---------------- Last 10 Days Per-Table Entries Graph Window ----------------
    def show_last_10_days_graph_window(self, parent_win=None):
        win = ctk.CTkToplevel(parent_win or self)
        win.title(f"{self.get_clan_name()} — Last 10 Days Table Entries")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])

        ctk.CTkLabel(
            win,
            text="📊 Entries in Each Table Per Day (Last 10 Days)",
            text_color=THEME["gold_accent"],
            font=ctk.CTkFont(family="Georgia", size=14, weight="bold")
        ).pack(pady=(10, 4))

        daily_data = self.get_last_10_days_table_entries()
        graph_widget = Last10DaysTableEntriesGraph(win, daily_series=daily_data, height=280)
        graph_widget.pack(fill="both", expand=True, padx=12, pady=6)

        bot_bar = ctk.CTkFrame(win, fg_color="transparent")
        bot_bar.pack(fill="x", padx=12, pady=(2, 10))

        def _refresh_graph():
            graph_widget.daily_series = self.get_last_10_days_table_entries()
            graph_widget.redraw()

        ctk.CTkButton(
            bot_bar, text="🔄 Refresh", fg_color=THEME["slate_btn"], width=100, command=_refresh_graph
        ).pack(side="left")

        ctk.CTkButton(
            bot_bar, text="Close", fg_color=THEME["slate_btn"],
            command=lambda: self._unregister_and_close(win)
        ).pack(side="right")

        win.bind("<Escape>", lambda event: self._unregister_and_close(win))
        self._autosize_and_center(win, padding=(20, 20), min_size=(860, 440), center_on="screen")

    # ---------------- Settings ----------------
    def show_settings(self):
        self.record_history_snapshot()
        win = ctk.CTkToplevel(self)
        win.title("Settings — Clan Identity, Main UI Colors, Graph & Backup")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])

        ctk.CTkLabel(
            win, text="🏰 Citadel Settings",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(family="Georgia", size=14, weight="bold")
        ).pack(pady=(10, 4))

        counts = self.get_table_counts()
        grand_total = sum(counts.values())

        totals_bar = ctk.CTkFrame(
            win, fg_color=THEME["panel_bg"], corner_radius=8,
            border_width=1, border_color=THEME["gold_accent"]
        )
        totals_bar.pack(fill="x", padx=12, pady=(0, 6))

        summary_items = [
            ("⚖️ Total (All)", str(grand_total), THEME["gold_accent"]),
            ("🟢 Clan", str(counts.get("Clan", 0)), "#22c55e"),
            ("🔵 Other Clan", str(counts.get("Other Clan", 0)), "#3b82f6"),
            ("🔴 Removed", str(counts.get("Removed", 0)), "#ef4444"),
            ("⚫ Blacklisted", str(counts.get("Blacklisted", 0)), "#e7e5e4"),
            ("📜 Left", str(counts.get("Left", 0)), "#c084fc"),
        ]

        for idx, (lbl, val, col) in enumerate(summary_items):
            box = ctk.CTkFrame(totals_bar, fg_color=THEME["card_bg"], corner_radius=6)
            box.grid(row=0, column=idx, padx=4, pady=6, sticky="ew")
            totals_bar.grid_columnconfigure(idx, weight=1)
            ctk.CTkLabel(box, text=lbl, font=ctk.CTkFont(size=9, weight="bold"), text_color=col).pack(pady=(4, 0))
            ctk.CTkLabel(box, text=val, font=ctk.CTkFont(size=12, weight="bold"), text_color="#ffffff").pack(pady=(0, 4))

        custom_box = ctk.CTkFrame(
            win, fg_color=THEME["panel_bg"], corner_radius=8,
            border_width=1, border_color="#382b1d"
        )
        custom_box.pack(fill="x", padx=12, pady=4)

        cur_colors = self.get_main_ui_colors()
        clan_name_var = tk.StringVar(value=self.get_clan_name())
        clan_quote_var = tk.StringVar(value=self.get_clan_quote())
        name_color_var = tk.StringVar(value=cur_colors["clan_name_color"])
        quote_color_var = tk.StringVar(value=cur_colors["clan_quote_color"])
        panel_bg_var = tk.StringVar(value=cur_colors["main_panel_bg"])
        panel_border_var = tk.StringVar(value=cur_colors["main_panel_border"])

        def _pick_color(target_var: tk.StringVar, swatch_btn: ctk.CTkButton, title_txt: str):
            picked = colorchooser.askcolor(color=target_var.get(), title=title_txt, parent=win)
            if picked and picked[1]:
                hex_val = picked[1]
                target_var.set(hex_val)
                swatch_btn.configure(fg_color=hex_val)

        r1 = ctk.CTkFrame(custom_box, fg_color="transparent")
        r1.pack(fill="x", padx=10, pady=(8, 4))
        ctk.CTkLabel(
            r1, text="Clan Name:", width=115, anchor="w",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="left")
        ctk.CTkEntry(r1, textvariable=clan_name_var, width=260, height=28).pack(side="left", padx=(0, 8))
        name_swatch = ctk.CTkButton(
            r1, text="🎨 Name Color", width=115, height=28,
            fg_color=name_color_var.get(), text_color="#ffffff"
        )
        name_swatch.configure(command=lambda: _pick_color(name_color_var, name_swatch, "Pick Clan Name Color"))
        name_swatch.pack(side="left", padx=(0, 6))
        ctk.CTkLabel(r1, textvariable=name_color_var, width=75, text_color="#d6d3d1", font=ctk.CTkFont(size=10)).pack(side="left")

        r2 = ctk.CTkFrame(custom_box, fg_color="transparent")
        r2.pack(fill="x", padx=10, pady=4)
        ctk.CTkLabel(
            r2, text="Clan Quote:", width=115, anchor="w",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="left")
        ctk.CTkEntry(r2, textvariable=clan_quote_var, width=260, height=28).pack(side="left", padx=(0, 8))
        quote_swatch = ctk.CTkButton(
            r2, text="🎨 Quote Color", width=115, height=28,
            fg_color=quote_color_var.get(), text_color="#111111"
        )
        quote_swatch.configure(command=lambda: _pick_color(quote_color_var, quote_swatch, "Pick Clan Quote Color"))
        quote_swatch.pack(side="left", padx=(0, 6))
        ctk.CTkLabel(r2, textvariable=quote_color_var, width=75, text_color="#d6d3d1", font=ctk.CTkFont(size=10)).pack(side="left")

        r3 = ctk.CTkFrame(custom_box, fg_color="transparent")
        r3.pack(fill="x", padx=10, pady=(4, 8))
        ctk.CTkLabel(
            r3, text="Main Screen UI:", width=115, anchor="w",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="left")

        bg_swatch = ctk.CTkButton(
            r3, text="🎨 Screen BG", width=110, height=28,
            fg_color=panel_bg_var.get(), text_color="#ffffff"
        )
        bg_swatch.configure(command=lambda: _pick_color(panel_bg_var, bg_swatch, "Pick Main Screen Background Color"))
        bg_swatch.pack(side="left", padx=(0, 6))

        border_swatch = ctk.CTkButton(
            r3, text="🎨 Border", width=95, height=28,
            fg_color=panel_border_var.get(), text_color="#111111"
        )
        border_swatch.configure(command=lambda: _pick_color(panel_border_var, border_swatch, "Pick Main Screen Border Color"))
        border_swatch.pack(side="left", padx=(0, 8))

        def _apply_identity_and_colors():
            self.set_clan_name(clan_name_var.get())
            self.set_clan_quote(clan_quote_var.get())
            self.set_main_ui_colors(
                clan_name_color=name_color_var.get(),
                clan_quote_color=quote_color_var.get(),
                main_panel_bg=panel_bg_var.get(),
                main_panel_border=panel_border_var.get(),
            )
            self.flash_royal_seal(self, "✨ MAIN UI UPDATED")

        def _reset_defaults():
            clan_name_var.set("DESI CLAN")
            clan_quote_var.set(CLAN_TAGLINE)
            name_color_var.set(THEME["gold_accent"])
            quote_color_var.set("#fde68a")
            panel_bg_var.set(THEME["panel_bg"])
            panel_border_var.set(THEME["gold_accent"])
            name_swatch.configure(fg_color=name_color_var.get())
            quote_swatch.configure(fg_color=quote_color_var.get())
            bg_swatch.configure(fg_color=panel_bg_var.get())
            border_swatch.configure(fg_color=panel_border_var.get())
            _apply_identity_and_colors()

        ctk.CTkButton(
            r3, text="✓ Apply Main UI", width=115, height=28,
            fg_color=THEME["emerald_btn"], hover_color=THEME["emerald_hover"],
            command=_apply_identity_and_colors
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            r3, text="Reset", width=65, height=28,
            fg_color=THEME["slate_btn"], hover_color=THEME["slate_hover"],
            command=_reset_defaults
        ).pack(side="left")

        def _choose_clan_icon():
            chosen = filedialog.askopenfilename(
                parent=win,
                title="Select Transparent Clan Icon",
                filetypes=[("Image Files", "*.png *.gif *.jpg *.jpeg *.webp"), ("All Files", "*.*")]
            )
            if chosen:
                self.set_clan_icon_path(chosen)
                self.refresh_clan_icon_display()
                self.flash_royal_seal(self, "🖼️ ICON SET")

        def _export_snapshot_csv():
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = os.path.join(DATA_DIR, f"clan_roster_snapshot_{stamp}.csv")
            snap_data = self.get_all_rosters_snapshot()
            all_cols = ["Table"] + [c for c in ["Medals", "Tag ID", "Name", "State", "Map", "Role", "Status", "Discord ID", "Clan", "Reason", "Note", "Tags", "Proof", "Date"]]
            try:
                with open(out_path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=all_cols)
                    writer.writeheader()
                    for tbl_name, rows in snap_data.items():
                        for r in rows:
                            row_out = {"Table": tbl_name}
                            for col in all_cols[1:]:
                                row_out[col] = r.get(col, "")
                            writer.writerow(row_out)
                self.flash_royal_seal(self, "📄 CSV EXPORTED")
                messagebox.showinfo("CSV Exported", f"Saved roster snapshot to:\n{out_path}", parent=win)
            except Exception as e:
                messagebox.showerror("CSV Export Error", f"Failed to export CSV:\n{e}", parent=win)

        def _export_snapshot_json():
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = os.path.join(DATA_DIR, f"clan_roster_snapshot_{stamp}.json")
            payload = {
                "exported_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "clan_name": self.get_clan_name(),
                "clan_quote": self.get_clan_quote(),
                "counts": self.get_table_counts(),
                "tables": self.get_all_rosters_snapshot(),
            }
            try:
                with open(out_path, "w", encoding="utf-8") as f:
                    json.dump(payload, f, indent=2, ensure_ascii=False)
                self.flash_royal_seal(self, "🧾 JSON EXPORTED")
                messagebox.showinfo("JSON Exported", f"Saved roster snapshot to:\n{out_path}", parent=win)
            except Exception as e:
                messagebox.showerror("JSON Export Error", f"Failed to export JSON:\n{e}", parent=win)

        def _make_backup():
            if not os.path.exists(self.db_path):
                messagebox.showwarning("Backup", "Database file not found yet.")
                return
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            b_name = os.path.join(DATA_DIR, f"{os.path.splitext(os.path.basename(self.db_path))[0]}_backup_{stamp}.db")
            try:
                with self._connect() as src, sqlite3.connect(b_name) as dst:
                    src.backup(dst)
                self.flash_royal_seal(self, "💾 BACKUP OK")
                messagebox.showinfo("Backup Saved", f"Saved snapshot to:\n{b_name}")
            except Exception as e:
                messagebox.showerror("Backup Error", f"Failed to back up database: {e}")

        bot_btns = ctk.CTkFrame(win, fg_color="transparent")
        bot_btns.pack(fill="x", padx=12, pady=(8, 10))

        btn_graph = ctk.CTkButton(
            bot_btns, text="📊 10-Day Graph", fg_color="#78350f",
            hover_color="#92400e", text_color="#fde68a",
            border_width=1, border_color=THEME["gold_accent"], width=122
        )
        btn_graph.configure(command=lambda: self.animated_click(btn_graph, lambda: self.show_last_10_days_graph_window(win)))
        btn_graph.pack(side="left", padx=(0, 5))

        btn_logs = ctk.CTkButton(
            bot_btns, text="📜 Log", fg_color=THEME["purple_btn"],
            hover_color=THEME["purple_hover"], width=76
        )
        btn_logs.configure(command=lambda: self.animated_click(btn_logs, lambda: self.show_activity_logs_window(win)))
        btn_logs.pack(side="left", padx=(0, 5))

        btn_icon = ctk.CTkButton(
            bot_btns, text="🖼️ Icon", fg_color=THEME["blue_btn"],
            hover_color=THEME["blue_hover"], width=80
        )
        btn_icon.configure(command=lambda: self.animated_click(btn_icon, _choose_clan_icon))
        btn_icon.pack(side="left", padx=(0, 5))

        btn_csv = ctk.CTkButton(
            bot_btns, text="📄 CSV", fg_color=THEME["slate_btn"],
            hover_color=THEME["slate_hover"], width=72
        )
        btn_csv.configure(command=lambda: self.animated_click(btn_csv, _export_snapshot_csv))
        btn_csv.pack(side="left", padx=(0, 5))

        btn_json = ctk.CTkButton(
            bot_btns, text="🧾 JSON", fg_color=THEME["slate_btn"],
            hover_color=THEME["slate_hover"], width=78
        )
        btn_json.configure(command=lambda: self.animated_click(btn_json, _export_snapshot_json))
        btn_json.pack(side="left", padx=(0, 5))

        btn_bak = ctk.CTkButton(
            bot_btns, text="💾 Backup", fg_color=THEME["emerald_btn"],
            hover_color=THEME["emerald_hover"], width=95
        )
        btn_bak.configure(command=lambda: self.animated_click(btn_bak, _make_backup))
        btn_bak.pack(side="left", padx=(0, 5))

        ctk.CTkButton(
            bot_btns, text="Close", fg_color=THEME["slate_btn"], width=80,
            command=lambda: self._unregister_and_close(win)
        ).pack(side="right")

        win.bind("<Escape>", lambda event: self._unregister_and_close(win))
        self._autosize_and_center(win, padding=(20, 20), min_size=(840, 420), center_on="screen")

    # ---------------- Search ----------------
    def show_search(self, event=None):
        win = ctk.CTkToplevel(self)
        win.title("Realm Search — SQLite Lookup")
        win.grab_set()
        self._register_popup(win)
        win.configure(fg_color=THEME["bg_dark"])

        ctk.CTkLabel(
            win, text="🔍 Realm Search (SQLite)",
            text_color=THEME["gold_accent"], font=ctk.CTkFont(family="Georgia", size=14, weight="bold")
        ).pack(pady=(10, 4))

        q_var = tk.StringVar(value="")
        entry = ctk.CTkEntry(win, textvariable=q_var, width=420, height=34, placeholder_text="Search Tag ID, Name, Discord, Role, Map, Note...")
        entry.pack(pady=6)
        entry.focus_set()

        cols = ("Table", "Medals", "Tag ID", "Name", "Role", "Discord ID", "Note")
        tree = ttk.Treeview(win, columns=cols, show="headings", style="Custom.Treeview")
        tree.pack(fill="both", expand=True, padx=12, pady=6)
        self.attach_shield_slashing(tree)

        widths = {"Table": 100, "Medals": 90, "Tag ID": 95, "Name": 130, "Role": 95, "Discord ID": 120, "Note": 230}
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=widths.get(c, 110), anchor="center" if c == "Medals" else "w")

        row_meta: Dict[str, Tuple[str, Dict[str, str]]] = {}

        def do_search(*_):
            if not tree.winfo_exists():
                return
            for i in tree.get_children():
                tree.delete(i)
            row_meta.clear()

            q = q_var.get().strip().lower()
            like_q = f"%{q}%"
            shown = 0

            with self._connect() as conn:
                for ui_tbl, cfg in TABLES.items():
                    if shown >= MAX_SEARCH_DISPLAY:
                        break
                    db_cols = cfg["db_cols"]
                    cols_sql = ", ".join(db_cols)
                    if q:
                        conds = [f"LOWER(COALESCE({c}, '')) LIKE ?" for c in db_cols]
                        params = [like_q] * len(db_cols) + [MAX_SEARCH_DISPLAY - shown]
                        rows = conn.execute(
                            f"SELECT {cols_sql} FROM {cfg['sql_table']} WHERE ({' OR '.join(conds)}) LIMIT ?",
                            params
                        ).fetchall()
                    else:
                        rows = conn.execute(
                            f"SELECT {cols_sql} FROM {cfg['sql_table']} LIMIT ?",
                            (MAX_SEARCH_DISPLAY - shown,)
                        ).fetchall()

                    for r in rows:
                        rec = self._row_to_ui_dict(r, db_cols)
                        iid = tree.insert(
                            "", "end",
                            values=(
                                ui_tbl,
                                rec.get("Medals", ""),
                                rec.get("Tag ID", ""),
                                rec.get("Name", ""),
                                rec.get("Role", ""),
                                rec.get("Discord ID", ""),
                                rec.get("Note", ""),
                            )
                        )
                        row_meta[iid] = (ui_tbl, rec)
                        shown += 1
                        if shown >= MAX_SEARCH_DISPLAY:
                            break

        def schedule_search(*_):
            if self._search_after_id:
                try:
                    self.after_cancel(self._search_after_id)
                except Exception:
                    pass
            self._search_after_id = self.after(110, do_search)

        q_var.trace_add("write", schedule_search)
        entry.bind("<Return>", lambda e: do_search())

        def on_double_click(event):
            sel = tree.selection()
            if not sel:
                return
            meta = row_meta.get(sel[0])
            if not meta:
                return
            ui_tbl, rec = meta
            self.show_edit_record_window(ui_tbl, rec, do_search)

        def go_to_table():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select Result", "Select a search result first.", parent=win)
                return
            meta = row_meta.get(sel[0])
            if not meta:
                return
            ui_tbl, rec = meta
            target_tag = normalize_tag_input(rec.get("Tag ID", ""))
            self._unregister_and_close(win)
            self.show_view_window(initial_table=ui_tbl, highlight_tag=target_tag)

        tree.bind("<Double-1>", on_double_click)

        btn_row = ctk.CTkFrame(win, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(0, 10))
        ctk.CTkButton(btn_row, text="📍 Go to Table", fg_color=THEME["emerald_btn"], command=go_to_table).pack(side="left", padx=(0, 8))
        ctk.CTkButton(btn_row, text="Close", fg_color=THEME["slate_btn"], command=lambda: self._unregister_and_close(win)).pack(side="right")

        do_search()
        win.bind("<Escape>", lambda e: self._unregister_and_close(win))
        self._autosize_and_center(win, padding=(20, 20), min_size=(920, 480), center_on="screen")

    # ---------------- Window Lifecycle & Centering ----------------
    def _register_popup(self, win):
        self._open_popups.add(win)
        win.protocol("WM_DELETE_WINDOW", lambda w=win: self._unregister_and_close(w))

    def _unregister_and_close(self, win):
        try:
            self._open_popups.discard(win)
            if win.winfo_exists():
                win.destroy()
        except Exception:
            pass

    def _autosize_and_center(
        self,
        win,
        padding=(20, 20),
        min_size=(400, 240),
        max_fraction=(0.94, 0.90),
        center_on="screen"
    ):
        win.update_idletasks()
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        req_w = win.winfo_reqwidth() + padding[0]
        req_h = win.winfo_reqheight() + padding[1]
        min_w, min_h = min_size
        max_w, max_h = int(sw * max_fraction[0]), int(sh * max_fraction[1])
        w = max(min_w, min(req_w, max_w))
        h = max(min_h, min(req_h, max_h))
        x = (sw - w) // 2
        y = (sh - h) // 2
        win.geometry(f"{w}x{h}+{x}+{y}")

    def on_close(self):
        try:
            for w in list(self._open_popups):
                if w.winfo_exists():
                    w.destroy()
            self._open_popups.clear()
        except Exception:
            pass
        try:
            self.destroy()
        except Exception:
            pass


if __name__ == "__main__":
    app = DesiClanManagerSQLite()
    app.mainloop()
