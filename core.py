# -*- coding: utf-8 -*-
"""core.py — 「放入工作目录」的共用内核：配置 / 索引 / 搜索 / 猜目录 / 移动 / 撤销记录。

GUI（app.pyw）、设置（settings.pyw）、撤销（undo.py）、目录地图（map.py）、
右键菜单安装（install_menu.py）都从这里取逻辑。
"""
import json
import os
import re
import shutil
import time
import uuid
from pathlib import Path

APPDIR = Path(__file__).resolve().parent
CONFIG = APPDIR / "config.json"
LOG = APPDIR / "moves.jsonl"
USAGE = APPDIR / "usage.json"
ASSETS = APPDIR / "assets"

DEFAULTS = {
    # 默认放用户目录下的 Work；第一次打开时可在设置里改成任意位置
    "root": str(Path.home() / "Work"),
    "max_depth": 3,
    "menu_count": 8,          # 窗口首屏列几个常用目录
    "quick_move": False,      # True = 点常用目录直接移入，不弹窗
    "lang": "auto",           # "zh" | "en" | "auto"（跟随系统）
    "last_dir": "",
}

SKIP_DIRS = {"$RECYCLE.BIN", "System Volume Information", "node_modules", ".git"}
CLIP = APPDIR / "inbox.clip"       # 单实例：把多选路径攒起来

_YEAR_RE = re.compile(r"(?:19|20)\d{2}")
_DATE_RE = re.compile(
    r"\d{2,4}\s*[年.\-_/]\s*\d{0,2}\s*[月.\-_/]?\s*\d{0,2}\s*[日号]?")
_CN_RE = re.compile(r"[\u4e00-\u9fa5]")
_CN_DROP = re.compile(r"[年月日号第]")

# 这些词在文件名和目录名里都太常见，拿来当匹配依据只会把结果带偏
_STOP = (
    "文件", "表格", "报告", "记录", "清单", "名单", "台账", "汇总", "统计",
    "材料", "资料", "文档", "说明", "通知", "方案", "计划", "总结", "情况",
    "工作", "相关", "附件", "副本", "最终", "最新", "初稿", "版本", "模板",
    "关于", "以上", "以下", "进行", "有关", "以及", "一个", "我们",
    "个人", "部门", "单位", "公司", "领导", "上级", "日常", "综合",
)


# ------------------------------------------------------------------ 配置
def load_config():
    cfg = dict(DEFAULTS)
    try:
        with open(CONFIG, "r", encoding="utf-8") as f:
            cfg.update(json.load(f) or {})
    except Exception:
        pass
    return cfg


def save_config(cfg):
    tmp = CONFIG.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
    os.replace(tmp, CONFIG)


def root():
    return Path(load_config()["root"])


# ------------------------------------------------------------------ io
def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def human_size(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024.0
    return "?"


# --------------------------------------------------------------- index
def build_index(base, max_depth=3):
    """[(abs_path, rel_path, name, depth)]，只收目录。"""
    base_s = str(base)
    out = []
    for dirpath, dirnames, _files in os.walk(base_s):
        rel = os.path.relpath(dirpath, base_s)
        depth = 0 if rel == "." else rel.count(os.sep) + 1
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIRS and not d.startswith(".")
                       and not d.startswith("~$")]
        if depth >= max_depth:
            dirnames[:] = []
        if depth == 0:
            continue
        out.append((dirpath, rel, os.path.basename(dirpath), depth))
    return out


def pinyin_keys(name):
    """(全拼, 首字母)，失败返回 ('', '')。"""
    try:
        from pypinyin import lazy_pinyin, Style
    except Exception:
        return "", ""
    try:
        full = "".join(lazy_pinyin(name, errors="default")).lower()
        ini = "".join(lazy_pinyin(name, style=Style.FIRST_LETTER,
                                  errors="default")).lower()
        return full, ini
    except Exception:
        return "", ""


def _is_subseq(needle, hay):
    it = iter(hay)
    return all(c in it for c in needle)


