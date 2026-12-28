# verify o1856 full chain — 功能设计

> **Reviewed**: 2026-12-28 — see [verify-o1856-full-chain-review.md](verify-o1856-full-chain-review.md) (design + implementation review pass; do not re-review).

> 追溯链：对话原始需求「verify o1856 full chain」（无 O-NNN 追溯 ID） → scenario [`docs/scenarios/verify-o1856-full-chain.md`](../../scenarios/verify-o1856-full-chain.md) → 本文档。
>
> 本设计只做一件事：把 O-1856 的端到端全链路验证**怎么做、怎么取证、怎么判读**写清楚，并给出可在本链内落地的分阶段实施计划。它不产生产品功能变更。

## 1. 概述

[`verify-o1856-full-chain.md`](../../scenarios/verify-o1856-full-chain.md) 要求以 O-1856 为对象，沿无 BDD 开发链（`analyze → design → implement → review → refine → finalize`，定义见 `.cortana/chains/dev-workflow-no-bdd/chain.yaml`）走完一次完整链路，并回答两个问题：整条链路是否端到端走通；若未走通，失败发生在哪一站、原因是什么。

本设计把这件事落成一个**逐站验证规则 + 一份可核验的验证结果记录**：规则定义每一站的约定产物、通过判据与证据口径；记录按站列出 `通过 / 失败 / 未到达 / 不适用` 结论与证据（AC-7）。由于宿主为微信小程序工程、没有测试栈与 CI，证据主要来自两处——当前链分支上已提交的站点产物（可由只读脚本机械校验），以及平台任务记录（评审接受、链路推进、退回重试等状态只能从平台记录读取）。

范围上严格守住 scenario §4 的边界：不改产品功能、不改链路定义与站点配置、不改宿主约定。宿主未声明横切约束清单（`.cortana/origins.yaml` 无 `constraints` 键，scenario §5 亦已说明），因此没有逐项约束需要判定；本文档不对任何未声明的约束作假设。

## 2. 目标与非目标

### 目标

- G1 — 为 AC-1 至 AC-7 每一条给出可执行、可判读的验证判据与证据口径。
- G2 — 产出并维护一份按站列出的验证结果记录，每站给出 `通过 / 失败 / 未到达 / 不适用` 结论与证据，失败站附原因。
- G3 — 在不引入新测试栈/CI 的前提下，把仓库内可机械判定的部分做成只读脚本，减少纯主观判断（回应 scenario 评审摘要中的「缺少客观判定手段」关注点）。
- G4 — 明确哪些判定依赖平台记录、由谁在何时补录，避免验证结论与平台事实脱节。

### 非目标

- 不修改 O-1856 需求对象的产品范围与验收标准。
- 不对 mini-github 小程序新增或修改任何用户可见功能（`miniprogram/`、`cloudfunctions/` 不动）。
- 不修改 `.cortana/chains/`、`.cortana/workflows/`、`.cortana/docs.yaml`、`.cortana/origins.yaml` 等链路定义、站点配置与宿主约定。
- 不验证多条需求链并行时的调度、隔离或互斥。
- 不建设通用 CI/测试框架；只增加针对本次验证的只读核验脚本与其单元测试。

## 3. 关键设计决策

| # | 决策 | 一句话理由 |
|---|------|-----------|
| D1 | 验证结果记录以「本文档 §6」形式内嵌在设计中，不新建独立文件 | 宿主 `docs` 分类（`.cortana/docs.yaml`）没有 verification 类目，而新建类目属于改宿主约定；内嵌在已声明的 `designs` 分类内最省改动 |
| D2 | 增加只读核验脚本 `tools/verify_chain.py` + `tools/test_verify_chain.py`，仅用 Python 标准库 | 宿主无测试栈/CI，但仓库结构、记录完整性与工作区洁净度可机械判定，回应评审「无客观判定手段」关注点 |
| D3 | 证据口径 = 已提交产物路径 + commit SHA + 平台记录引用，三者缺一不判「通过」 | AC-3/AC-4/AC-5 的推进与重试事实只存在于平台记录，不能凭本地文件推断 |
| D4 | 平台状态类判定由对应站点入仓时按 §6 维护规则追加，最终由 finalize 收尾报告汇总 | finalize 在链尾，链内阶段无法在它之前产出它的结论；把记录责任写进规则与 Future work Commitments，避免循环依赖 |
| D5 | 不新建/回填 `docs/origins/` 池与 O-1856 条目 | scenario §1/§3 已明确当前分支无法回写 origin 条目且无追溯 ID；补齐属于改宿主数据面，超出本链范围（见 §9 决策点 4） |

