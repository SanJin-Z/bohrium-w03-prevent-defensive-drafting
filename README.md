# W03｜讨论起草中的冗余防御性表达预防（DW01）

面向从研究记录与提纲直接起草科研论文讨论部分的 Skill，通过四层信息隔离防止提纲未核实疑问污染研究局限，并确保交付纯净可直接编辑的中文讨论正文。

## 目录结构

- `SKILL.md`：Skill 主入口与 T1–T4 四层隔离起草流程
- `scripts/draft_guard.py`：纯 Python 3 标准库 CLI（`inspect`、`audit`、`check-purity`）
- `references/drafting-rules.md`：素材分层与正向写作规范
- `selftest/selftest.py`：临时目录离线自测脚本
- `SUBMISSION.md` / `GITHUB_URL.txt`：参赛说明与公开仓库索引
