# -*- coding: utf-8 -*-
"""map.py — build a Markdown map of the working folder. / 生成目录地图。

  python map.py            write to <app dir>/目录地图.md (or folder-map.md)
  python map.py --top 1    count top-level folders only
"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import i18n  # noqa: E402
from i18n import t  # noqa: E402


def scan(root, max_depth=2):
    rows = []
    for entry in sorted(os.scandir(str(root)), key=lambda e: e.name):
        if not entry.is_dir(follow_symlinks=False):
            continue
        if entry.name in core.SKIP_DIRS or entry.name.startswith("."):
            continue
        files = dirs = 0
        size = 0
        latest = 0.0
        try:
            for dirpath, dirnames, filenames in os.walk(entry.path):
                rel = os.path.relpath(dirpath, entry.path)
                d = 0 if rel == "." else rel.count(os.sep) + 1
                dirnames[:] = [x for x in dirnames
                               if not x.startswith(".") and not x.startswith("~$")]
                if d >= max_depth:
                    dirnames[:] = []
                if d > 0:
                    dirs += len(dirnames)
                for fn in filenames:
                    files += 1
                    try:
                        st = os.stat(os.path.join(dirpath, fn))
                        size += st.st_size
                        latest = max(latest, st.st_mtime)
                    except OSError:
                        pass
        except OSError:
            pass
        try:
            mt = entry.stat(follow_symlinks=False).st_mtime
        except OSError:
            mt = 0.0
        rows.append({"name": entry.name, "files": files, "dirs": dirs,
                     "size": size, "mtime": max(mt, latest)})
    rows.sort(key=lambda r: -r["mtime"])
    return rows


def main():
    cfg = core.load_config()
    i18n.set_lang(i18n.resolve(cfg.get("lang", "auto")))
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    root = Path(cfg["root"])
    name = "folder-map.md" if i18n.lang() == "en" else "目录地图.md"
    out = core.APPDIR / name
    depth = 1 if "--top" in sys.argv else 2

    t0 = time.time()
    rows = scan(root, depth)
    lines = [
        t("cli.map.head", root=root),
        "",
        t("cli.map.generated",
          time=time.strftime("%Y-%m-%d %H:%M"), n=len(rows)),
        "",
        t("cli.map.sorted"),
        "",
        t("cli.map.th"),
        "| --- | ---: | ---: | --- |",
    ]
    for r in rows:
        mt = (time.strftime("%Y-%m-%d", time.localtime(r["mtime"]))
              if r["mtime"] else "-")
        lines.append(f"| {r['name']} | {r['files']} | "
                     f"{core.human_size(r['size'])} | {mt} |")
    lines += [
        "",
        "---",
        "",
        t("cli.map.howto"),
        "",
        t("cli.map.step1"),
        t("cli.map.step2"),
        t("cli.map.step3"),
        "",
    ]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print(t("cli.map.ok", path=out, n=len(rows), sec=f"{time.time() - t0:.1f}"))


if __name__ == "__main__":
    main()