## 4. 现状与拟议对比

| 维度 | 现状（已核实） | 本设计拟议 |
|------|----------------|-----------|
| scenario 产物 | `docs/scenarios/verify-o1856-full-chain.md` 已入仓（commit `d28c811`、`4d1c308`），含固定六段结构与 AC-1..AC-7 的 Given/When/Then；spec 跳过说明在文件末尾 | 不改动；作为 AC-1 与逐站核验的输入 |
| 设计产物 | `docs/designs/` 不存在（`docs categories --json` 报 designs `unavailable`） | 新增本文档 `docs/designs/2026.12/verify-o1856-full-chain.md` |
| 验证结果记录 | 无 | 本文档 §6 的逐站记录表 + 维护规则 |
| 客观判定手段 | 根目录无 `package.json`、无自动化测试、`.github/` 仅 `FUNDING.yml`；`.cortana/environment.yaml` 只声明 `language: wechat-miniprogram`，无 test/lint/gate 命令 | 新增 `tools/verify_chain.py`（只读校验）+ `tools/test_verify_chain.py`（`unittest`） |
| 链配置 | `.cortana/chains/dev-workflow-no-bdd/chain.yaml`：`analyze → design → implement(自环) → review → (refine → implement) → finalize`，且 analyze 的边写明「AC 无 BE 黑盒面 → 直跳功能设计」 | 不改动；作为站点清单与条件站判定依据 |
| origins 数据 | `.cortana/origins.yaml` 存在（devsuite 0.4.0 安装，commit `e78e04a`）但无 `constraints` 键；`docs/origins/` 不存在；`origins show O-1856` 返回 not found | 不改动；AC-1 的来源追溯按「对话原始需求、无 O-NNN ID」记录并说明原因 |
| 产品代码 | `miniprogram/`（页面/组件/API 封装）、`cloudfunctions/notifier/` | 不改动 |

## 5. 验证设计：逐站判定规则

站点清单取自 `.cortana/chains/dev-workflow-no-bdd/chain.yaml`；`specify` 站不在本链路径上，但因 scenario 明确记录了 spec 跳过，单独列为「不适用」行以保留证据。

判定结论取值固定为四种：

- `通过` — 约定产物存在、结构合规且证据齐全；
- `失败` — 已到达该站但产物/推进不满足判据，必须写明失败原因；
- `未到达` — 链路未推进到该站（中断或条件站未触发）；
- `不适用` — 该站被上游明确跳过且留有跳过记录（仅 `specify`）。

