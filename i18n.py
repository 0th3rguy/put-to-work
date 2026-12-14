# -*- coding: utf-8 -*-
"""i18n.py — 中英双语 / bilingual strings.

用法：
    from i18n import t, set_lang, lang
    set_lang("en")          # "zh" | "en"
    t("app.title")

语言来源优先级：config.json 里的 "lang"（"auto" 时自动判断系统语言）。
"""
import locale

_CUR = "zh"

STRINGS = {
    "zh": {
        # ---- app 通用
        "app.name": "放入工作目录",
        "app.title": "放入工作目录",
        "lang.name": "中文",
        "lang.zh": "中文",
        "lang.en": "English",
        "lang.auto": "跟随系统",
        "lang.label": "界面语言",

        # ---- 顶部按钮
        "btn.undo": "撤销上一次",
        "btn.settings": "设置",
        "btn.open": "打开",
        "btn.move_here": "移动到这里",
        "btn.close": "关闭",

        # ---- 搜索与提示
        "search.placeholder": "搜索目录    中文 / 拼音首字母 / 全拼",
        "hint.search_all": "在全部目录搜索   ·   ↵ 移入   ·   Ctrl+↵ 打开   ·   Esc 取消",
        "hint.search_scope": "在当前目录内搜索   ·   ↵ 移入   ·   Ctrl+↵ 打开   ·   Esc 取消",
        "hint.browse_root": "点行身＝移入这里   ·   点行尾 › 进下一层   ·   打几个字搜全部目录",
        "hint.browse_sub": "点行身＝移入这里   ·   点行尾 › 进下一层   ·   点上方路径可返回",
        "hint.short": "↵ 移入   ·   Ctrl+↵ 打开   ·   Esc 取消",

        # ---- 列表
        "entry.root": "放到根目录（本层）",
        "crumb.up": "⤴ 回到最上层",
        "tag.guessed": "按文件名猜到「{hit}」",
        "uses": "{n} 次",
        "count.files": "{n} 个文件 · {size}",
        "count.pick": "选目录",
        "target.none": "没有匹配目录 —— 按 Ctrl+N 新建一个",
        "target.root_note": "   （直接放进根目录，不建子文件夹）",

        # ---- 提示条
        "toast.no_files": "这是用来选目录的 —— 请先在资源管理器选中文件",
        "toast.moved": "✓  已放入「{name}」 · {n} 个文件",
        "toast.partial": "{ok} 个成功，{bad} 个失败 — {msg}",
        "toast.settings_fail": "打不开设置：{err}",
        "toast.no_undo": "还没有可以撤销的操作",
        "toast.undone": "✓  已撤回 {n} 个文件  ←  {name}",
        "toast.undo_fail": "撤回失败：{err}",
        "toast.mkdir_fail": "新建失败：{err}",
        "toast.no_root": "还没有设置工作目录 —— 先选一个吧",

        # ---- 对话框
        "dlg.newfolder.title": "新建目录",
        "dlg.newfolder.prompt": "在 {parent} 下新建：",

        # ---- 设置面板
        "set.title": "设置",
        "set.root": "工作目录根",
        "set.browse": "浏览…",
        "set.root_hint": "所有文件都会被归到这里下面的子目录。改完点「保存并应用」。",
        "set.menu": "窗口与菜单",
        "set.menu_count": "窗口首屏列出",
        "set.menu_count_suffix": "个常用目录（按使用频率排）",
        "set.quick": "点常用目录时直接移入，不再弹窗确认",
        "set.quick_hint": "关掉更安全：会在窗口里预选好该目录，看一眼再回车。",
        "set.reinstall": "重装右键菜单",
        "set.save": "保存并应用",
        "set.saved": "✓ 已保存并应用",
        "set.installed": "✓ 右键菜单已重装",
        "set.install_fail": "右键菜单安装失败：{err}",
        "set.lang_hint": "切换后立即生效，会记住你的选择。",
        "msg.not_exist_title": "目录不存在",
        "msg.not_exist_text": "{path}\n\n不存在，现在创建吗？",
        "msg.create_fail": "创建失败",

        # ---- 命令行
        "cli.undo.none": "还没有任何移动记录（移动流水文件为空）。",
        "cli.undo.list_head": "最近的移动操作（0 = 最近一次）：\n",
        "cli.undo.pick": "撤销哪一条（编号，直接回车取消）: ",
        "cli.undo.cancelled": "已取消。",
        "cli.undo.bad_number": "请输入编号数字。",
        "cli.undo.no_such": "编号 {i} 不存在",
        "cli.undo.doing": "撤销 {t}  →  {dir}",
        "cli.undo.done": "完成：{ok} 成功 / {bad} 失败\n",
        "cli.undo.summary": "共 {n} 条移动记录，{ops} 次操作。",
        "cli.undo.more": " 等 {n} 个",
        "cli.map.head": "# {root} 目录地图",
        "cli.map.generated": "生成时间：{time}　一级目录 {n} 个",
        "cli.map.sorted": "按最近改动排序 —— 越靠前越是现在在用的。",
        "cli.map.th": "| 目录 | 文件数 | 大小 | 最近改动 |",
        "cli.map.howto": "## 怎么用",
        "cli.map.step1": "1. 不确定该放哪，先在这里按名字扫一眼。",
        "cli.map.step2": "2. 选中文件 → 右键 → 「放入工作目录」 → 打两个词 → 回车。",
        "cli.map.step3": "3. 放错了：窗口右上角「撤销上一次」，或 `python undo.py --last`。",
        "cli.map.ok": "写好 {path}（{n} 个目录，{sec}s）",
        "cli.menu.installed": "已安装 {key}",
        "cli.menu.root": "  根目录：{root}",
        "cli.menu.usage": "  用法：选中文件/文件夹 → 右键 → 「放入工作目录」",
        "cli.menu.removed": "已卸载右键菜单。",
        "cli.menu.found": "菜单检测：已在右键菜单中找到",
        "cli.menu.missing": "菜单检测：右键菜单里没有找到",
        "cli.menu.missing_hint": "  → 需要重启资源管理器，或检查是否被安全软件拦截",
        "cli.menu.not_installed": "✗ 未安装",
        "cli.menu.ok": "✓ 菜单项已存在：{key}",
        "cli.menu.cmd_missing": "    命令 = （缺失，点了不会有反应）",
        "cli.menu.unset": "(未设置)",
    },

    "en": {
        "app.name": "Put to Work",
        "app.title": "Put to Work",
        "lang.name": "English",
        "lang.zh": "中文",
        "lang.en": "English",
        "lang.auto": "Follow system",
        "lang.label": "Language",

        "btn.undo": "Undo",
        "btn.settings": "Settings",
        "btn.open": "Open",
        "btn.move_here": "Move here",
        "btn.close": "Close",

        "search.placeholder": "Search folders    name / pinyin initials / full pinyin",
        "hint.search_all": "Searching all folders   ·   ↵ move   ·   Ctrl+↵ open   ·   Esc cancel",
        "hint.search_scope": "Searching this folder only   ·   ↵ move   ·   Ctrl+↵ open   ·   Esc cancel",
        "hint.browse_root": "Click a row = move here   ·   click › = go deeper   ·   type to search all",
        "hint.browse_sub": "Click a row = move here   ·   click › = go deeper   ·   click the path above to go back",
        "hint.short": "↵ move   ·   Ctrl+↵ open   ·   Esc cancel",

        "entry.root": "Move into this folder (root)",
        "crumb.up": "⤴ Back to top",
        "tag.guessed": "Guessed from filename: \"{hit}\"",
        "uses": "{n}×",
        "count.files": "{n} file(s) · {size}",
        "count.pick": "Pick a folder",
        "target.none": "No matching folder — press Ctrl+N to create one",
        "target.root_note": "   (straight into the root, no subfolder)",

        "toast.no_files": "This only picks a folder — select files in Explorer first",
        "toast.moved": "✓  Moved into \"{name}\" · {n} file(s)",
        "toast.partial": "{ok} moved, {bad} failed — {msg}",
        "toast.settings_fail": "Cannot open settings: {err}",
        "toast.no_undo": "Nothing to undo yet",
        "toast.undone": "✓  Restored {n} file(s)  ←  {name}",
        "toast.undo_fail": "Undo failed: {err}",
        "toast.mkdir_fail": "Cannot create folder: {err}",
        "toast.no_root": "No working folder set yet — pick one first",

        "dlg.newfolder.title": "New folder",
        "dlg.newfolder.prompt": "Create inside {parent}:",

        "set.title": "Settings",
        "set.root": "Working folder root",
        "set.browse": "Browse…",
        "set.root_hint": "Everything gets filed into subfolders under this path. Click \"Save & apply\" when done.",
        "set.menu": "Window & menu",
        "set.menu_count": "List",
        "set.menu_count_suffix": "favourite folders on first screen (by usage)",
        "set.quick": "Click a favourite folder to move immediately, no confirmation",
        "set.quick_hint": "Off is safer: the window opens with that folder pre-selected, press Enter to confirm.",
        "set.reinstall": "Reinstall menu",
        "set.save": "Save & apply",
        "set.saved": "✓ Saved and applied",
        "set.installed": "✓ Context menu reinstalled",
        "set.install_fail": "Context menu install failed: {err}",
        "set.lang_hint": "Applies immediately and is remembered.",
        "msg.not_exist_title": "Folder does not exist",
        "msg.not_exist_text": "{path}\n\nDoes not exist. Create it now?",
        "msg.create_fail": "Create failed",

        "cli.undo.none": "No moves recorded yet (moves.jsonl is empty).",
        "cli.undo.list_head": "Recent moves (0 = most recent):\n",
        "cli.undo.pick": "Undo which one (number, Enter to cancel): ",
        "cli.undo.cancelled": "Cancelled.",
        "cli.undo.bad_number": "Please enter a number.",
        "cli.undo.no_such": "No entry #{i}",
        "cli.undo.doing": "Undo {t}  →  {dir}",
        "cli.undo.done": "Done: {ok} ok / {bad} failed\n",
        "cli.undo.summary": "{n} move records, {ops} operations.",
        "cli.undo.more": " and {n} more",
        "cli.map.head": "# Folder map of {root}",
        "cli.map.generated": "Generated {time} — {n} top-level folders",
        "cli.map.sorted": "Sorted by last modified — the ones you actually use are on top.",
        "cli.map.th": "| Folder | Files | Size | Last modified |",
        "cli.map.howto": "## How to use",
        "cli.map.step1": "1. Not sure where something goes? Scan this list first.",
        "cli.map.step2": "2. Select files → right-click → \"Put to Work\" → type two words → Enter.",
        "cli.map.step3": "3. Wrong place? Top-right \"Undo\", or `python undo.py --last`.",
        "cli.map.ok": "Wrote {path} ({n} folders, {sec}s)",
        "cli.menu.installed": "Installed {key}",
        "cli.menu.root": "  Root: {root}",
        "cli.menu.usage": "  Usage: select file(s)/folder → right-click → \"Put to Work\"",
        "cli.menu.removed": "Context menu removed.",
        "cli.menu.found": "Shell COM check: FOUND",
        "cli.menu.missing": "Shell COM check: MISSING",
        "cli.menu.missing_hint": "  → restart explorer, or check whether security software blocks it",
        "cli.menu.not_installed": "✗ Not installed",
        "cli.menu.ok": "✓ Menu entry present: {key}",
        "cli.menu.cmd_missing": "    command = (missing — clicking does nothing)",
        "cli.menu.unset": "(not set)",
    },
}


