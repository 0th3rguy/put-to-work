# 放入工作目录 · Put to Work

**选中文件 → 右键 → 打两个词 → 回车，文件就进了该去的项目目录。**

给「按项目 / 按事由」建目录的人写的。市面上那些按扩展名、按日期自动分类的工具，
在你这种 `D:\Work\2026年专项\` 和 `D:\Work\预算\` 并排的目录结构上，几乎一定会分错。
这个工具不做规则匹配 —— 它让你用两三个字选中目录，并记住你常用的那几个。

> English: [`README.en.md`](README.en.md) ｜ 中英对照: [`README.md`](README.md)

---

## 界面

![screenshot](assets/screenshot-zh.png)

---

## 功能

| | |
|---|---|
| **右键一级菜单** | 文件和文件夹上都有（用 `AllFilesystemObjects\shell`，不只是 `*\shell`） |
| **中文 + 拼音搜索** | `ys` / `yùsuàn` / `预算` 都能找到 `预算` |
| **模糊猜目录** | 读文件名，自动预选最可能的目录，猜对直接回车 |
| **鼠标分层浏览** | 点行身＝移入，点行尾 `›`＝进下一层 |
| **直接放进根目录** | 固定首行「放到 D:\Work（根目录）」，不进任何子文件夹 |
| **一键撤销** | 每次移动都有流水，可精确撤回，同名文件绝不覆盖 |
| **中英双语** | 中文 / English / 跟随系统，设置里随时切 |
| **工作目录可指定** | 不写死在代码里 |
| **单实例** | 多选不会蹦出五个一样的窗口 |
| **纯本地** | 无网络、无后台常驻、无遥测 |

---

## 安装

需要 **Windows 10/11** + **Python 3.9 以上**。

```powershell
git clone https://github.com/<你的用户名>/put-to-work.git
cd put-to-work
pip install -r requirements.txt
python install_menu.py          # 注册右键菜单（只写 HKCU）
```

然后选中任意文件 → 右键 → **放入工作目录**（菜单文字跟随界面语言，英文界面下显示 Put to Work）。

不需要管理员权限，所有注册表写入都在 `HKCU`。

卸载右键菜单：

```powershell
python install_menu.py --remove
```

---

## 用法

1. 资源管理器里选中文件或文件夹（可多选）
2. 右键 → **放入工作目录**
3. 打两三个字 → **回车**

列表每一行有**两个点击区**：

```
┌──────────────────────────────────────────────┐
│ 📁 预算                           3 次  › │
│    D:\Work                                │
└──────────────────────────────────────────────┘
     ↑ 点任意位置＝移入这里      ↑ 点这里＝进下一层
```

| 想做的事 | 怎么操作 |
|---|---|
| 移入这个目录 | 点行的任意位置（`›` 以外） |
| 进下一层看子目录 | 点行尾的 `›` |
| 回上一层 | 点搜索框下方路径 `D:\Work › 预算`，点哪段回哪段 |
| 直接放进根目录 | 点固定首行「放到 D:\Work（根目录）」 |
| 只看不动 | 选中后按 `Ctrl+Enter` 或点「打开」 |
| 撤销上一次 | 右上角「撤销上一次」 |

键盘：`↑↓` 选择 · `Enter` 移入 · `Ctrl+Enter` 打开 · `Ctrl+N` 新建目录 · `Esc` 取消。

> 只有**行尾有 `›`** 的目录才代表下面还有子目录。没有 `›` 的是最末一层，点整行直接移入。

---

## 配置

点界面里的 **设置**，或运行：

```powershell
python settings.pyw
```

| 设置项 | 说明 |
|---|---|
| **界面语言** | `中文` / `English` / 跟随系统。切换后界面和右键菜单文字都立即变，并记住 |
| **工作目录根** | 任意目录，默认 `%USERPROFILE%\Work` |
| **首屏列出常用目录** | 搜索框为空时显示几个最常用的 |
| **点常用目录直接移入** | 默认关闭（更安全：只预选，再按回车确认） |

配置存在脚本旁边的 `config.json`。

---

## 命令行

```powershell
python undo.py --last      # 撤销最近一次
python undo.py             # 列出最近 15 次，选编号撤销
python undo.py --list      # 只看列表

python map.py              # 生成 Markdown 目录地图
python install_menu.py --check   # 注册表项在不在
python install_menu.py --test    # 菜单里是否真的出现（Shell COM 验证）
python selftest.py               # 17 项自测，全在临时目录里跑
```

---

## 实现要点

- **每次启动重建索引**（3 层、约 1900 个目录、**0.4 秒**），所以刚新建的目录立刻能搜到，不会出现缓存过期。
- 拼音用 `pypinyin` 现算，不预生成缓存文件。
- 搜索打分：完全匹配 > 前缀 > 拼音首字母前缀 > 全拼前缀 > 包含 > 子序列，再按使用次数和层级微调。
- 猜目录**只看汉字**，先剥日期串（`2026年11月`），再过一遍停用词表（`文件/报告/台账/汇总/个人/部门…`）——
  否则 `某某情况报告.docx` 会被拖进某个真叫「某某情况报告」的深层目录。
- 右键是**单个菜单项**，不是级联子菜单 —— 三种级联写法在 Win10 26300 上全部失败，
  详见 [README.en.md 的这一节](README.en.md#why-a-single-menu-item-and-not-a-cascading-submenu)。
- 移动用 `shutil.move`，同盘是 rename（瞬间完成），跨盘自动退化为复制+删除。

---

## 常见问题

**Q: 右键菜单里看不到？**
先跑 `python install_menu.py --test`。返回 `FOUND` 说明注册表没问题，是 Explorer 没刷新 ——
注销重登或重启 explorer.exe。如果返回 `MISSING`，检查 `install_menu.py --check` 里的 command 是否指向了存在的 `pythonw.exe`。

**Q: 装到别的 Python 上？**
设环境变量 `PUT_TO_WORK_PY=C:\your\python\pythonw.exe`，再跑 `python install_menu.py`。

**Q: 为什么不用 `*\shell`？**
`*\shell` 只对文件生效，**文件夹上不会出现这一项**。要用 `AllFilesystemObjects\shell`。

---

## 许可

MIT，见 [LICENSE](LICENSE)。