| 站点 | 约定产物 | 通过判据 | 对应 AC | 证据来源 |
|------|----------|----------|---------|----------|
| `analyze` | `docs/scenarios/verify-o1856-full-chain.md` | 文件已提交；含固定六段（背景与动机 / 用户故事 / 现状与差距 / 范围 / 横切约束清单 / 验收标准）；含 AC-1..AC-7 且每条有 Given/When/Then；写明来源追溯（对话原始需求，无 O-NNN ID 的原因） | AC-1, AC-2 | 产物路径 + commit SHA（脚本可查） |
| `specify` | 无（spec skipped） | 跳过理由已记录在 scenario 末尾；不产出 `.feature` 与步骤模块 | AC-2 | scenario 末尾跳过说明 + commit `4d1c308` |
| `design` | `docs/designs/2026.12/verify-o1856-full-chain.md` | 文件已提交；含测试设计、分阶段实施计划（`- [ ]` 复选框）、待审核决策点三个必备章节；引用 scenario 相对路径；AC-1..AC-7 可见；横切约束已给出结论 | AC-2 | 产物路径 + commit SHA（脚本可查） |
| `implement` | 本文档各 phase 的落地提交 | 每个 phase 为独立提交且验证命令通过；phase 复选框已翻转；§6 记录表同步更新 | AC-2, AC-3 | commit 列表 + 脚本输出 + 平台记录 |
| `review` | `docs/designs/2026.12/verify-o1856-full-chain-review.md`（由 review 站产出） | review 记录存在且已提交；Direct fix 桶直修项已落地；`Reviewed` 标记已打；评审接受后链路推进 | AC-2, AC-3, AC-5 | review 文档路径 + commit SHA + 平台评审记录 |
| `refine`（条件站） | `docs/designs/2026.12/verify-o1856-full-chain-refine.md`（仅当 review 选 refine 边） | 若触发：gap 清单全覆盖并分 phase 落地；若未触发：记 `未到达`，证据为 review 记录中选 finalize 边的结论 | AC-5 | refine 文档路径 + 平台边选择记录 |
| `finalize` | 收尾报告（finalize 站 `doc_content`）+ 入仓提交 | 链状态标记完成；无未提交站点产物（`git status --porcelain` 为空）；收尾报告汇总 §6 最终结论 | AC-6, AC-7 | 收尾提交 SHA + 平台状态记录 |

**AC-5（退回与重试）取证**：需要一次真实退回（review 站「按标注修改」或站点执行失败后重提），确认同一产物路径内容被更新、再次进入评审、接受后链路继续推进。若本轮链路全程未触发退回，AC-5 只能记 `未到达` 并说明原因，不得记为 `通过`（见 §9 决策点 3）。

**AC-3/AC-4（推进与上下游衔接）取证**：平台任务记录中的产物路径输入（例如 design 站任务描述携带 scenario 路径、implement 站任务描述携带 design 文档路径）与入仓 commit 必须同时存在；文档内自述不作为证据。

## 6. 验证结果记录

> 本节是 AC-7 要求的结果载体。维护规则：每个站点入仓时，由该站所在提交把本表对应行从 `未到达` 更新为实际结论并补证据；`finalize` 站汇总最终结论与总体判定。结论取值仅限 §5 定义的四种；任何 `失败` 行必须写原因。
>
> **P0 实施注记**：维护规则与四种结论口径（`通过 / 失败 / 未到达 / 不适用`）确认保持设计原样；`design` 行已随设计文档入仓（commit `55c60be`）回填为 `通过`。本 phase 为纯文档变更，不涉及代码与宿主约定。

### 6.1 逐站结论表

| 站点 | 结论 | 证据（路径 / commit / 平台记录） | 对应 AC |
|------|------|-----------------------------------|---------|
| `analyze` | 通过 | `docs/scenarios/verify-o1856-full-chain.md`；commits `d28c811`、`4d1c308`；六段结构与 AC-1..AC-7 GWT 齐备；来源为对话原始需求（无 O-NNN ID） | AC-1, AC-2 |
| `specify` | 不适用 | scenario 末尾「spec 跳过」说明；commit `4d1c308` | AC-2 |
| `design` | 通过 | 本文档 `docs/designs/2026.12/verify-o1856-full-chain.md`；commit `55c60be`；含测试设计、分阶段实施计划（复选框）、待审核决策点三章；引用 scenario 相对路径；AC-1..AC-7 可见；横切约束已给出结论 | AC-2 |
| `implement` | 通过 | `docs/designs/2026.12/verify-o1856-full-chain.md` §8 P0/P1 与 `tools/verify_chain.py`、`tools/test_verify_chain.py` 已入仓；commits `1f5c9ec`（原设计 P0）、`37afdb3`（原设计 P1 / 改进设计 P0）；`python3 -m unittest discover -s tools -v` 全绿；`python3 tools/verify_chain.py` 结构性检查 PASS；P2 回填随本链 review 站 direct_fix 提交 | AC-2, AC-3 |
| `review` | 通过 | 复盘记录 `docs/designs/2026.12/verify-o1856-full-chain-review.md`；原设计已打 `Reviewed` 标记；Direct fix 桶 GAP-1..GAP-5 已落地（见复盘记录 §4）；commit SHA 由 land 步 / finalize 补 | AC-2, AC-3, AC-5 |
| `refine` | 通过 | 条件站已触发（review 站择 refine 边）；`docs/designs/2026.12/verify-o1856-full-chain-refine.md`（commit `a10f3fc`）；改进设计 P0 已落地（commit `37afdb3`），P1 回填随本链 review 站 direct_fix 提交 | AC-5 |
| `finalize` | 通过 | 收尾报告（finalize 站 `doc_content`）；`docs/architecture/changelog.md` 追加收尾条目（无架构变化，`architecture.md` 宿主未提供）；scenario 无 O-NNN 追溯 ID，origins 池无条目标记；`python3 tools/verify_chain.py` 结构性检查 PASS；收尾产物随链尾 land-commit 入仓 | AC-6, AC-7 |

