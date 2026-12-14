# -*- coding: utf-8 -*-
"""install_menu.py — 把「放入工作目录」挂到资源管理器右键一级菜单。

  python install_menu.py            安装 / 更新
  python install_menu.py --remove   卸载
  python install_menu.py --check    自检
  python install_menu.py --test     用 Shell COM 验证菜单项确实出现

只写 HKCU，不需要管理员，不碰系统文件。

== 为什么是「一个项」而不是「文件夹子菜单」==
本机实测（Win10 26300 / 经典右键菜单）：
  · SubCommands=""          → 整个菜单项直接不显示（不报错，极难查）
  · ExtendedSubCommandsKey  → 项能显示，但没有展开箭头，点下去报「没有关联应用」
  · 显式 SubCommands="甲 乙" → 同上
所以放弃注册表级联。改成一个菜单项开窗口，
窗口首屏（无搜索词时）就列出最常用的 8 个一级目录，
按 ↑↓ 选、回车即可 —— 按键数和子菜单一样少，但不依赖脆弱的注册表结构。

== 其他坑 ==
  · `*\\shell` 只对文件生效，文件夹上没有这一项 → 用 `AllFilesystemObjects\\shell`。
  · 父项如果同时有 command 子键，级联会失效（本方案只有一个项，无所谓）。
  · 改完注册表 SHChangeNotify 一下，菜单才会刷新。
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import i18n  # noqa: E402
from i18n import t  # noqa: E402

VERB = "PutToWork"
KEY = rf"Software\Classes\AllFilesystemObjects\shell\{VERB}"

# 解释器：默认用当前正在跑的这个（sys.executable 旁边的 pythonw）。
# 设了环境变量 PUT_TO_WORK_PY 就用它 —— 方便别人装到别的 Python 上。
PYW_ENV = "PUT_TO_WORK_PY"
APP = core.APPDIR / "app.pyw"
SETTINGS = core.APPDIR / "settings.pyw"
ICON_APP = core.ASSETS / "app.ico"


def _menu_label():
    """右键菜单文字跟随语言设置：中文界面就纯中文，英文界面就纯英文。

    不要在这里写死双语 —— 用户选了中文，菜单里蹦出 "xxx / Put to Work"
    就是没汉化干净。
    """
    cfg = core.load_config()
    i18n.set_lang(i18n.resolve(cfg.get("lang", "auto")))
    return t("app.title")


def _pyw():
    """找到无控制台的解释器。"""
    env = os.environ.get(PYW_ENV)
    if env and Path(env).exists():
        return env
    exe = Path(sys.executable)
    cand = exe.with_name("pythonw.exe")
    if cand.exists():
        return str(cand)
    return str(exe)


def _q(s):
    return '"' + str(s) + '"'


def _rm_tree(hive, path):
    import winreg
    try:
        k = winreg.OpenKey(hive, path, 0, winreg.KEY_ALL_ACCESS)
    except FileNotFoundError:
        return
    while True:
        try:
            sub = winreg.EnumKey(k, 0)
        except OSError:
            break
        winreg.CloseKey(k)
        _rm_tree(hive, path + "\\" + sub)
        try:
            k = winreg.OpenKey(hive, path, 0, winreg.KEY_ALL_ACCESS)
        except FileNotFoundError:
            return
    winreg.CloseKey(k)
    try:
        winreg.DeleteKey(hive, path)
    except OSError:
        pass


def _mk(hive, path, values):
    import winreg
    k = winreg.CreateKeyEx(hive, path, 0, winreg.KEY_ALL_ACCESS)
    for name, val in values.items():
        winreg.SetValueEx(k, name, 0, winreg.REG_SZ, str(val))
    winreg.CloseKey(k)


def install(verbose=True):
    import winreg
    H = winreg.HKEY_CURRENT_USER
    _rm_tree(H, KEY)

    _mk(H, KEY, {
        "MUIVerb": _menu_label(),
        "Icon": str(ICON_APP),
        "MultiSelectModel": "Player",
    })
    # 带 "%1"：菜单只知道当前这一个文件。多选时 Windows 会按
    # MultiSelectModel=Player 为每个文件各启动一次命令 —— 这不是 bug，
    # 程序内部做单实例，把后续进程的路径通过本地管道并进同一个窗口。
    #
    # **%1 必须带引号**：Windows 不会替我们加引号，路径里有空格
    # （比如 2026.5.28 2026年度…工作目标考核）时会被拆成两个参数，
    # 程序收到一个不存在的路径，报「没有匹配目录 / 文件不存在」。
    _mk(H, KEY + r"\command", {"": " ".join(
        [_q(_pyw()), _q(str(APP)), '"%1"'])})

    _notify()
    if verbose:
        cfg = core.load_config()
        print(t("cli.menu.installed", key=KEY))
        print(t("cli.menu.root", root=cfg["root"]))
        print(t("cli.menu.usage"))

def remove(verbose=True):
    import winreg
    _rm_tree(winreg.HKEY_CURRENT_USER, KEY)
    _notify()
    if verbose:
        print(t("cli.menu.removed"))


def _notify():
    try:
        import ctypes
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    except Exception:
        pass


def check():
    import winreg
    H = winreg.HKEY_CURRENT_USER
    try:
        with winreg.OpenKey(H, KEY) as k:
            print(t("cli.menu.ok", key=KEY))
            for name in ("MUIVerb", "Icon"):
                try:
                    v, _ = winreg.QueryValueEx(k, name)
                    print(f"    {name} = {v}")
                except FileNotFoundError:
                    print(f"    {name} = " + t("cli.menu.unset"))
    except FileNotFoundError:
        print(t("cli.menu.not_installed"))
        return
    try:
        with winreg.OpenKey(H, KEY + r"\command") as k:
            cmd, _ = winreg.QueryValueEx(k, "")
            print("    command =", cmd)
            # %1 必须被引号包住，否则带空格的路径会被拆成两个参数
            if "%1" in cmd and '"%1"' not in cmd and "'%1'" not in cmd:
                print("    ** WARNING: %1 没有引号 —— 路径含空格时会失败。"
                      "重新跑 python install_menu.py")
    except FileNotFoundError:
        print(t("cli.menu.cmd_missing"))


def test_verbs():
    """用 Shell COM 检查菜单里是否真的出现这一项。"""
    import subprocess
    ps = r'''
$tmp = Join-Path $env:TEMP "_pw_probe.txt"
Set-Content -Path $tmp -Value "x" -Encoding UTF8
$sh = New-Object -ComObject Shell.Application
$it = $sh.Namespace($env:TEMP).ParseName("_pw_probe.txt")
$hit = $false
foreach ($v in $it.Verbs()) { if ($v.Name -match "放入工作目录|Put to Work") { $hit = $true } }
Remove-Item $tmp -Force
if ($hit) { "FOUND" } else { "MISSING" }
'''
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    got = (out.stdout or "").strip()
    print((t("cli.menu.found") if got == "FOUND" else t("cli.menu.missing")))
    if got != "FOUND":
        print(t("cli.menu.missing_hint"))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    cfg = core.load_config()
    i18n.set_lang(i18n.resolve(cfg.get("lang", "auto")))
    if "--remove" in sys.argv:
        remove()
    elif "--check" in sys.argv:
        check()
    elif "--test" in sys.argv:
        test_verbs()
    else:
        install()


if __name__ == "__main__":
    main()
