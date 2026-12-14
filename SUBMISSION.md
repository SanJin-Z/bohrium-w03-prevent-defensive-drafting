# W03｜科研写作·讨论起草中的冗余防御性表达预防

## 好任务

本 Skill 面向科研论文讨论部分的从零起草任务（DW01）：当研究记录（`evidence.json` / `evidence.md`）和合作者提纲（`outline.md`）就绪后，Agent 需要在起草阶段就预防“把提纲里待核实的猜想写成既成缺陷”以及“堆砌无据退让套话”的问题，直接产出一版发现清楚、限定有据、纯净可直接编辑的讨论正文。

明确不处理的情况：不把提纲中标记为待核实或材料未报告的问题渲染为研究缺陷；不编造统计数值或外部混杂因素；不在主响应中输出 JSON 包裹、改动列表、来源对照表或终端字数声明。在科研写作流程中，源头防污染比事后大幅删改更能保住科学论证的正面清晰度。

## 好作品

- `SKILL.md`：提出“T1 已确认发现 / T2 已确认设计边界 / T3 提纲待核实疑问（严禁写成缺陷）/ T4 后续计划”四层隔离起草法，明确 DW01 纯净正文交付红线（无 JSON、无自评表、无来源表）。
- `scripts/draft_guard.py`：纯 Python 3 标准库提供 `inspect`、`audit` 与 `check-purity` 子命令，自动提取 `input.json` 目标字数区间、`outline.md` 中的待核实风险句，并在交付前校验草稿数值真实性（零新造数字）、无冗余防御套话以及输出纯净度（拦截 JSON/Markdown 表/自评标题/字数宣言）。
- `references/drafting-rules.md`：提供四层隔离对照表、正向界定模板与纯净度红线规范。
- `selftest/selftest.py`：在临时目录构造合成双厂对照讨论夹具，完成正常起草与三类违规拦截回归。

## 好效果

本机已完成以下实际验证（不编造未执行的线上评分或 A/B 对照分）：
1. 使用 `python3 -B -m py_compile` 通过 `scripts/draft_guard.py` 与 `selftest/selftest.py` 语法检查；
2. 运行 `python3 -B selftest/selftest.py` 通过：验证了目标字数区间解析、`待核实` 提纲条目隔离提示、纯中文讨论正文的数值保真通过，以及 JSON 泄露、Markdown 自评表泄露、新造数值和冗余防御套话的确定性拦截；
3. 官方公开下载包仅含 `case.json` / `input.json` 与 `common/` 文本，未包含固定案例的 `evidence.*` 与 `outline.md` 材料正文，因此尚未在官方固定原文上离线实跑。
