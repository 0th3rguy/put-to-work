# -*- coding: utf-8 -*-
"""selftest.py — 不碰真实文件的端到端自测（用临时目录）。

  python selftest.py
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

PASS = 0
FAIL = 0


def check(title, cond, extra=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"✔ {title}")
    else:
        FAIL += 1
        print(f"✘ {title}  {extra}")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    tmp = Path(tempfile.mkdtemp(prefix="puttowork_test_"))
    src_dir = tmp / "src"
    dst_dir = tmp / "dst"
    src_dir.mkdir()
    dst_dir.mkdir()
    # 备份真实日志，测完还原
    real_log = core.LOG.read_text(encoding="utf-8") if core.LOG.exists() else ""
    core.LOG = tmp / "moves.jsonl"

    try:
        files = []
        for n in ("报告.txt", "表格.xlsx", "说明.docx"):
            p = src_dir / n
            p.write_text("x", encoding="utf-8")
            files.append(str(p))

        # 1. 正常移动
        res = core.do_move(files, dst_dir)
        check("移动 3 个文件",
              len([r for r in res if r[2]]) == 3,
              str(res))
        check("源文件已不在",
              not any(os.path.exists(f) for f in files))
        check("目标文件都在",
              all((dst_dir / Path(f).name).exists() for f in files))

        # 2. 同名冲突
        again = src_dir / "报告.txt"
        again.write_text("y", encoding="utf-8")
        core.do_move([str(again)], dst_dir)
        check("同名冲突自动加 (2)",
              (dst_dir / "报告 (2).txt").exists())

        # 3. 失败不中断
        res = core.do_move([str(src_dir / "不存在.txt")], dst_dir)
        check("失败被捕获且不中断",
              len(res) == 1 and not res[0][2] and "FileNotFoundError" in res[0][3],
              str(res))

        # 4. 撤销
        batches = core.group_batches(core.load_records())
        # 失败的那次不写日志（本来也没动过文件），所以只应有 2 批
        check("批次分组正确（失败不入日志）", len(batches) == 2, f"got {len(batches)}")

        ok, bad = core.undo_batch(batches[0][2])   # 最近一次 = 同名冲突那次
        check("撤销同名冲突那次", len(ok) == 1 and not bad, str(bad))
        # 撤销按 dst 的实际文件名还回去，所以叫「报告 (2).txt」
        check("改名后的文件已还回源目录",
              (src_dir / "报告 (2).txt").exists(),
              str([p.name for p in src_dir.iterdir()]))

        ok, bad = core.undo_batch(batches[1][2])   # 最初的 3 个文件
        check("撤销 3 个文件全部成功", len(ok) == 3 and not bad, str(bad))
        check("文件全部回到原位",
              all((src_dir / Path(f).name).exists() for f in files),
              str([p.name for p in src_dir.iterdir()]))

        # 5. 撤销遇同名不覆盖
        (dst_dir / "表格.xlsx").write_text("existing", encoding="utf-8")
        core.do_move([str(src_dir / "表格.xlsx")], dst_dir)
        check("二次移动改名成功", (dst_dir / "表格 (2).xlsx").exists())
        (src_dir / "表格.xlsx").write_text("back", encoding="utf-8")
        b2 = core.group_batches(core.load_records())[0]
        ok2, _bad2 = core.undo_batch(b2[2])
        check("撤销遇同名不覆盖（改成 表格 (3).xlsx 之类）",
              ok2 and ((src_dir / "表格 (2).xlsx").exists()
                       or (src_dir / "表格 (3).xlsx").exists()),
              str([p.name for p in src_dir.iterdir()]))

        # 6. 索引与搜索
        idx = core.Index(str(tmp))
        check("索引能建起来", len(idx.entries) >= 2, str(len(idx.entries)))
        hits = idx.search("dst")
        check("搜索能找到目标目录", any("dst" in h["rel"] for h in hits))

        # 7. 分层浏览与 scope 内搜索
        kids = idx.children(None)
        check("顶层有下级", len(kids) >= 1, str(len(kids)))
        if kids:
            e0 = kids[0]
            sub = idx.children(e0["rel"])
            check("children 只返回直接下级",
                  all(x["rel"].count(os.sep) == e0["rel"].count(os.sep) + 1
                      for x in sub), str([x["rel"] for x in sub]))
            if sub:
                kw = sub[0]["name"][:2]
                in_scope = idx.search(kw, scope=e0["rel"])
                check("scope 内搜索不越界",
                      all(x["rel"].startswith(e0["rel"] + os.sep)
                          for x in in_scope),
                      str([x["rel"] for x in in_scope]))

        # 8. 双语
        import i18n
        i18n.set_lang("zh")
        zh = i18n.t("app.title")
        i18n.set_lang("en")
        en = i18n.t("app.title")
        check("中英文案不同且都非空", zh and en and zh != en, f"{zh!r} / {en!r}")
        i18n.set_lang("zh")

        # 9. 带空格的文件夹（曾经踩过的坑：注册表 %1 没引号 → 路径被拆）
        sp_root = tmp / "带 空格 的目录"
        sp_root.mkdir()
        sp_src = sp_root / "2026.5.28 2026年度考核 考核细则"
        sp_src.mkdir()
        (sp_src / "细则.xls").write_text("x", encoding="utf-8")
        sp_dst = tmp / "目标 目录"
        sp_dst.mkdir()
        res = core.do_move([str(sp_src)], sp_dst)
        moved = sp_dst / sp_src.name
        check("带空格的文件夹能整体移走",
              res[0][2] and moved.is_dir()
              and (moved / "细则.xls").exists()
              and not sp_src.exists(), str(res))

        # 10. 注册表命令里 %1 必须带引号（引号缺失 = 空格路径必炸）
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Classes\AllFilesystemObjects"
                                r"\shell\PutToWork\command") as k:
                cmd, _ = winreg.QueryValueEx(k, "")
            check("注册表 %1 带引号", '"%1"' in cmd or "'%1'" in cmd, cmd)
        except FileNotFoundError:
            print("（跳过：菜单未安装）")

    finally:
        if real_log:
            core.LOG.write_text(real_log, encoding="utf-8")
        elif core.LOG.exists():
            core.LOG.unlink()
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    print(f"{'全部通过' if FAIL == 0 else f'{FAIL} 项失败'}（{PASS} 项成功，临时目录已清理）")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
