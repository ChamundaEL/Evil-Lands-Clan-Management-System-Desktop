# Evil Lands Clan Management System (Desktop)

A desktop clan management app for **Evil Lands** built with **Python**, **CustomTkinter**, and **SQLite** — designed to track clan members, roster history, weekly bounty performance, monster hunts, and activity logs in a **Forged Iron & Antique Bronze** interface.

---

## Download & Run (Recommended)

No Python or technical setup required.

1. Go to the **[Releases](https://github.com/ChamundaEL/Evil-Lands-Clan-Management-System-Desktop/releases)** page and download the latest `.exe` file.
2. Put the `.exe` inside its own dedicated folder (for example, `C:\EvilLandsClanManager`).
3. Double-click the `.exe` to launch the app.
   - On first run, it automatically creates `clan_data.db` and `clan_logs.db` inside that same folder to save all your data locally.
   - *(Note: If Windows SmartScreen warns you because the `.exe` is unsigned, click **More info → Run anyway**.)*

> **Optional OCR feature:** Everything works out of the box except fixed-area screenshot OCR scanning, which requires [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed on Windows and added to your system `PATH`.

---

## Features

- **Quick Add (`F8`)** — Fast member entry with returning-player alerts, similar-name typo/duplicate warnings, and optional fixed-area **OCR scanning** (Name & Tag ID).
- **View Records** — Paged multi-table viewer across `Clan`, `Other Clan`, `Left`, `Removed`, and `Blacklisted`, with inline note popups, shift/edit/delete actions, and one-click **Undo** for recent shifts and deletes.
- **Member Profile** — Full member card (level growth, days in clan, role/status, region/state, Discord ID, tags/medals, and active excused/on-break badge) plus a scrollable **non-cumulative Weekly Bounty graph** and stats strip (Tracked Weeks, Weekly Avg, Best Week, Latest Week).
- **Search (`Ctrl+F`)** — Global search across all roster tables with direct jump-to-record highlighting.
- **Weekly Bounty Ledger**
  - Auto-snaps entries forward to canonical week-ending Sundays.
  - Configurable **Minimum Weekly Bounty** threshold (`min_weekly_bounty`) to mark Met vs. Below target and detect 2+ week low/missing streaks.
  - Interactive graphs: **Clan Monthly**, **Clan Growth (All Time)**, and **Member Monthly**.
  - **Quick Overlay** — Always-on-top, adjustable-opacity bulk entry bar (`Enter` saves & advances).
  - **Excused / On Break** — Pause a member for a single Sunday or an ongoing break so they are skipped from *Missing This Week* and *Low Streak (2+ Wks)* warnings. View everyone on break via the **Excused / On Break** filter or click **View Excused List** inside the **Excuse / Break** popup.
  - **Copy Reminder** — One-click chat-ready reminder message for Missing or Low Streak members.
- **Monster Hunt** — Hunt schedule clock and tracking tools.
- **Under Check** — Focused probation view with quick Profile and Bounty Alert access.
- **Settings & History**
  - Toggle Clan Name and Clan Icon visibility on the header bar.
  - Manage custom Tags and Medals.
  - Searchable Region & State flags (193 UN nations).
  - Unlimited scrollable **Entry & Shift History** graph (daily, weekly, and monthly views, including table-to-table shifts).
  - **OCR Setup** for defining fixed capture rectangles.
  - **7-Day Manual Backup Reminder** tracked persistently across drives.

---

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `F8` | Open Quick Add |
| `Ctrl+F` | Open Global Search |
| `Enter` | Confirm OCR capture / Save & advance in Bounty Overlay |
| `Esc` | Close active popup window |

---

## Updating & Backups

Your data is stored locally next to the `.exe` in two SQLite files:

- **`clan_data.db`** — Roster tables, member records, weekly bounty scores, excused/on-break flags, monster hunt entries, history snapshots, and settings.
- **`clan_logs.db`** — Activity audit log (entries, edits, shifts, deletes, undos, excused updates, and backup timestamps).

To **update to a newer version**:
1. Close the app and back up both `.db` files first.
2. Replace the old `.exe` with the new `.exe` in the **same folder** — your existing records will load automatically.

---

## Run from Source (Optional — Developers Only)

```bash
git clone https://github.com/ChamundaEL/Evil-Lands-Clan-Management-System-Desktop.git
cd Evil-Lands-Clan-Management-System-Desktop
pip install customtkinter
# Optional (for OCR & extra clipboard support):
pip install Pillow pytesseract pyperclip
python desi_clan_manager_final.py
