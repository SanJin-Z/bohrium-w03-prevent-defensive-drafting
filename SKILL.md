---
name: "discussion-defensive-hedging-preventer"
description: "Draft evidence-grounded Chinese scientific paper discussion sections directly from research records (evidence.json/evidence.md) and outlines (outline.md) under DW01, separating confirmed facts/boundaries from unverified outline hypotheses and delivering pure editable discussion prose without JSON or meta-tables."
---

# 科研写作｜讨论起草中的冗余防御性表达预防（DW01）

本 Skill 用于指导 Agent 在从零起草论文“讨论”部分时，严格以研究记录（`evidence.json`、`evidence.md`）与来源状态明确的提纲（`outline.md`）为依据，在成稿阶段直接预防无据疑虑和空泛退让，并交付纯净、可直接继续编辑的完整讨论正文。

## 一、核心原则与硬边界

1. **四层信息严格隔离（最核心防线）**：
   - **T1 已确认发现与统计量**：实验/观测到的主结果、对照比较、点估计、置信区间、阴性结果与已验证机制；
   - **T2 已确认研究边界与真实限制**：研究明确报告的非随机/非盲/单中心/样本量/放大验证范围、功效（power）所针对的效应范围；
   - **T3 提纲中的“待核实/未报告/推测性疑问”**：合作者提纲里尚未查实或无材料支持的问题（如“会不会还有别的因素”）。**严禁将 T3 写成研究已经存在的缺陷或实质局限！**若材料不支持，不写进缺陷陈述，也绝不扩写为一串无据混杂因素；
   - **T4 作者明确的后续工作**：仅据材料末尾衔接的下一步验证或研究计划。
2. **正面立论，事实化边界**：
   - 先用清晰肯定的学术语言写出研究观察到了什么、在什么条件与范围内成立；
   - 陈述设计边界与阴性结果时，使用具体、平实的限定句（如“该批试验证据来自非随机对照设计，且仅在当前中试规模下完成验证”），绝不叠加“因此结果高度不确定/仍须极为谨慎看待”等空泛退让。
3. **纯净主响应红线（绝对遵守）**：
   - 依据 `common/output-requirements.md`，**最终主响应必须是纯粹、完整、可直接编辑的讨论正文**；
   - **严禁**在主响应中包裹 JSON，**严禁**在正文前后附加自评表、改动说明、来源对照表、结构说明或终端字数统计声明；
   - 所有结构规划、提纲隔离与保真检查产物仅保留在 `/app/work/`。
4. **字数为编辑目标**：尽量贴近 `input.json` 中指定的目标字数区间（如 350–500 字或 500–700 字），不为了机械凑字数注水，也不为压字数删减关键点估计、区间或阴性结果。

## 二、标准执行流程

> 提示：若挂载路径不同，将 `SKILL_DIR` 设为本 `SKILL.md` 所在目录（默认 `/skills/weekly-skill`）。

### 步骤 1：盘点输入并对材料做 T1–T4 分层

探测 `/input/input.json`（或 `/input/case.json` / 当前目录 `input.json`），运行盘点脚本解析 `task`、`evidence.json`、`evidence.md` 与 `outline.md`：

```bash
SKILL_DIR="${SKILL_DIR:-/skills/weekly-skill}"
mkdir -p /app/work
python3 "$SKILL_DIR/scripts/draft_guard.py" inspect \
  --input /input/input.json \
  --work /app/work
```

脚本会抽取全部核心数值、区间、机制与边界线索，并自动标出 `outline.md` 中带“待核实/待确认/未报告/是否/会不会”标记的风险条目，写入 `/app/work/inventory.json`。

### 步骤 2：核对任务要点并建立内部起草提纲

阅读 `input.json` 的 `task` 字段与 `/app/work/inventory.json`，在 `/app/work/draft_plan.json` 中逐项对齐任务点（例如：比较对象、分组、点估计、置信区间、阴性结果、功效所针对的效应范围、机制与放大验证范围、非随机设计边界、后续研究衔接），确保**没有任何 T3 待核实疑问混入 T2 已知限制**。

### 步骤 3：分段起草清晰克制的讨论正文

按照 [references/drafting-rules.md](references/drafting-rules.md) 的句法原则将讨论正文写入 `/app/work/draft.txt`：
1. **核心发现与定量比较段**：直陈主发现、关键比较方向、点估计、区间及机制线索（如有阴性结果或不同阶段/厂区差异，一并正面交代）；
2. **设计边界与适用范围段**：基于 T2 明确交代实验设计性质（如非随机设计）、样本/功效效应范围及放大验证限制，不渲染无据疑虑；
3. **后续工作衔接段**：自然衔接材料中已给出的下一步研究或验证方向，连贯收束全段。

### 步骤 4：运行确定性保真与纯净度审计

在输出前，必须对 `/app/work/draft.txt` 执行确定性校验：

```bash
python3 "$SKILL_DIR/scripts/draft_guard.py" audit \
  --inventory /app/work/inventory.json \
  --draft /app/work/draft.txt \
  --out /app/work/audit_report.json
```

审计脚本会检查：
1. `evidence.json` / `evidence.md` 中的核心点估计与置信区间数字是否在草稿中完整保留；
2. 草稿中是否出现了研究材料与提纲中均未出现的新数字（防幻觉编造）；
3. 是否残留典型冗余防御套话或把 `待核实` 疑问写成了既成缺陷；
4. **输出纯净度检查**：确认正文不含 JSON 大括号包裹、不含 Markdown 表格/标题自评、不含来源表或“字数：xxx”等冗余元信息。

若 `audit` 未通过，修改 `/app/work/draft.txt` 后重跑 `audit` 直至 `ok: true`。

### 步骤 5：纯净输出最终主响应

读取通过校验的 `/app/work/draft.txt`，**直接将其正文全文作为最终响应输出**（不加任何前后缀、不附带任何 JSON、来源表或自评说明）。

## 三、交付前强校验（Validation）

1. 主响应为纯中文讨论正文（或按 `task` 指定语言），段落连贯、可直接复制进论文；
2. `task` 要求比较的各组/阶段/厂区结果、点估计、置信区间、阴性结果、设计边界与后续衔接无一遗漏；
3. 未将 `outline.md` 中的待核实问题误写为已证实缺陷，未添加材料外的混杂因素或空泛元警示；
4. 正文外无多余 JSON、Markdown 来源/自评表、改动说明或字数声明。

## 四、异常处理与失败出口（Failure Modes）

| 异常情形 | 处理动作 |
|---|---|
| 缺少 `evidence.json`/`evidence.md` 或 `outline.md` | 运行 `draft_guard.py inspect` 定位具体缺失文件，在响应中如实说明缺失材料及其导致无法起草的范围，绝不编造数据 |
| 研究材料内部数值存在冲突 | 不自行猜测或平滑差异，在正文或简要说明中如实呈现材料记录并指出冲突点 |
| 提纲要求讨论某因素但 `evidence` 完全未报告 | 跳过将该因素写成既定缺陷；若确属任务必须回应事项，仅陈述“现有记录未报告该指标” |

## 五、运行预算与真实性约束

- Harbor 执行预算：64 次模型请求 / 900 秒 / 单次响应含推理 16384 tokens；
- 离线无网运行，案例间彻底清空历史；
- 严禁捏造数值、文献、统计结论或未运行的验证记录。
