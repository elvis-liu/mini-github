# verify-o1856-full-chain — design review

> **Review**: 2026-12-28 — post-landing review of [verify-o1856-full-chain.md](verify-o1856-full-chain.md).
> Upstream scenario: [verify-o1856-full-chain.md](../../scenarios/verify-o1856-full-chain.md)
> Family note: 本族含改进设计 [verify-o1856-full-chain-refine.md](verify-o1856-full-chain-refine.md)（尚未评审）。本次评审对象为原设计（族根）。
> Status: gaps-found

## 1. Verdict

原设计 §8 的 P0、P1 已落地（commits `1f5c9ec`、`37afdb3`；`tools/verify_chain.py` 与 `tools/test_verify_chain.py` 存在，`python3 -m unittest discover -s tools -v` 8/8 通过，`python3 tools/verify_chain.py` 结构性检查 PASS）；P2（与 refine §9 P1 同范围，纯文档回填）在评审时仍未勾选，记入 GAP-1。共 5 条 findings 分布于 4 个维度（2 条 should-fix、3 条 nice-to-have），无 blocker。推荐去向：全部进入 Direct fix（均为局部可直修项，无需设计裁决），Refinement 桶为空。

## 2. Dimension summary

| # | Dimension | Result | Findings |
| --- | --- | --- | --- |
| 1 | Design omissions | clean | 0 |
| 2 | Implementation deviations | clean | 0 |
| 3 | Dangling decisions | clean | 0 |
| 4 | Leftover deferrals | gaps | 1 |
| 5 | Weak tests | gaps | 1 |
| 6 | Architecture drift | clean | 0 |
| 7 | Cross-cutting debt | clean | 0 |
| 8 | Implementation quality | gaps | 2 |
| 9 | Runtime effect & operability | gaps | 1 |

**维度 7 说明**：`.cortana/origins.yaml` 未声明 `constraints` 键（scenario §5 与设计 §1 亦已说明），宿主未声明横切约束清单，因此没有逐项约束需要判定。

**维度 2 说明**：工作区洁净度不参与退出码（refine R2）与原设计 §7.1「约 8 条用例」的落地方式均已在原设计 P1 实施注记（`verify-o1856-full-chain.md:146`）与 refine P0 实施注记（`verify-o1856-full-chain-refine.md:76`）记录，属已对账的偏离，不构成 finding。

**维度 6 说明**：落地结构（`tools/verify_chain.py`、`tools/test_verify_chain.py`，仅标准库、只读）与设计 D2 / refine §4 一致，无架构漂移。

## 3. Findings

### GAP-1 — §6.1 记录表 `implement` / `refine` 行仍为「未到达」，原设计 P2（refine P1）未落地
- **Dimension**: 4 Leftover deferrals
- **Severity**: should-fix
- **Evidence**: `docs/designs/2026.12/verify-o1856-full-chain.md:92`（`implement` 行结论仍为 `未到达`）、`:94`（`refine` 行 `未到达`）、`:147`（P2 仍为 `- [ ]`）；`docs/designs/2026.12/verify-o1856-full-chain-refine.md:153`（P1 仍为 `- [ ]`）；而 `git log` 显示 implement 已落地（`1f5c9ec`、`37afdb3`）、refine 已产出（`a10f3fc`）；`python3 tools/verify_chain.py` 输出 `implement: 未到达`、`refine: 未到达`。
- **Design said**: `verify-o1856-full-chain.md` §6 维护规则（`:81`）—「每个站点入仓时，由该站所在提交把本表对应行从 `未到达` 更新为实际结论并补证据」；§8 P2（`:147`）与 refine §9 P1（`:153`）要求回填 `implement` 行并翻转 P2/P1 复选框。
- **Reality**: implement 与 refine 两个站点的产物已提交，但 §6.1 记录表仍显示 `未到达`，P2 与 refine P1 复选框未翻转。
- **Impact**: §6 是 AC-7 的唯一结果载体；记录与实际不符会让后续站点/finalize 依赖过期状态，且原设计的维护规则未被遵守。
- **Suggestion**: 由 Direct fix 回填 §6.1：`implement` 行改为 `通过` 并写 commits `1f5c9ec`、`37afdb3` 与 8/8 测试 / 脚本 PASS 输出；`refine` 行改为 `通过` 并写 `a10f3fc`、`37afdb3`；`review` 行写 review 记录路径与 Reviewed 标记（commit SHA 由 land 步或 finalize 补）；同步把原设计 P2 与 refine P1 翻为 `[x]` 并补完成日期。
- **Destination**: direct fix