def _lcs(a, b):
    """最长公共子串。"""
    if not a or not b:
        return ""
    prev = [0] * (len(b) + 1)
    best, end = 0, 0
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best, end = cur[j], i
        prev = cur
    return a[end - best:end]


class Index:
    def __init__(self, base=None):
        cfg = load_config()
        self.base = Path(base) if base else Path(cfg["root"])
        self.max_depth = int(cfg.get("max_depth", 3))
        self.usage = load_json(USAGE, {}) or {}
        self.entries = []
        self.reload()

    def reload(self):
        raw = build_index(self.base, self.max_depth)
        out = []
        for abs_path, rel, name, depth in raw:
            full, ini = pinyin_keys(name)
            out.append({
                "abs": abs_path, "rel": rel, "name": name, "depth": depth,
                "full": full, "ini": ini, "low": name.lower(),
                "use": int(self.usage.get(rel, 0)),
            })
        self.entries = out
        # 哪些目录还有下级 —— 用于在行尾画「›」，让鼠标能点进去
        parents = {os.path.dirname(e["rel"]) for e in out}
        parents.discard("")
        for e in out:
            e["kids"] = e["rel"] in parents
        self.has_kids = parents
        return out

    def children(self, scope):
        """scope 的直接下级（scope 为 None 时返回一级目录）。"""
        if not scope:
            return self.top_level()
        want = scope.count(os.sep) + 1
        rows = [e for e in self.entries
                if e["rel"].count(os.sep) == want
                and e["rel"].startswith(scope + os.sep)]
        rows.sort(key=lambda e: (-e["use"], -self._mtime(e), e["name"]))
        return rows

    def top_level(self, limit=None):
        """一级目录，按使用次数 + 最近改动排序。"""
        rows = [e for e in self.entries if e["depth"] == 1]
        rows.sort(key=lambda e: (-e["use"], -self._mtime(e), e["name"]))
        return rows[:limit] if limit else rows

    # ---------------------------------------------------------- search
    def search(self, q, limit=400, scope=None):
        """scope 给定时只在该目录子树里找；空查询返回它的直接下级。"""
        q = (q or "").strip().lower()
        if not q:
            return self.children(scope)[:limit]

        pool = self.entries
        if scope:
            prefix = scope + os.sep
            pool = [e for e in self.entries if e["rel"].startswith(prefix)]
        scored = []
        for e in pool:
            s = self._score(q, e)
            if s > 0:
                scored.append((s, e))
        scored.sort(key=lambda t: (-t[0], t[1]["depth"], t[1]["name"]))
        return [e for _s, e in scored[:limit]]

    def _mtime(self, e):
        try:
            return os.stat(e["abs"]).st_mtime
        except OSError:
            return 0.0

    @staticmethod
    def _score(q, e):
        n, full, ini = e["low"], e["full"], e["ini"]
        base = 0.0
        if n == q:
            base = 120.0
        elif n.startswith(q):
            base = 100.0
        elif ini and ini.startswith(q):
            base = 94.0
        elif full and full.startswith(q):
            base = 88.0
        elif q in n:
            base = 80.0
        elif ini and q in ini:
            base = 70.0
        elif full and q in full:
            base = 66.0
        elif len(q) >= 2 and _is_subseq(q, n):
            base = 50.0
        elif len(q) >= 2 and ini and _is_subseq(q, ini):
            base = 46.0
        else:
            return 0.0
        return base + min(e["use"], 10) * 3.0 - e["depth"] * 3.0

    # ------------------------------------------------------------ guess
    def guess(self, filename):
        """按文件名猜目标目录，返回 (entry, 命中词) 或 (None, '')。只看汉字。"""
        stem = os.path.splitext(filename)[0]
        stem_years = set(_YEAR_RE.findall(stem))
        clean = _DATE_RE.sub(" ", stem)
        for w in _STOP:
            clean = clean.replace(w, "|")
        cn_stem = _CN_DROP.sub("", "".join(_CN_RE.findall(clean)))
        if len(cn_stem) < 2:
            return None, ""
        stem_chars = set(cn_stem)

        best, best_hit, best_score = None, "", 0.0
        for e in self.entries:
            name_cn = _CN_DROP.sub("", "".join(_CN_RE.findall(e["name"])))
            if len(name_cn) < 2:
                continue
            matched = set(name_cn) & stem_chars
            if len(matched) < 2:
                continue
            coverage = len(matched) / len(name_cn)
            longest = len(_lcs(name_cn, cn_stem))
            # 最长公共子串本身如果落在停用词上，这条匹配没有意义
            if longest and _lcs(name_cn, cn_stem) in _STOP:
                longest = 0
            score = (coverage * 16 + longest * 1.2
                     + min(e["use"], 10) * 1.2 - e["depth"] * 4.0
                     - len(name_cn) * 0.3)
            dir_years = set(_YEAR_RE.findall(e["name"]))
            if dir_years and stem_years and not (dir_years & stem_years):
                score -= 6
            if score > best_score:
                best, best_hit, best_score = e, _lcs(name_cn, cn_stem), score
        if best_score < 5:
            return None, best_hit
        return best, best_hit

    # ------------------------------------------------------------- move
    def bump(self, rel):
        self.usage[rel] = int(self.usage.get(rel, 0)) + 1
        save_json(USAGE, self.usage)
        for e in self.entries:
            if e["rel"] == rel:
                e["use"] = self.usage[rel]
                break