def _preferred_ui_languages():
    """读 Windows 的「首选语言」列表，第一项就是界面该用的语言。

    GetUserPreferredUILanguages 返回形如 ['en-US', 'zh-CN'] 的列表，
    顺序就是用户在设置里排的优先级。
    """
    try:
        import ctypes
        k = ctypes.windll.kernel32
        MUI_LANGUAGE_NAME = 0x8
        count = ctypes.c_ulong(0)
        k.GetUserPreferredUILanguages(
            MUI_LANGUAGE_NAME, ctypes.byref(count), None,
            ctypes.byref(ctypes.c_ulong(0)))
        if count.value <= 0:
            return []
        size = ctypes.c_ulong(count.value * 85 + 16)
        buf = ctypes.create_unicode_buffer(size.value)
        if not k.GetUserPreferredUILanguages(
                MUI_LANGUAGE_NAME, ctypes.byref(count), buf,
                ctypes.byref(size)):
            return []
        raw = buf[:size.value]
        return [x for x in raw.split("\x00") if x]
    except Exception:
        return []


def system_lang():
    """跟随系统首选语言，返回 "zh" 或 "en"。

    只看 Windows「首选语言」列表的第一项（设置 → 时间和语言 → 语言）。
    中文（zh-CN / zh-TW / zh-Hans / zh-Hant …）给中文界面，
    其余一律给英文界面。

    刻意 **不** 参考 ANSI 代码页或系统区域：
    很多人 Windows 显示语言是英文、区域还是中国（cp936），
    这时用户选「跟随系统」就是要英文 —— 按代码页猜会违背这个选择。
    """
    langs = _preferred_ui_languages()
    if langs:
        primary = langs[0].lower().replace("_", "-")
        return "zh" if primary.startswith("zh") else "en"

    # 拿不到首选语言列表时的退路：用默认 UI 语言
    try:
        import ctypes
        langid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        return "zh" if (langid & 0x3FF) == 0x04 else "en"
    except Exception:
        pass
    try:
        import locale as _loc
        name = ""
        try:
            name = (_loc.getlocale()[0] or "")
        except Exception:
            pass
        if not name:
            name = (_loc.getdefaultlocale()[0] or "")
        if name.lower().startswith("zh"):
            return "zh"
    except Exception:
        pass
    return "en"


def resolve(pref):
    """把配置里的 lang 值解析成实际语言。"""
    if pref in ("zh", "en"):
        return pref
    return system_lang()


def set_lang(code):
    global _CUR
    _CUR = "en" if code == "en" else "zh"
    return _CUR


def lang():
    return _CUR


def t(_key, **kw):
    """取当前语言的文案；缺键退回中文，再退回 key 本身。

    第一个参数刻意命名为 _key：文案里会有 {key} 这类占位符，
    调用 t("x", key=...) 时不能和形参撞名。
    """
    table = STRINGS.get(_CUR) or STRINGS["zh"]
    s = table.get(_key)
    if s is None:
        s = STRINGS["zh"].get(_key, _key)
    if kw:
        try:
            return s.format(**kw)
        except (KeyError, IndexError):
            return s
    return s


def font_family():
    return "Segoe UI" if _CUR == "en" else "Microsoft YaHei UI"