### GAP-2 — AC 块的 Given/When/Then 校验只识别 `**AC-N` 粗体标记，非粗体格式会被静默跳过
- **Dimension**: 8 Implementation quality
- **Severity**: should-fix
- **Evidence**: `tools/verify_chain.py:108-122` — `block_re = re.compile(r"\*\*AC-(\d+)")` 只按粗体 `**AC-N` 切块；实测构造含 `AC-1`..`AC-7` 纯文本、完全不含 Given/When/Then 的 scenario，`check_scenario` 返回 `[]`（PASS）。
- **Design said**: `verify-o1856-full-chain.md` §5 `analyze` 通过判据（`:67`）与 §7.1 用例 4（`:114`）— 每条 AC 必须含 Given/When/Then，缺失应失败。
- **Reality**: 只要 AC 编号不以 `**AC-N` 粗体形式出现，GWT 校验整段跳过，缺失 GWT 仍判通过。
- **Impact**: 校验器对 AC 结构给出静默假阳性，削弱 AC-2/AC-7 的唯一机械判据。
- **Suggestion**: 用与 `found_ids` 相同的 `AC-N(?!\d)` 定位每个必需 AC 的块并校验 GWT（或对未匹配到粗体标记的必需 AC 显式报错）；补一条非粗体 AC 缺 GWT 的用例。
- **Destination**: direct fix

### GAP-3 — 「来源追溯」与设计复选框检查过宽，近似空检查
- **Dimension**: 8 Implementation quality
- **Severity**: nice-to-have
- **Evidence**: `tools/verify_chain.py:96-97` 仅判断 `"来源" not in text`，实测把来源说明改成「需求来源不明」仍返回 `[]`；`:136-138` 仅要求「分阶段」章节内任意一行匹配 `- [ ]`/`- [x]`，实测 phase 行无复选框、只有 Mandatory checklist 有复选框时仍 PASS。
- **Design said**: `verify-o1856-full-chain.md` §5 `analyze` 通过判据（`:67`）要求「写明来源追溯」；§7.1 用例 6（`:116`）要求「分阶段计划无复选框 → 失败」。
- **Reality**: 来源检查退化为任意子串出现；复选框检查可被 checklist 行满足，phase 行丢失复选框不会报错。
- **Impact**: 结构检查对文档退化给出假阳性，仍需人工兜底。
- **Suggestion**: 来源检查限定在 §1/背景与动机章节并匹配「来源：」说明行；复选框检查限定在 phase 行（匹配 `^\s*-\s*\[[ xX]\]\s*\*\*P` 或至少排除缩进的 checklist 行）。
- **Destination**: direct fix

### GAP-4 — §7.2 手工验收清单 7 项全部未勾选，无已走过验收的证据
- **Dimension**: 9 Runtime effect & operability
- **Severity**: nice-to-have
- **Evidence**: `docs/designs/2026.12/verify-o1856-full-chain.md:126-132` — AC-1..AC-7 七项均为 `- [ ]`；refine 文档 `:120-126` 同样全未勾选。
- **Design said**: `verify-o1856-full-chain.md` §7.2 — 手工验收清单按 AC 标注验证方式，应在验证时逐项勾选留痕。
- **Reality**: 脚本与测试已可复跑（本次 review 已运行：8/8 通过、结构性检查 PASS、工作区洁净），但清单无任何勾选或证据记录。
- **Impact**: AC 验收证据未被记录，finalize 需重新取证，易被遗忘。
- **Suggestion**: GAP-1 闭合后勾选 AC-1、AC-2、AC-7 并注明脚本/测试输出与 commit；AC-3..AC-6 留待所属站点（review/finalize 等）勾选。
- **Destination**: direct fix

### GAP-5 — 测试只覆盖三个纯函数，未覆盖 `verify()` / `main()` 的退出码与 R2（洁净度不参与退出码）
- **Dimension**: 5 Weak tests
- **Severity**: nice-to-have
- **Evidence**: `tools/test_verify_chain.py:88-134` 仅调用 `check_scenario` / `check_design` / `check_record`；无测试调用 `verify()`、`workspace_status()` 或 `main()`，`workspace_status` 与退出码路径无自动化覆盖。
- **Design said**: refine §3 R2（`verify-o1856-full-chain-refine.md:45`）与 §6 守卫（`:93`）— 工作区洁净度只作摘要报告行、不参与退出码；原设计 §7.1 的 8 条用例均已落地，但未覆盖该不变量。
- **Reality**: 若后续改动让洁净度参与退出码或 `verify()` 缺失文件分支回归，现有 8 条用例不会捕获。
- **Impact**: R2 这一明确设计不变量缺少回归守卫，未来修改可能无声破坏实现阶段的可用性。
- **Suggestion**: 增加用例：monkeypatch `workspace_status` 返回 `不洁净`，对合法文档断言 `verify()`/`main()` 返回 0；再补缺失文件场景断言非 0。
- **Destination**: direct fix

## 4. Destinations

- **Refinement design** (`verify-o1856-full-chain-refine.md`): 无 — 本轮无需要设计裁决的 blocker / should-fix。
- **Origins pool**: 无 — 无跨链遗留项需要引流。
- **Direct fix** (no design needed):
  - GAP-1 — landed 2026-12-28 (direct-fix)
  - GAP-2 — landed 2026-12-28 (direct-fix)
  - GAP-3 — landed 2026-12-28 (direct-fix)
  - GAP-4 — landed 2026-12-28 (direct-fix)
  - GAP-5 — landed 2026-12-28 (direct-fix)
- **No action**: 无。