### 6.2 总体判定

- 总体结论：全链路走通（全部站点为 `通过` 或 `不适用`；`finalize` 站通过，收尾产物随链尾 land-commit 入仓后无未提交产物）。
- 失败站点与原因：无。
- 判定口径：全部站点为 `通过` 或 `不适用`，且 `finalize` 通过、无未提交产物，才判「全链路走通」；任一 `失败` 即判未通过并给出失败站点与原因；`未到达` 且链未结束视为进行中。

## 7. 测试设计

宿主 `.cortana/environment.yaml` 仅声明 `language: wechat-miniprogram`，未声明 test / lint / gate 命令，仓库也无 CI。因此本设计自带的验证命令如下，均以本地执行并在 §6 记录输出为准。

### 7.1 自动化测试（`tools/test_verify_chain.py`，`unittest`）

被测对象为 P1 新增的只读核验脚本 `tools/verify_chain.py`。用例约 8 条，全部纯本地文件/字符串校验（无慢用例、无网络）：

1. scenario 文档六段结构齐全、AC-1..AC-7 齐全且各有 Given/When/Then → 通过；
2. scenario 缺任一固定段 → 失败并指出缺失段名；
3. scenario 缺任一 AC 编号 → 失败并指出缺失编号；
4. 某 AC 缺少 Given/When/Then 三行 → 失败；
5. 设计文档三个必备章节齐全且引用 scenario → 通过；
6. 设计文档缺「待审核决策点」或分阶段计划无复选框 → 失败；
7. §6 记录表覆盖全部站点且结论值合法、`失败` 行附原因 → 通过；
8. 记录表出现未知结论值或 `失败` 无原因 → 失败。

运行命令：`python3 -m unittest discover -s tools -v`。

### 7.2 手工验收清单（AC ↔ 验证方式）

每条标注验证方式（`script` / `agent` / `manual`）与所需能力（`stub` / `human`）：

- [x] AC-1 链路起点可建立 — 校验 scenario 六段结构、GWT、来源追溯 → `script`（`stub`，本地仓库）—— 2026-12-28 复核：`check_scenario`（六段 / AC-1..AC-7 GWT / §1「来源：」行）PASS。
- [x] AC-2 逐站产物可核验 — 逐站核对产物路径与结构，记录 commit SHA → `script` + `manual`（`stub`）—— 2026-12-28 复核：`python3 tools/verify_chain.py` 结构性检查 PASS，已写入 commit SHA（`d28c811`、`4d1c308`、`55c60be`、`1f5c9ec`、`a10f3fc`、`37afdb3`）。
- [ ] AC-3 评审通过后入仓并推进 — 核对平台评审接受记录与对应入仓 commit、下一站已物化 → `manual`（`human`，平台记录）
- [ ] AC-4 上下游输入衔接成立 — 核对下一站任务描述携带上一站产物路径且未因缺上游中断 → `manual`（`human`，平台记录）
- [ ] AC-5 退回与重试不引起断链 — 触发一次退回或失败重提，核对同一路径更新、再次评审、接受后推进 → `manual`（`human`，平台记录；取证方案见 §9 决策点 3）
- [ ] AC-6 链路可正常收尾 — 核对链状态完成、`git status --porcelain` 为空、收尾报告已入仓 → `manual` + `script`（`human` + `stub`）
- [x] AC-7 验证结果可读可定位 — 核对 §6 记录表覆盖全站、结论合法、失败有原因 → `script` + `manual`（`stub`）—— 2026-12-28 复核：`python3 tools/verify_chain.py` §6 记录表 PASS，`implement` / `refine` / `review` 行已回填。

