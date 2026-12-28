#!/usr/bin/env python3
"""Unit tests for tools/verify_chain.py (8 cases from design §7.1).

Pure local string checks — no network, no repo writes.
Run: python3 -m unittest discover -s tools -v
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

import verify_chain


def make_scenario() -> str:
    lines = [
        "# verify o1856 full chain — 需求分析",
        "",
        "## 1. 背景与动机",
        "来源：对话原始需求「verify o1856 full chain」。",
        "",
        "## 2. 用户故事",
        "- 作为验证负责人，我想要走完整条链路。",
        "",
        "## 3. 现状与差距",
        "- 缺少验证记录。",
        "",
        "## 4. 范围",
        "- 核验每一站产物。",
        "",
        "## 5. 横切约束清单",
        "宿主未声明横切约束清单。",
        "",
        "## 6. 验收标准",
    ]
    for i in range(1, 8):
        lines.extend(
            [
                f"- **AC-{i} 验收项{i}**",
                "  - Given 前置条件",
                "  - When 触发动作",
                "  - Then 可观察结果",
            ]
        )
    return "\n".join(lines) + "\n"


def make_design() -> str:
    return "\n".join(
        [
            "# verify o1856 full chain — 功能设计",
            "",
            "引用 [`verify-o1856-full-chain.md`](../../scenarios/verify-o1856-full-chain.md)。",
            "",
            "## 7. 测试设计",
            "覆盖 AC-1 至 AC-7：" + "、".join(f"AC-{i}" for i in range(1, 8)),
            "",
            "## 8. 分阶段实施计划",
            "- [ ] **P1** — 新增只读核验脚本。",
            "- [x] **P0** ✅ — 已落地。",
            "",
            "## 9. 待审核决策点",
            "1. 决策一。",
            "",
        ]
    )


def make_record() -> str:
    return "\n".join(
        [
            "## 6. 验证结果记录",
            "",
            "### 6.1 逐站结论表",
            "",
            "| 站点 | 结论 | 证据（路径 / commit / 平台记录） | 对应 AC |",
            "|------|------|-----------------------------------|---------|",
            "| `analyze` | 通过 | scenario 文件 | AC-1 |",
            "| `specify` | 不适用 | spec 跳过说明 | AC-2 |",
            "| `design` | 通过 | design 文件 | AC-2 |",
            "| `implement` | 失败 | 脚本验证失败：找不到 tools 目录 | AC-2 |",
            "| `review` | 未到达 | 待 review 站入仓 | AC-3 |",
            "| `refine` | 未到达 | 条件站 | AC-5 |",
            "| `finalize` | 未到达 | 待收尾 | AC-6 |",
            "",
        ]
    )


class ScenarioChecks(unittest.TestCase):
    def test_01_scenario_complete_passes(self):
        self.assertEqual(verify_chain.check_scenario(make_scenario()), [])

    def test_02_scenario_missing_section_fails_with_section_name(self):
        text = make_scenario().replace("## 5. 横切约束清单", "## 5. 其他说明")
        errors = verify_chain.check_scenario(text)
        self.assertTrue(errors)
        self.assertTrue(any("横切约束清单" in e for e in errors), errors)

    def test_03_scenario_missing_ac_id_fails_with_id(self):
        text = make_scenario().replace("AC-5", "AC-55")
        errors = verify_chain.check_scenario(text)
        self.assertTrue(any("AC-5" in e for e in errors), errors)

    def test_04_ac_missing_gwt_fails(self):
        text = make_scenario().replace("  - Then 可观察结果", "  - 结论 可观察结果", 1)
        errors = verify_chain.check_scenario(text)
        self.assertTrue(any("AC-1" in e and "Then" in e for e in errors), errors)

    def test_09_scenario_plain_ac_without_gwt_fails(self):
        plain = "\n".join(
            line
            for line in make_scenario().splitlines()
            if "Given" not in line and "When" not in line and "Then" not in line
        ).replace("**", "")
        errors = verify_chain.check_scenario(plain)
        self.assertTrue(any("AC-1" in e and "Given/When/Then" in e for e in errors), errors)

    def test_10_scenario_source_note_must_be_in_background(self):
        text = make_scenario().replace("来源：对话原始需求", "需求来源不明")
        errors = verify_chain.check_scenario(text)
        self.assertTrue(any("来源" in e for e in errors), errors)


class DesignChecks(unittest.TestCase):
    def test_05_design_complete_passes(self):
        self.assertEqual(verify_chain.check_design(make_design()), [])

    def test_06_design_missing_section_or_checkbox_fails(self):
        missing_section = make_design().replace("## 9. 待审核决策点", "## 9. 其他")
        errors = verify_chain.check_design(missing_section)
        self.assertTrue(any("待审核决策点" in e for e in errors), errors)

        no_checkbox = make_design().replace("- [ ] **P1**", "- P1").replace("- [x] **P0**", "- P0")
        errors = verify_chain.check_design(no_checkbox)
        self.assertTrue(any("复选框" in e for e in errors), errors)

    def test_11_design_checkbox_only_in_checklist_fails(self):
        text = make_design().replace("- [ ] **P1**", "- P1").replace("- [x] **P0**", "- P0")
        text = text.replace(
            "## 9. 待审核决策点",
            "  - Mandatory checklist:\n    - [ ] 待办\n\n## 9. 待审核决策点",
        )
        errors = verify_chain.check_design(text)
        self.assertTrue(any("复选框" in e for e in errors), errors)


class RecordChecks(unittest.TestCase):
    def test_07_record_complete_passes(self):
        self.assertEqual(verify_chain.check_record(make_record()), [])

    def test_08_record_unknown_conclusion_or_failure_without_reason_fails(self):
        unknown = make_record().replace("| `review` | 未到达 |", "| `review` | 进行中 |")
        errors = verify_chain.check_record(unknown)
        self.assertTrue(any("review" in e and "结论值非法" in e for e in errors), errors)

        no_reason = make_record().replace("脚本验证失败：找不到 tools 目录", "—")
        errors = verify_chain.check_record(no_reason)
        self.assertTrue(any("implement" in e and "未写原因" in e for e in errors), errors)


class VerifyMainChecks(unittest.TestCase):
    @staticmethod
    def _read_fixture(path):
        value = str(path)
        if "/scenarios/" in value:
            return make_scenario()
        if "/designs/" in value:
            return make_design() + "\n" + make_record()
        return None

    def test_12_dirty_workspace_does_not_affect_exit_code(self):
        buffer = io.StringIO()
        with mock.patch.object(verify_chain, "_read", side_effect=self._read_fixture), \
             mock.patch.object(verify_chain, "workspace_status", return_value="不洁净"), \
             redirect_stdout(buffer):
            exit_code = verify_chain.main(["--repo-root", "."])
        self.assertEqual(exit_code, 0)
        self.assertIn("工作区洁净度：不洁净", buffer.getvalue())

    def test_13_missing_files_exit_nonzero(self):
        with mock.patch.object(verify_chain, "_read", return_value=None), \
             mock.patch.object(verify_chain, "workspace_status", return_value="未知（git 不可用）"), \
             redirect_stdout(io.StringIO()):
            exit_code = verify_chain.main(["--repo-root", "."])
        self.assertEqual(exit_code, 1)


if __name__ == "__main__":
    unittest.main()
