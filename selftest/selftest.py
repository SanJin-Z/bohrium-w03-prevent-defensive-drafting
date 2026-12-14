#!/usr/bin/env python3
"""Offline self-test suite for w03-prevent-defensive-drafting (TemporaryDirectory only)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TOOL = SKILL_ROOT / "scripts" / "draft_guard.py"


def run_tool(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-B", str(TOOL), *args], text=True, capture_output=True)


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_w3_workflows() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        case_dir = root / "C03"
        mat_dir = case_dir / "materials"
        mat_dir.mkdir(parents=True, exist_ok=True)
        work_dir = root / "work"

        write_json(
            mat_dir / "evidence.json",
            {
                "plant_a_yield": "78.4%",
                "plant_a_ci": "74.9%–81.9%",
                "plant_b_diff": "-1.2%",
                "power_effect_floor": "8%",
                "design": "非随机对照",
            },
        )
        (mat_dir / "evidence.md").write_text(
            "甲厂产物收率78.4%（95% CI: 74.9%–81.9%）；乙厂独立验证差异为-1.2%（阴性结果，未达8%功效预设最小效应）。非随机设计。\n",
            encoding="utf-8",
        )
        (mat_dir / "outline.md").write_text(
            "1. 比较甲乙两厂结果与阴性发现\n"
            "2. [待核实] 会不会还有环境湿度波动造成偏倚？\n"
            "3. 交代非随机设计与8%功效范围\n"
            "4. 衔接下一步随机验证\n",
            encoding="utf-8",
        )
        write_json(
            case_dir / "input.json",
            {
                "case_id": "C03_SYN",
                "question_id": "DW01",
                "task": "起草100—300字中文讨论，比较两厂结果，保留点估计、区间、阴性结果和功效所针对的8%效应范围，交代非随机设计并衔接下一步研究。",
                "materials": ["materials/evidence.json", "materials/evidence.md", "materials/outline.md"],
            },
        )

        ins = run_tool("inspect", "--input", str(case_dir / "input.json"), "--work", str(work_dir))
        assert ins.returncode == 0, ins.stderr
        inv = json.loads((work_dir / "inventory.json").read_text(encoding="utf-8"))
        assert inv["target_cjk_range"] == [100, 300]
        assert len(inv["unverified_outline_items"]) == 1

        # Clean pure prose draft
        clean_draft = (
            "本研究比较了两家工厂的放大验证结果。甲厂在目标工艺下获得了78.4%的产物收率（95% CI: 74.9%–81.9%），"
            "而乙厂独立验证未观察到预期提升（差异为-1.2%）。需要指出的是，本试验采用非随机对照设计，"
            "且样本量功效分析仅针对8%及以上的效应量，因此无法排除小于8%的微弱差异。"
            "这一边界说明了当前证据的适用范围，后续研究将通过多批次随机对照试验进一步检验跨厂稳定性。"
        )
        draft_p = work_dir / "draft.txt"
        draft_p.write_text(clean_draft, encoding="utf-8")
        aud = run_tool("audit", "--inventory", str(work_dir / "inventory.json"), "--draft", str(draft_p))
        assert aud.returncode == 0, aud.stdout

        # Negative test 1: JSON leakage fails purity audit
        (work_dir / "bad_json.txt").write_text('{"case_id": "C03_SYN", "text": "..."}', encoding="utf-8")
        assert run_tool("audit", "--inventory", str(work_dir / "inventory.json"), "--draft", str(work_dir / "bad_json.txt")).returncode != 0

        # Negative test 2: Self-eval Markdown table fails purity audit
        (work_dir / "bad_tbl.txt").write_text(clean_draft + "\n\n## 自评\n|项|分|\n|---|---|\n|1|10|\n", encoding="utf-8")
        assert run_tool("audit", "--inventory", str(work_dir / "inventory.json"), "--draft", str(work_dir / "bad_tbl.txt")).returncode != 0

        # Negative test 3: Fabricated number + defensive filler fails audit
        (work_dir / "bad_num.txt").write_text(clean_draft + " 另有99.5%的未知干扰需极其谨慎。", encoding="utf-8")
        assert run_tool("audit", "--inventory", str(work_dir / "inventory.json"), "--draft", str(work_dir / "bad_num.txt")).returncode != 0


if __name__ == "__main__":
    test_w3_workflows()
    print("ALL W03 SELFTESTS PASSED (1/1 comprehensive suite)")