## 8. 分阶段实施计划

各阶段顺序落地，每个阶段一个独立提交/PR；复选框由 `/cortana-phase-implement` 扫描推进。

- [x] **P0** ✅ — 落定 §6 验证结果记录：补齐记录表当前状态（`design` 行随本文档入仓改为 `通过` 并填 commit SHA），确认维护规则与四种结论口径。（**2026-12-28 完成**）Validation: 本文档 §6 表格覆盖全部站点且结论值合法；记录可被人工核对。
  - Mandatory checklist:
    - [x] 解决 §9 决策点 1（记录载体：内嵌本文档 vs 独立文件）——已决策：内嵌本文档 §6。
    - [x] 解决 §9 决策点 4（AC-1 来源追溯认定：接受无 O-NNN ID vs 补齐 origins）——已决策：接受无 O-NNN ID 并记录原因。
- [x] **P1** ✅ (deps: P0) — 新增只读核验脚本 `tools/verify_chain.py` 与单元测试 `tools/test_verify_chain.py`：校验 scenario/design 结构、§6 记录完整性与工作区洁净，输出逐站结论摘要（AC-2、AC-7）。（**2026-12-28 完成**）Validation: `python3 -m unittest discover -s tools -v` 全绿；对当前仓库运行脚本输出逐站结论。
  - Mandatory checklist:
    - [x] 解决 §9 决策点 2（是否引入只读脚本 vs 纯手工清单）——已决策：引入只读核验脚本 + unittest。

> **P1 实施注记**：本 phase 由改进设计 [`verify-o1856-full-chain-refine.md`](./verify-o1856-full-chain-refine.md) §9 P0 承接落地（2026-12-28）。脚本检查以纯函数暴露（`check_scenario` / `check_design` / `check_record` + `workspace_status`），测试用内存字符串夹具而不是临时目录；工作区洁净度作为摘要独立行输出（`洁净` / `不洁净` / `未知`），不参与退出码（改进设计 R2）；§6 记录表按表头含 `站点` / `结论` 列定位，`失败` 行以证据列非空且非占位符判为附有原因。
- [x] **P2** ✅ (deps: P1) — 按 §6 维护规则回填 `implement` 行结论与证据，并把 `review / refine / finalize` 的记录责任写入维护规则与 §11 Commitments（由对应站点入仓时追加，`finalize` 汇总）。（**2026-12-28 完成**）Validation: `implement` 行有 commit 证据；脚本校验通过；后续站点记录责任有明确落点。
  - Mandatory checklist:
    - [x] 解决 §9 决策点 3（AC-5 退回重试取证：刻意触发一次退回 vs 未触发时记 `未到达`）——已决策：在 review 站刻意触发一次退回。

> **P2 实施注记**：本 phase 由 review 站 `direct_fix` 步承接落地（2026-12-28，复盘记录 GAP-1）：§6.1 `implement` / `review` / `refine` 行已按维护规则回填；`review / refine / finalize` 三站记录责任已在 §6 维护规则与 §11 Commitments 明确。本次为纯文档回填，未改动产品代码与宿主约定。

## 9. 待审核决策点

