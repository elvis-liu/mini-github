#!/usr/bin/env python3
"""Read-only verifier for the verify-o1856-full-chain design.

Checks the scenario document structure, the design document structure and
the §6 per-station result table, then prints a per-station summary plus a
workspace-cleanliness line. Structural check failures make the exit code
non-zero; workspace cleanliness is reported only and never affects exit code.

Only reads files and runs ``git status --porcelain`` — never writes to the
repository. Standard library only.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_SCENARIO = "docs/scenarios/verify-o1856-full-chain.md"
DEFAULT_DESIGN = "docs/designs/2026.12/verify-o1856-full-chain.md"

REQUIRED_SCENARIO_SECTIONS = [
    "背景与动机",
    "用户故事",
    "现状与差距",
    "范围",
    "横切约束清单",
    "验收标准",
]
REQUIRED_AC_IDS = [f"AC-{i}" for i in range(1, 8)]
REQUIRED_DESIGN_SECTIONS = ["测试设计", "分阶段", "待审核决策点"]
REQUIRED_STATIONS = [
    "analyze",
    "specify",
    "design",
    "implement",
    "review",
    "refine",
    "finalize",
]
ALLOWED_CONCLUSIONS = {"通过", "失败", "未到达", "不适用"}
# Evidence cells that do not count as a failure reason.
PLACEHOLDER_REASONS = {"", "-", "—", "无", "待填", "待补充"}

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
AC_ID_RE = re.compile(r"AC-(\d+)(?!\d)")
PHASE_CHECKBOX_RE = re.compile(r"^\s*-\s*\[[ xX]\]\s*\*\*P\d+")


def _headings(text: str) -> list[tuple[int, str]]:
    """Return (level, title) for every markdown heading in *text*."""
    result = []
    for line in text.splitlines():
        m = HEADING_RE.match(line.strip())
        if m:
            result.append((len(m.group(1)), m.group(2).strip()))
    return result


def _section_body(text: str, keyword: str) -> list[str] | None:
    """Return the lines under the first heading containing *keyword*.

    The body ends at the next heading of the same or a higher level.
    Returns None when no such heading exists.
    """
    lines = text.splitlines()
    start = None
    level = None
    for idx, line in enumerate(lines):
        m = HEADING_RE.match(line.strip())
        if m and keyword in m.group(2):
            start = idx + 1
            level = len(m.group(1))
            break
    if start is None:
        return None
    body = []
    for line in lines[start:]:
        m = HEADING_RE.match(line.strip())
        if m and len(m.group(1)) <= level:
            break
        body.append(line)
    return body


def check_scenario(text: str) -> list[str]:
    """Check the scenario document. Returns a list of localized errors."""
    errors: list[str] = []
    headings = [title for _, title in _headings(text)]

    for section in REQUIRED_SCENARIO_SECTIONS:
        if not any(section in title for title in headings):
            errors.append(f"scenario 缺少固定段：{section}")

    background = _section_body(text, "背景与动机") or []
    if not any(re.search(r"来源[：:]", line) for line in background):
        errors.append("scenario 缺少来源追溯说明（背景与动机段需有「来源：」行）")

    matches = list(AC_ID_RE.finditer(text))
    found_ids = {f"AC-{m.group(1)}" for m in matches}
    for ac_id in REQUIRED_AC_IDS:
        if ac_id not in found_ids:
            errors.append(f"scenario 缺少验收标准：{ac_id}")

    # Validate Given/When/Then inside every block that starts with a required
    # "AC-N" marker (bold or plain); a block ends at the next AC marker or the
    # next markdown heading.
    for ac_id in REQUIRED_AC_IDS:
        blocks = []
        for i, match in enumerate(matches):
            if f"AC-{match.group(1)}" != ac_id:
                continue
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            heading_match = re.search(r"\n#{2,6}\s", text[match.end():end])
            if heading_match:
                end = match.end() + heading_match.start()
            blocks.append(text[match.start():end])
        if not blocks:
            continue  # missing AC id already reported above
        missing_options = [
            [kw for kw in ("Given", "When", "Then") if kw not in block]
            for block in blocks
        ]
        best_missing = min(missing_options, key=len)
        if best_missing:
            errors.append(f"{ac_id} 缺少 Given/When/Then：缺 {'/'.join(best_missing)}")

    return errors


def check_design(text: str) -> list[str]:
    """Check the design document. Returns a list of localized errors."""
    errors: list[str] = []
    headings = [title for _, title in _headings(text)]

    for section in REQUIRED_DESIGN_SECTIONS:
        if not any(section in title for title in headings):
            errors.append(f"design 缺少必备章节：{section}")

    phase_body = _section_body(text, "分阶段")
    if phase_body is not None and not any(PHASE_CHECKBOX_RE.match(line) for line in phase_body):
        errors.append("design 分阶段实施计划缺少 phase 复选框（- [ ] **Pn** / - [x] **Pn**）")

    if not re.search(r"scenarios/verify-o1856-full-chain\.md", text):
        errors.append("design 缺少对 scenario 相对路径的引用")

    for ac_id in REQUIRED_AC_IDS:
        pattern = re.compile(rf"{re.escape(ac_id)}(?!\d)")
        if not pattern.search(text):
            errors.append(f"design 未体现验收标准：{ac_id}")

    return errors


def _split_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def _normalize_station(cell: str) -> str:
    name = cell.strip().strip("`").strip()
    name = re.split(r"[（(]", name, maxsplit=1)[0].strip().strip("`")
    return name.lower()


def parse_record_table(text: str) -> list[dict[str, str]] | None:
    """Parse the station-result table (header with 站点 and 结论 columns).

    Returns a list of row dicts with keys station / conclusion / evidence,
    or None if no matching table exists.
    """
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if "|" not in lines[i]:
            i += 1
            continue
        header = _split_row(lines[i])
        if "站点" in header and "结论" in header:
            station_idx = header.index("站点")
            conclusion_idx = header.index("结论")
            evidence_idx = None
            for candidate in ("证据（路径 / commit / 平台记录）", "证据"):
                if candidate in header:
                    evidence_idx = header.index(candidate)
                    break
            if evidence_idx is None:
                for idx, cell in enumerate(header):
                    if "证据" in cell:
                        evidence_idx = idx
                        break
            rows = []
            j = i + 1
            while j < len(lines) and "|" in lines[j]:
                cells = _split_row(lines[j])
                if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c):
                    j += 1
                    continue
                if len(cells) <= max(station_idx, conclusion_idx):
                    break
                row = {
                    "station": _normalize_station(cells[station_idx]),
                    "conclusion": cells[conclusion_idx].strip().strip("`").strip(),
                    "evidence": cells[evidence_idx].strip() if evidence_idx is not None and evidence_idx < len(cells) else "",
                }
                rows.append(row)
                j += 1
            return rows
        i += 1
    return None


def check_record(text: str) -> list[str]:
    """Check the §6 per-station result table. Returns localized errors."""
    errors: list[str] = []
    rows = parse_record_table(text)
    if rows is None:
        return ["design 缺少 §6 逐站结论表（未找到含 站点 / 结论 列的表格）"]

    by_station = {row["station"]: row for row in rows}
    for station in REQUIRED_STATIONS:
        if station not in by_station:
            errors.append(f"§6 记录表缺少站点：{station}")

    for row in rows:
        station = row["station"] or "(空站点名)"
        conclusion = row["conclusion"]
        if conclusion not in ALLOWED_CONCLUSIONS:
            errors.append(f"§6 记录表站点 {station} 结论值非法：{conclusion or '(空)'}")
        elif conclusion == "失败" and row["evidence"] in PLACEHOLDER_REASONS:
            errors.append(f"§6 记录表站点 {station} 结论为 失败 但未写原因")

    return errors


def workspace_status(repo_root: Path) -> str:
    """Return 洁净 / 不洁净 / 未知 for *repo_root* via git status."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "status", "--porcelain"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return "未知（git 不可用）"
    if proc.returncode != 0:
        return "未知（git 不可用）"
    return "不洁净" if proc.stdout.strip() else "洁净"


