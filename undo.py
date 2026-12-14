# -*- coding: utf-8 -*-
"""undo.py — undo moves made by "Put to Work".

  python undo.py            list the last 15 operations, pick one by number
  python undo.py --last     undo the most recent one
  python undo.py --list     list only, change nothing

Undo = move files from dst back to src using moves.jsonl. If a file with the
same name already exists at the original location, a " (2)" suffix is appended
— existing files are never overwritten. Shares core.py with the GUI.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import i18n  # noqa: E402
from i18n import t  # noqa: E402


def main():
    cfg = core.load_config()
    i18n.set_lang(i18n.resolve(cfg.get("lang", "auto")))
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    recs = core.load_records()
    if not recs:
        print(t("cli.undo.none"))
        return

    batches = core.group_batches(recs)      # most recent first
    if "--list" in sys.argv:
        pick = []
    elif "--last" in sys.argv:
        pick = [0]
    else:
        print(t("cli.undo.list_head"))
        for i, (tm, d, items) in enumerate(batches[:15]):
            names = ", ".join(os.path.basename(x["src"]) for x in items[:3])
            more = t("cli.undo.more", n=len(items)) if len(items) > 3 else ""
            print(f"  [{i:>2}] {tm}  ->  {d}")
            print(f"       {names}{more}")
        print()
        raw = input(t("cli.undo.pick")).strip()
        if not raw:
            print(t("cli.undo.cancelled"))
            return
        try:
            pick = [int(raw)]
        except ValueError:
            print(t("cli.undo.bad_number"))
            return

    for i in pick:
        if not (0 <= i < len(batches)):
            print(t("cli.undo.no_such", i=i))
            continue
        tm, d, items = batches[i]
        print(t("cli.undo.doing", t=tm, dir=d))
        ok, bad = core.undo_batch(items)
        for dst, back in ok:
            print(f"  OK  {os.path.basename(dst)}  ->  {back}")
        for dst, err in bad:
            print(f"  FAIL {dst}: {err}")
        print(t("cli.undo.done", ok=len(ok), bad=len(bad)))

    if "--list" in sys.argv:
        print(t("cli.undo.summary", n=len(recs), ops=len(batches)))


if __name__ == "__main__":
    main()