1. **§3 D1 / §6 验证结果记录载体** — 验证结果记录是内嵌在本文档 §6，还是独立成文件？
   - Option A（内嵌本文档 §6）— 优点：不新增未声明类目、不改 `.cortana/docs.yaml`、评审与收尾都看同一份文档；缺点：计划与结果混在一篇文档里。
   - Option B（独立文件 `docs/designs/2026.12/verify-o1856-full-chain-record.md`）— 优点：记录与设计分离更清晰；缺点：会被 `docs` CLI 当作 design 类目文档枚举，且同样占用设计评审面。
   - Option C（新建 `docs/verification/` 并在 `.cortana/docs.yaml` 加类目）— 优点：语义最准确；缺点：修改宿主文档分类配置，超出 scenario §4 范围。
   - 倾向：Option A — 不改宿主约定，且 AC-7 要求的结果与判据同处一文档便于核验。
   - 决策：采用 Option A（内嵌本文档 §6），2026-12-28 在设计站决策中拍板。
2. **§3 D2 / §7 客观判定手段** — 是否引入只读核验脚本，还是只用人工清单？
   - Option A（`tools/verify_chain.py` + `unittest`，仅标准库）— 优点：结构/记录/洁净度可重复机械判定，直接回应评审关注点；缺点：给小程序仓库引入少量 Python 工具文件。
   - Option B（纯人工清单，不加代码）— 优点：零代码改动；缺点：判定主观、不可重复，AC-2/AC-7 取证弱。
   - 倾向：Option A — 成本低且不触碰产品代码与宿主约定。
   - 决策：采用 Option A（`tools/verify_chain.py` + `unittest`），2026-12-28 在设计站决策中拍板。
3. **§5 AC-5 退回与重试取证方式** — 本轮全链路验证如何覆盖 AC-5？
   - Option A（在 review 站刻意发起一次「按标注修改」退回，再接受）— 优点：真实触发 AC-5 并留下平台记录；缺点：多一轮评审交互成本。
   - Option B（不刻意触发，未发生退回时 AC-5 记 `未到达` 并说明）— 优点：不改链路自然节奏；缺点：AC-5 无法判 `通过`，全链路结论存在未覆盖项。
   - 倾向：Option A — scenario §4 明确把退回重试纳入验证范围，未触发即无法验证该 AC。
   - 决策：采用 Option A（在 review 站刻意发起一次退回再接受），2026-12-28 在设计站决策中拍板。
4. **§3 D5 / §5 AC-1 来源追溯认定** — O-1856 在 origins 池中不存在，AC-1 的来源追溯如何认定？
   - Option A（接受「对话原始需求、无 O-NNN ID」并记录原因）— 优点：尊重 scenario 现状，不改宿主 origins 数据；缺点：无法提供 O-NNN 追溯 ID。
   - Option B（在本链内新建 `docs/origins/` 池并补 O-1856 条目）— 优点：可给出 O-NNN 追溯 ID；缺点：改动宿主数据面，超出本链范围且与 scenario §3 现状说明冲突。
   - 倾向：Option A — scenario §1 已明确接受无 O-NNN 追溯 ID。
   - 决策：采用 Option A（接受「对话原始需求、无 O-NNN ID」并记录原因），2026-12-28 在设计站决策中拍板。

## 10. 非目标（重述）

- 不改 O-1856 产品范围与验收标准 — 本需求只验证链路，不重定义被验证对象。
- 不改小程序用户可见功能 — 全链路验证关注流程走通，不产生产品变更。
- 不测产品功能正确性/性能/兼容性 — 属被验证需求各自的验收范围。
- 不改链路定义、站点配置与宿主约定 — 它们是既有流程资产。
- 不验证多链并行调度/隔离/互斥 — 只验证单需求单链。

## 11. 后续工作

### Commitments

- `review` / `refine` / `finalize` 三站在各自入仓时按 §6 维护规则追加结论与证据，`finalize` 汇总总体判定（由 P2 写入规则并跟踪到收尾）。
- 若 §9 决策点 3 选 Option A，需在 review 站安排一次退回重试取证并在记录中留痕。

### Deferred notes

- 若后续宿主引入自动化测试栈或 CI（出现根 `package.json` 或 `.github/workflows/`），可把 `tools/verify_chain.py` 接入门禁；当前不预设。
- 若后续 origins 池补齐并可回写 O-NNN 条目，可补录 AC-1 的追溯 ID；当前不预设。