def unique_dest(dest_dir, name):
    dest = Path(dest_dir) / name
    if not dest.exists():
        return dest
    stem, suf = os.path.splitext(name)
    for i in range(2, 10000):
        cand = Path(dest_dir) / f"{stem} ({i}){suf}"
        if not cand.exists():
            return cand
    return Path(dest_dir) / f"{stem} ({uuid.uuid4().hex[:6]}){suf}"


def do_move(files, dest_dir):
    """返回 [(src, dst, ok, err)]，逐条写入 moves.jsonl，失败不中断。"""
    op = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    results = []
    with open(LOG, "a", encoding="utf-8") as log:
        for src in files:
            src = Path(src)
            try:
                dst = unique_dest(dest_dir, src.name)
                shutil.move(str(src), str(dst))
                rec = {
                    "op": op,
                    "t": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "src": str(src), "dst": str(dst),
                    "dir": str(dest_dir),
                }
                log.write(json.dumps(rec, ensure_ascii=False) + "\n")
                log.flush()
                results.append((str(src), str(dst), True, ""))
            except Exception as ex:  # noqa: BLE001
                results.append((str(src), "", False, f"{type(ex).__name__}: {ex}"))
    return results


# ----------------------------------------------------------- undo log
def load_records():
    recs = []
    if not LOG.exists():
        return recs
    with open(LOG, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                recs.append(json.loads(line))
            except Exception:
                continue
    return recs


def rewrite(recs):
    tmp = LOG.with_suffix(".jsonl.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, LOG)


def group_batches(recs):
    """按 op 分组，返回 [(label, dir, [recs])]，最近的在前。"""
    order, buckets = [], {}
    for r in recs:
        key = r.get("op") or (r.get("t", "")[:19] + "|" + r.get("dir", ""))
        if key not in buckets:
            buckets[key] = []
            order.append(key)
        buckets[key].append(r)
    out = []
    for key in reversed(order):
        items = buckets[key]
        out.append((items[0].get("t", ""), items[0].get("dir", ""), items))
    return out


def undo_batch(items):
    ok, bad = [], []
    for r in items:
        src, dst = r.get("src"), r.get("dst")
        try:
            if not dst or not Path(dst).exists():
                bad.append((dst, "目标已不存在（可能已被手工移动）"))
                continue
            back = unique_dest(Path(src).parent, Path(dst).name)
            Path(src).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(dst, str(back))
            ok.append((dst, str(back)))
        except Exception as ex:  # noqa: BLE001
            bad.append((dst, f"{type(ex).__name__}: {ex}"))
    moved = {d for d, _ in ok}
    rewrite([r for r in load_records() if r.get("dst") not in moved])
    return ok, bad
