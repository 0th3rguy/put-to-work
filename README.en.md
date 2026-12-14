# Put to Work

**Select files in Explorer → right-click → type two or three characters → Enter.
The file lands in the right project folder.**

Most "file organizer" tools sort by extension or modification date. That is
useless if you keep files by *project*, with `D:\Work\2026-special\` sitting
next to `D:\Work\budget\`. This tool doesn't guess from rules — it lets you
pick the folder by typing two or three characters, and it remembers what you use.

> 中文说明见 [`README.md`](README.md)

---

## Screenshot

![screenshot](assets/screenshot-en.png)

---

## Features

- **Right-click entry on files *and* folders.** Uses `AllFilesystemObjects\shell`
  — `*\shell` alone does not show up on folders.
- **Chinese + pinyin search.** Initial letters, full pinyin, or the Chinese
  characters all find the folder.
- **Auto-guess from the filename.** Opens with the likely folder pre-selected;
  press Enter if it guessed right.
- **Mouse drill-down.** Click a row body to move there. Click the `›` at the
  right end to go one level deeper. The breadcrumb above the list walks back up.
- **Move into the root itself.** A pinned first row puts files straight into the
  working folder without creating a subfolder.
- **One-click undo.** Every move is appended to `moves.jsonl`; undo restores
  exactly and never overwrites an existing file (it appends ` (2)` instead).
- **Bilingual, switchable.** Chinese / English / follow the system.
- **Custom root.** Point it at any folder — nothing is hard-coded.
- **Single instance.** Multi-select does not spawn five identical windows; the
  later processes hand their paths to the first one over a local socket.
- **Local only.** No network, no background service, no telemetry.

---

## Install

Requires **Windows 10/11** and **Python 3.9+**.

```powershell
git clone https://github.com/0th3rguy/put-to-work.git
cd put-to-work
pip install -r requirements.txt
python install_menu.py
```

Then right-click any file → **Put to Work** (the menu text follows your UI language).

No administrator rights required — everything is written under `HKCU`.

Remove the menu again:

```powershell
python install_menu.py --remove
```

---

## Usage

1. Select files or folders in Explorer (multi-select works).
2. Right-click → **Put to Work**.
3. Type two or three characters → **Enter**.

Each row in the list has **two click zones**:

```
┌──────────────────────────────────────────────┐
│ 📁 Budget 2027                    3×    › │
│    D:\Work                                │
└──────────────────────────────────────────────┘
   ↑ click anywhere = move here   ↑ click = go deeper
```

| Action | How |
|---|---|
| Move into this folder | Click the row body |
| Browse its subfolders | Click the `›` at the right end |
| Go back up | Click a segment of the breadcrumb `D:\Work › Budget` |
| Move into the root itself | Click the pinned first row |
| Open the folder without moving | Select it, press `Ctrl+Enter` or click **Open** |
| Undo the last move | **Undo** in the top-right corner |

Keyboard: `↑↓` select · `Enter` move · `Ctrl+Enter` open · `Ctrl+N` new folder ·
`Esc` cancel.

Only rows **with a `›`** have subfolders. Rows without one are leaves — clicking
anywhere on them moves the files in immediately.

---

## Configuration

Click **Settings** in the app, or run:

```powershell
python settings.pyw
```

| Setting | Meaning |
|---|---|
| **Language** | `中文` / `English` / **follow system**. "Follow system" uses the **first entry of your Windows preferred-language list** (Settings → Time & language → Language). It deliberately ignores the ANSI code page, so an English display language with a China region still gets English. Applies immediately and is remembered. |
| **Working folder root** | Any folder. Defaults to `%USERPROFILE%\Work`. |
| **Show on first screen** | How many favourite folders to list when the search box is empty. |
| **Click a favourite folder to move immediately** | Off by default — the window pre-selects the folder instead, so you can confirm with Enter. |

Settings live in `config.json` next to the scripts. `lang` defaults to `auto`.

---

## CLI

```powershell
python undo.py --last            # undo the most recent operation
python undo.py                   # list the last 15, pick one by number
python undo.py --list            # list only, change nothing

python map.py                    # write a Markdown map of every top-level folder
python install_menu.py --check   # did the registry entry land?
python install_menu.py --test    # does the shell actually show it? (Shell COM)
python selftest.py               # 19 assertions, all in a temp directory
```

---

## How it works

- **The index is rebuilt on every launch** — 3 levels, ~1900 folders, **0.4 s**.
  A folder you created ten seconds ago is always findable; there is no stale
  cache file to invalidate.
- **Pinyin is computed on the fly** with `pypinyin`, nothing pre-generated.
- **Scoring:** exact match > prefix > pinyin-initial prefix > full-pinyin prefix >
  substring > subsequence, then nudged by usage count and tree depth.
- **Auto-guess** looks at CJK characters only. It strips date fragments first,
  then filters a stop-word list (common words like "report", "file", "summary").
  Without that, a document named after a report gets dragged into a deeply
  nested folder that happens to share the same words.
- Move uses `shutil.move`: a rename on the same volume (instant), degrading to
  copy+delete across volumes.
- The `%1` in the context-menu command **must be quoted** — Windows does not
  add quotes for us, and a path containing spaces would be split into two
  arguments.

### Why a single menu item, and not a cascading submenu

Measured on Windows 10 build 26300 with the classic context menu, all three
cascading approaches fail:

| Approach | Result |
|---|---|
| `SubCommands = ""` | **The entire menu item silently disappears.** No error, extremely hard to diagnose. |
| `ExtendedSubCommandsKey` | The item appears, but with no expand arrow — clicking it reports "no associated app". |
| `SubCommands = "child-name"` | Same as above. |

So the shipped design is one stable top-level item whose window lists your most
used folders on the first screen. Same keystroke count as a submenu (`↑↓` +
`Enter`), without depending on a fragile registry structure.

Also note: the parent item must **not** have a `command` subkey, or cascading
breaks. And `*\shell` only applies to files — folders need
`AllFilesystemObjects\shell`.

---

## FAQ

**The right-click entry doesn't show up.**
Run `python install_menu.py --test`. If it says the entry was found, the
registry is fine and Explorer just hasn't refreshed — sign out and back in, or
restart `explorer.exe`. If it says not found, check `install_menu.py --check` to
see whether the `command` points at an existing `pythonw.exe`.

**Using a different Python installation?**
Set `PUT_TO_WORK_PY=C:\your\python\pythonw.exe` before running
`python install_menu.py`.

**Why `AllFilesystemObjects\shell` instead of `*\shell`?**
`*\shell` only applies to files. Folders would never show the entry.

**A filename with spaces fails to move?**
Fixed: the `%1` in the menu command is quoted now. If you still see it, re-run
`python install_menu.py`.

---

## License

MIT — see [LICENSE](LICENSE).
