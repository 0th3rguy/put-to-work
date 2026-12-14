# Put to Work / 放入工作目录

**A Windows right-click tool that files a document into the right project folder in about two seconds.**
**Windows 右键小工具：选中文件 → 右键 → 打两个词 → 回车，文件就进了该去的项目目录。**

Most "file organizer" tools sort by extension or date. That is useless if you
keep files by project, like `D:\Work\2026-fujian-cases\` next to
`D:\Work\budget\`. This one doesn't guess from rules — it lets you pick the
folder by typing two or three characters, and it remembers what you use.

大多数整理工具按“扩展名 / 日期”分类，对你那种“按项目编号、按事由”建的目录毫无用处。
这个工具不做规则匹配 —— 它让你用两三个字选中目录，并记住你的习惯。

> **中文完整说明见 [README.zh-CN.md](README.zh-CN.md)**
> **Full English guide: [`README.en.md`](README.en.md)**

---

## What it looks like / 长什么样

![screenshot](assets/screenshot-en.png)

---

## Features / 功能

| | |
|---|---|
| **Right-click entry** | On both files and folders (`AllFilesystemObjects\shell`, not just `*\shell`). / 文件和文件夹上都有。 |
| **Chinese + pinyin search** | `csy` / `cánsǔn` / `残损` all find `Budget\2027`. / 拼音首字母、全拼、中文都能搜。 |
| **Fuzzy auto-guess** | Reads the filename and pre-selects the likely folder. / 按文件名先猜一个目标。 |
| **Drill down with the mouse** | Click a row = move here. Click the `›` at the right = go deeper. / 点行身移入，点行尾 `›` 进下一层。 |
| **Move into the root itself** | A pinned first row puts files straight into the working folder, no subfolder. / 首行「放到根目录」。 |
| **One-click undo** | Every move is logged; undo restores exactly, never overwrites. / 每次移动都有流水，可一键撤回，绝不覆盖同名文件。 |
| **Bilingual UI, switchable** | 中文 / English / follow system — menu text changes too. / 中英双语可设，右键菜单文字也跟着变。 |
| **Custom root** | Point it at any folder — not hard-coded. / 工作目录根可任意指定。 |
| **Single instance** | Multi-select does not spawn five windows. / 多选不会蹦出好几个窗口。 |
| **Local only** | No network, no background service, no telemetry. / 全本地，无网络，无后台常驻。 |

---

## Install / 安装

Requires **Windows 10/11** + **Python 3.9+**. / 需要 Windows 10/11 + Python 3.9 以上。

```powershell
git clone https://github.com/<your-name>/put-to-work.git
cd put-to-work
pip install -r requirements.txt
python install_menu.py          # registers the right-click entry (HKCU only)
```

Then right-click any file → **Put to Work**. The menu text follows your UI language.

No admin rights needed — everything is written to `HKCU` only.
不需要管理员权限，只写 `HKCU`。

Uninstall the menu: / 卸载右键菜单：

```powershell
python install_menu.py --remove
```

---

## Usage / 用法

1. Select files or folders in Explorer (multi-select works).
2. Right-click → **Put to Work**.
3. Type two or three characters → **Enter**.

In the list, each row has **two click zones**:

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
| Go into subfolders | Click the `›` at the right end |
| Go back up | Click any segment in the breadcrumb `D:\Work › Budget` |
| Move into the root itself | Click the pinned first row `Move into D:\Work (root)` |
| Open the folder without moving | Select it, press `Ctrl+Enter` or click **Open** |
| Undo the last move | Top-right **Undo** |

Keyboard: `↑↓` select · `Enter` move · `Ctrl+Enter` open · `Ctrl+N` new folder · `Esc` cancel.

---

## Configuration / 配置

Click **Settings** in the app, or run:

```powershell
python settings.pyw
```

| Setting | Meaning |
|---|---|
| **Language** | `中文` / `English` / **follow system** — uses the first entry of your Windows preferred-language list, not the region/code page. Applies to the UI *and* the right-click menu. |
| **Working folder root** | Any folder you like |
| **Show on first screen** | How many favourite folders to list when the search box is empty |
| **Click a favourite folder to move immediately** | Off by default (safer — pre-selects instead of moving) |

Settings live in `config.json` next to the scripts.

---

## CLI / 命令行

```powershell
python undo.py --last      # undo the most recent operation
python undo.py             # list the last 15, pick one
python undo.py --list      # list only

python map.py              # write a Markdown map of every top-level folder
python install_menu.py --check   # did the registry entry land?
python install_menu.py --test    # does the shell actually show it?
python selftest.py               # 17 assertions, runs in a temp dir
```

---

## How it works / 实现要点

- Index is rebuilt on every launch (3 levels, ~1900 folders, **0.4 s**) — so a
  folder you just created is always findable. No stale cache files.
- Pinyin is computed on the fly with `pypinyin`; nothing is pre-generated.
- Scoring: exact > prefix > pinyin-initial prefix > full-pinyin prefix >
  substring > subsequence, then nudged by usage count and depth.
- Auto-guess looks at **CJK characters only**, strips date fragments
  (`2026年11月`), and filters a stop-word list (`文件/报告/台账/汇总/个人/部门…`)
  so `某某情况报告.docx` doesn't get dragged into a folder literally named
  `某某情况报告`.
- Right-click entry is a **single item**, on purpose — see
  [`README.en.md`](README.en.md#why-a-single-menu-item-and-not-a-cascading-submenu)
  for the three cascading approaches that all failed on Windows 10 26300.

---

## License

MIT — see [LICENSE](LICENSE).
