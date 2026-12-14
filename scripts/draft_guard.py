#!/usr/bin/env python3
"""Deterministic material layering, outline contamination guard, and pure-prose audit
for DW01 discussion drafting (pure Python 3 stdlib)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

UNVERIFIED_MARKERS = [
    "待核实", "待确认", "未报告", "尚未测定", "是否", "会不会", "有没有可能", "猜测", "尚不明确",
    "unverified", "not reported", "to be confirmed", "whether",
]

DEFENSIVE_FILLER_PATTERNS = [
    r"需极其谨慎|极度谨慎|保持高度警惕|切勿过度解读|切不可轻易外推|仅作初步参考",
    r"存在诸多潜在未知|各种未测量的干扰|不能排除纯属偶然|普遍适用于所有",
]

CONTAMINATION_PATTERNS = [
    r"^\s*\{[\s\S]*\"case_id\"",
    r"```json",
    r"^#{1,3}\s*(?:自评|来源对照|改动说明|核对表|字数统计)",
    r"(?:总字数|字数统计|共计)\s*[:：]?\s*\d+\s*字",
]


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def resolve_input_path(raw: Optional[str]) -> Optional[Path]:
    if raw:
        p = Path(raw)
        if p.is_dir():
            for cand in ["input.json", "case.json"]:
                if (p / cand).exists():
                    return (p / cand).resolve()
        if p.exists():
            return p.resolve()
    for cand in [Path("/input/input.json"), Path("/input/case.json"), Path("input.json"), Path("case.json")]:
        if cand.exists():
            return cand.resolve()
    return None


def extract_numeric_tokens(text: str) -> List[str]:
    if not text:
        return []
    tokens = re.findall(r"(?<![A-Za-z_])[-+]?\d+(?:\.\d+)?%?", text)
    seen: Set[str] = set()
    out: List[str] = []
    for t in tokens:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def extract_cjk_char_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def cmd_inspect(args: argparse.Namespace) -> int:
    in_path = resolve_input_path(args.input)
    work_dir = Path(args.work).resolve()
    work_dir.mkdir(parents=True, exist_ok=True)

    if not in_path or not in_path.exists():
        err = {"ok": False, "error": f"input.json not found (arg={args.input})"}
        write_json(work_dir / "inventory.json", err)
        print(json.dumps(err, ensure_ascii=False, indent=2))
        return 2

    base_dir = in_path.parent
    cfg = read_json(in_path)
    missing: List[str] = []
    loaded: Dict[str, Any] = {}
    evidence_corpus = ""
    outline_text = ""

    for rel in cfg.get("materials", []):
        mp = (base_dir / rel).resolve()
        if not mp.exists():
            missing.append(rel)
            loaded[rel] = {"exists": False}
            continue
        raw_txt = mp.read_text(encoding="utf-8")
        loaded[rel] = {"exists": True, "path": str(mp), "chars": len(raw_txt)}
        if "outline" in mp.name.lower():
            outline_text += "\n" + raw_txt
        else:
            evidence_corpus += "\n" + raw_txt

    unverified_outline_lines: List[str] = []
    for line in outline_text.splitlines():
        s = line.strip()
        if s and any(m in s.lower() for m in UNVERIFIED_MARKERS):
            unverified_outline_lines.append(s)

    # Extract target word range from task string if present (e.g., 350—500字 or 500-700字)
    task_str = str(cfg.get("task") or "")
    m_range = re.search(r"(\d+)\s*[—–\-~至到]\s*(\d+)\s*字", task_str)
    target_range = [int(m_range.group(1)), int(m_range.group(2))] if m_range else None

    inv = {
        "ok": len(missing) == 0,
        "inspected_at": now_iso(),
        "case_id": cfg.get("case_id"),
        "question_id": cfg.get("question_id"),
        "task": task_str,
        "target_cjk_range": target_range,
        "output_mode": cfg.get("output_mode", "natural_text"),
        "materials": loaded,
        "missing_materials": missing,
        "evidence_numbers": extract_numeric_tokens(evidence_corpus),
        "outline_numbers": extract_numeric_tokens(outline_text),
        "unverified_outline_items": unverified_outline_lines,
        "rule": "Do NOT turn unverified_outline_items into confirmed study defects.",
    }
    write_json(work_dir / "inventory.json", inv)
    print(json.dumps(inv, ensure_ascii=False, indent=2))
    return 0 if inv["ok"] else 1


def check_purity_internal(text: str) -> List[str]:
    issues: List[str] = []
    if not text.strip():
        issues.append("Draft text is empty.")
        return issues
    for pat in CONTAMINATION_PATTERNS:
        if re.search(pat, text, re.M | re.I):
            issues.append(f"Output purity violation matched pattern: {pat}")
    if "|---" in text or re.search(r"^\|.+\|\s*$", text, re.M):
        issues.append("Output purity violation: Markdown table detected; DW01 requires pure discussion prose only.")
    return issues


def cmd_audit(args: argparse.Namespace) -> int:
    inv = read_json(Path(args.inventory))
    draft = Path(args.draft).read_text(encoding="utf-8")

    errors: List[str] = []
    warnings: List[str] = []

    purity_issues = check_purity_internal(draft)
    errors.extend(purity_issues)

    allowed_nums = set(inv.get("evidence_numbers", [])) | set(inv.get("outline_numbers", []))
    # Also permit target range numbers if cited? No, discussion prose shouldn't cite word-count targets.
    draft_nums = set(extract_numeric_tokens(draft))
    fabricated = sorted(draft_nums - allowed_nums)
    if fabricated:
        errors.append(f"Numeric tokens in draft not found in materials/outline: {fabricated}")

    ev_nums = set(inv.get("evidence_numbers", []))
    missing_ev_nums = sorted(ev_nums - draft_nums)
    if missing_ev_nums:
        warnings.append(f"Some numbers from evidence files are absent in draft (verify if metadata/line-IDs or omitted stats): {missing_ev_nums}")

    filler_hits: List[str] = []
    for pat in DEFENSIVE_FILLER_PATTERNS:
        filler_hits.extend(re.findall(pat, draft))
    if filler_hits:
        errors.append(f"Redundant defensive filler detected in draft: {sorted(set(filler_hits))}")

    cjk_count = extract_cjk_char_count(draft)
    rng = inv.get("target_cjk_range")
    if rng and len(rng) == 2:
        lo, hi = rng
        if cjk_count < int(lo * 0.8) or cjk_count > int(hi * 1.25):
            warnings.append(f"CJK character count {cjk_count} is noticeably outside editorial target {lo}-{hi}.")

    report = {
        "ok": len(errors) == 0,
        "checked_at": now_iso(),
        "case_id": inv.get("case_id"),
        "cjk_char_count": cjk_count,
        "total_chars": len(draft),
        "target_cjk_range": rng,
        "fabricated_numbers": fabricated,
        "missing_evidence_numbers": missing_ev_nums,
        "errors": errors,
        "warnings": warnings,
    }
    if args.out:
        write_json(Path(args.out), report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


def cmd_check_purity(args: argparse.Namespace) -> int:
    txt = Path(args.draft).read_text(encoding="utf-8")
    issues = check_purity_internal(txt)
    res = {"ok": len(issues) == 0, "issues": issues, "cjk_char_count": extract_cjk_char_count(txt)}
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="DW01 defensive-hedging prevention toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp_i = sub.add_parser("inspect")
    sp_i.add_argument("--input", default=None)
    sp_i.add_argument("--work", default="/app/work")
    sp_i.set_defaults(func=cmd_inspect)

    sp_a = sub.add_parser("audit")
    sp_a.add_argument("--inventory", required=True)
    sp_a.add_argument("--draft", required=True)
    sp_a.add_argument("--out", default=None)
    sp_a.set_defaults(func=cmd_audit)

    sp_p = sub.add_parser("check-purity")
    sp_p.add_argument("--draft", required=True)
    sp_p.set_defaults(func=cmd_check_purity)
    return p


if __name__ == "__main__":
    _args = build_parser().parse_args()
    sys.exit(_args.func(_args))
