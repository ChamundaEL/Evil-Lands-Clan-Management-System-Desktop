Hi everyone 👋  
I built **Evil Lands Clan Ledger** (`Evil-Lands-Clan-Ledger-PC.py`), a dark-medieval desktop clan management system for **Evil Lands** clans, and thought I'd share it with you. It uses **SQLite** (instead of CSV files) for rosters, bounty tracking, and Monster Hunt scheduling, and is published in the **Releases** section with both a Windows `.exe` and the Python source code.

---

## 📸 Preview

| Citadel | Quick Register | Citadel Settings |
| :---: | :---: | :---: |
| ![Citadel](assets/citadel-preview.png) | ![Quick Register](assets/quick-register.png) | ![Citadel Settings](assets/citadel-settings.png) |

---

## 📦 Installation & Setup

1. **Download** the release package from the **Releases** section below.
2. **Create a dedicated folder** (for example: `EvilLandsLedger/`).
3. Place `EvilLandsClanLedger.exe` inside that folder.
   - On first run, the app automatically creates `clan_data.db` and `clan_logs.db` next to the `.exe`.
4. **Important**: Always keep the `.exe` (or script) and its `.db` files together in the same folder when moving or backing up.

To run the app, simply double-click `EvilLandsClanLedger.exe`.

### Running from Source

- **Python 3.9+** with `tkinter` available
- **Required:** `customtkinter`
- **Optional:** `pyperclip`, `Pillow`

```bash
pip install customtkinter pyperclip pillow
python Evil-Lands-Clan-Ledger-PC.py
```

---

## 🗂 Data Storage

Persistence is split across two SQLite databases (`WAL` journal mode, foreign keys enabled):

- `clan_data.db`:
  - `clan_table` — Clan members (Medals, Tag ID, Name, State, Map, Role, Status, Discord ID, Note, Tags, Date)
  - `other_clan_table` — Other Clan records (Tag ID, Name, Role, Note, Tags, Clan, Date)
  - `blacklisted_table`, `removed_table`, `left_table` — departure rosters (Tag ID, Name, Reason, Note, Tags, Proof, Date; latest-first by default)
  - `members` — master profile tracking locked `joined_level`, `current_level`, `clan_joined_date`, and frozen `clan_frozen_days`
  - `weekly_bounty_points` — weekly bounty scores keyed by Sunday week-ending date
  - `monster_hunt` — scheduled raid sessions and attendees
  - `roster_history` & `app_meta` — count snapshots, clan name/quote, UI colors, and emblem path
- `clan_logs.db`:
  - `activity_log` — filterable audit log for `ADD`, `EDIT`, `SHIFT`, `DELETE`, `HUNT`, and `BOUNTY` events

Exports & backups written to the app folder:
- Timestamped CSV/JSON snapshots (`clan_roster_snapshot_<timestamp>.csv/.json`)
- Online SQLite backups (`clan_data_backup_<timestamp>.db`)

---

## ✨ Features

1. **Five Rosters & Global Search**: *Clan*, *Other Clan*, *Removed*, *Blacklisted*, and *Left*, plus live **Realm Search** across all tables.
2. **Strict 8-Char Tag Validation**: Enforces 8-character alphanumeric Tag IDs with slot counter feedback, clipboard paste, and instant duplicate/status lookup.
3. **Kavach Runes & Medals**: Predefined rune tags plus custom runes, up to **2 medals** per Clan member (`🎓`, `🎖️`, `👁️‍🗨️`, `🌱`), and an **Under Check** queue for members missing core tags.
4. **Shifting & Duplicate Merge**: Move warriors between tables with departure-reason prompts (for Clan → Left/Blacklisted/Removed) and merge previews when a Tag ID already exists in the target table.
5. **Quick Add & Yoddha Patra**: Fast registration with optional keep-open mode, plus a scrollable member editor with record-reel navigation (`←` / `→`), tenure/level growth, and copy buttons.
6. **Citadel Codex**: Paginated table view (30 rows/page) with column sorting, role/status filters, and scroll-wheel page switching.
7. **Weekly Bounty Points Graph**: Per-member blue line graph with 4-week and month views, horizontal scrolling, hover tooltips, pop-up calendar picker, and non-Sunday confirmation.
8. **Monster Hunt Scheduler**: Monthly calendar, clickable/draggable 24-hour raid clock, map/server selectors, and clan party picker.
9. **Analytics, Exports & Logs**: Last 10 Days per-table entry chart, CSV/JSON snapshot exports, SQLite backups, and filterable `clan_logs.db` viewer.
10. **Citadel Settings & Shortcuts**:
    - Customize clan name, quote, UI colors, and emblem image (`PNG`, `GIF`, `JPG`, `JPEG`, `WEBP`)
    - `F8` → Quick Add
    - `Ctrl+F` → Realm Search
    - `Enter` / `Esc` → Save / Close in Patra

---

## 📥 Releases & Downloads

- **GitHub Releases Page:** [Evil Lands Clan Ledger v1.0 (PC)](https://github.com/ChamundaEL/Evil-Lands-Clan-Management-System-Desktop/releases)
- **Windows Executable:** `EvilLandsClanLedger.exe` (attached to the `v1.0` release)
- **Source Code:** `Evil-Lands-Clan-Ledger-PC.py` (attached to the `v1.0` release assets)

---

## 📝 Notes

- Run the `.exe` from its dedicated folder so `clan_data.db` and `clan_logs.db` stay alongside it.
- UI labels and code strings mix English and Hinglish (e.g., *Yoddha*, *Darj*, *Prant*, *Wapas*).
- Use **Settings & Logs → 💾 Backup** before bulk edits or upgrades.
- Unofficial fan-made desktop tool (2026 ChamundaEL | CC0 1.0 Universal).
- Looking for the Android version of this program? Head over to https://github.com/ChamundaEL/Evil-Lands-Clan-Ledger.