def _read(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def verify(repo_root: Path, scenario_path: str, design_path: str) -> dict:
    """Run all structural checks and collect the per-section results."""
    scenario_file = (repo_root / scenario_path) if not Path(scenario_path).is_absolute() else Path(scenario_path)
    design_file = (repo_root / design_path) if not Path(design_path).is_absolute() else Path(design_path)

    scenario_text = _read(scenario_file)
    design_text = _read(design_file)

    if scenario_text is None:
        scenario_errors = [f"无法读取 scenario 文件：{scenario_file}"]
    else:
        scenario_errors = check_scenario(scenario_text)

    if design_text is None:
        design_errors = [f"无法读取 design 文件：{design_file}"]
        record_errors = ["design 文件缺失，无法校验 §6 记录表"]
        rows: list[dict[str, str]] = []
    else:
        design_errors = check_design(design_text)
        record_errors = check_record(design_text)
        rows = parse_record_table(design_text) or []

    return {
        "repo_root": repo_root,
        "scenario_path": scenario_file,
        "design_path": design_file,
        "scenario_errors": scenario_errors,
        "design_errors": design_errors,
        "record_errors": record_errors,
        "rows": rows,
        "workspace": workspace_status(repo_root),
    }


def format_report(result: dict) -> str:
    """Render the human-readable summary (per-station + cleanliness)."""
    lines = [
        f"verify-chain: repo={result['repo_root']}",
        f"scenario: {result['scenario_path']}",
        f"design: {result['design_path']}",
        "",
        "检查结果：",
    ]
    sections = [
        ("scenario 结构", result["scenario_errors"]),
        ("design 结构", result["design_errors"]),
        ("§6 记录表", result["record_errors"]),
    ]
    any_error = False
    for label, errors in sections:
        if errors:
            any_error = True
            lines.append(f"  [{label}] FAIL")
            for err in errors:
                lines.append(f"    - {err}")
        else:
            lines.append(f"  [{label}] PASS")

    lines.append("")
    lines.append("逐站结论：")
    if result["rows"]:
        for row in result["rows"]:
            lines.append(f"  - {row['station']}: {row['conclusion']}")
    else:
        lines.append("  （未解析到逐站结论行）")

    lines.append("")
    lines.append(f"工作区洁净度：{result['workspace']}")
    lines.append("")
    lines.append("结构性检查：" + ("FAIL" if any_error else "PASS"))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--repo-root",
        default=str(Path(__file__).resolve().parent.parent),
        help="仓库根目录（默认：脚本所在仓库根）",
    )
    parser.add_argument("--scenario", default=DEFAULT_SCENARIO, help="scenario 文档路径（相对仓库根或绝对路径）")
    parser.add_argument("--design", default=DEFAULT_DESIGN, help="design 文档路径（相对仓库根或绝对路径）")
    args = parser.parse_args(argv)

    result = verify(Path(args.repo_root), args.scenario, args.design)
    print(format_report(result))
    has_error = bool(result["scenario_errors"] or result["design_errors"] or result["record_errors"])
    return 1 if has_error else 0


if __name__ == "__main__":
    sys.exit(main())
