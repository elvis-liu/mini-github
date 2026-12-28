# verify o1856 full chain — 改进设计（refine）

> 追溯链：对话原始需求「verify o1856 full chain」（无 O-NNN 追溯 ID） → scenario [`docs/scenarios/verify-o1856-full-chain.md`](../../scenarios/verify-o1856-full-chain.md) → design [`docs/designs/2026.12/verify-o1856-full-chain.md`](./verify-o1856-full-chain.md) → review（缺失：预期 `docs/designs/2026.12/verify-o1856-full-chain-review.md` 不存在，见 §1） → refine（本文档）。
>
> 本文档是 refinement design，只记录相对原设计的增量（承接的 gap、变更面、不变量、回归守卫与分阶段计划）；原设计仍是该需求的完整叙事，本文档不重述其概述、目标、非目标与完整设计正文。
>
> 状态：**P0、P1 已落地（2026-12-28）**

## 1. 追溯与输入认定

- **上游 scenario**：[`docs/scenarios/verify-o1856-full-chain.md`](../../scenarios/verify-o1856-full-chain.md)（commit `d28c811`、`4d1c308`）；AC-1..AC-7 编号在本文档保持原样。
- **原设计**：[`docs/designs/2026.12/verify-o1856-full-chain.md`](./verify-o1856-full-chain.md)（commit `55c60be`、`1f5c9ec`）。
- **review 记录（缺失）**：任务描述给出的 review 记录路径回退为原设计文档路径；仓库内不存在 `docs/designs/2026.12/verify-o1856-full-chain-review.md`，原设计顶部也没有 `> **Reviewed**` 标记。
- **缺失原因（不重跑 review，只记录证据）**：`cortana-design-review` 的前置门禁第 1 条要求「所有 phase 已落地」。原设计 §8 只有 P0 完成（`docs/designs/2026.12/verify-o1856-full-chain.md:138`），P1（`:142`，新增 `tools/verify_chain.py` 与 `tools/test_verify_chain.py`）与 P2（`:145`，回填 `implement` 行并明确后续站点记录责任）仍是 `- [ ]`；`tools/` 目录不存在，两个脚本文件均缺失；原设计 §6.1 的 `implement` 行（`:92`）仍为 `未到达`。review 站因此停在门禁，未产出 review 记录、未写 Reviewed 标记。
- **scope 认定**：因为 review 记录不存在，本文档没有 §3 GAP-N findings 与 §4 Destinations 可直接承接，也不存在标「refinement design」的 finding 需要覆盖。scope 改由上述门禁失败证据推导：补齐原设计未落地的 P1/P2，使原设计全部 phase 落地，从而让 review 站前置门禁可通过并产出正式 review 记录。该认定已在 §8 决策点 1 拍板（Option A，2026-12-28）。
- **交接路径**：本文档 P0/P1 落地并同步翻转原设计 P1/P2 复选框后，链路应回到 review 站（由 review 产出 `verify-o1856-full-chain-review.md` 与 Reviewed 标记，并按原设计 §9 决策点 3 执行 AC-5 退回重试取证），而不是直接 finalize。本文档不代写 review 记录、不改原设计的 Reviewed 状态。
- **与前序 refine 轮次的关系**：这是该设计族的首轮 refine 文档（此前无 `-refine*.md` 后代，也无 `-review.md`），无前序 refine 轮次可承接。

## 2. 范围与非目标（delta）

### 承接的 gap 与去向

因 review 记录缺失，以下 GAP 编号由本文档自建（非 review 记录的 GAP-N），每条附仓库证据与去向：

| # | gap | 证据 | 去向 |
|---|-----|------|------|
| GAP-1 | 原设计 P1 未落地：只读核验脚本与单元测试缺失 | 原设计 §8 P1（`:142`）为 `- [ ]`；`tools/` 不存在 | 本文档 §9 P0 |
| GAP-2 | 原设计 P2 未落地：§6.1 `implement` 行仍 `未到达`，后续站点记录责任未写入规则 | 原设计 §8 P2（`:145`）为 `- [ ]`；§6.1 `implement` 行（`:92`） | 本文档 §9 P1 |
| GAP-3 | review 记录缺失（GAP-1/GAP-2 导致的 review 前置门禁失败） | `docs/designs/2026.12/verify-o1856-full-chain-review.md` 不存在；原设计无 Reviewed 标记 | 不由 refine 代写；GAP-1/GAP-2 落地后回 review 站产出（§1 交接路径） |

### 非目标

- 不重跑 review、不代写 `verify-o1856-full-chain-review.md`、不改原设计的 Reviewed 状态（review 站职责）。
- 不重开原设计 §9 已决策的四个决策点（均已有 Decision 行）。
- 不改产品代码（`miniprogram/`、`cloudfunctions/` 不动）与宿主约定（`.cortana/**` 不动）。
- 不改 scenario 文档与 AC-1..AC-7 定义；不改原设计 §5 逐站判定规则与 §6 记录口径。
- 不因 review 记录缺失而重述或重设计原设计正文（原设计是单一完整叙事）。
- 宿主未声明横切约束清单（`.cortana/origins.yaml` 无 `constraints` 键；scenario §5 同），无约束条目需逐项判定。

## 3. 关键设计决策（delta）

| # | 决策 | 一句话理由 |
|---|------|-----------|
| R1 | 本文档 P0/P1 分别承接原设计 P1/P2 的未落地内容，并在落地时同步翻转原设计对应复选框 | 不新增第二套范围；原设计复选框是 review 前置门禁的判据，不翻转则 review 再次卡住 |
| R2 | `tools/verify_chain.py` 的结构性检查决定退出码；工作区洁净度作为摘要中的独立报告行 | 实现阶段验证时工作区必然含未提交改动，若洁净度参与退出码会让 P0/P1 自身验证无法通过；AC-6 由 finalize 读摘要行与 `git status --porcelain` 判定 |
| R3 | 不新增文档类目或配置，不改 `.cortana/docs.yaml` | 沿用原设计 D1：改进设计与结果记录都放在已声明的 `designs` 类目下 |

## 4. 变更面（file / contract / data shape）

| 变更面 | 现状 | 本设计 |
|--------|------|--------|
| `tools/verify_chain.py`（新增） | 不存在（`tools/` 目录不存在） | 只读核验脚本，仅 Python 标准库，不写任何仓库文件 |
| `tools/test_verify_chain.py`（新增） | 不存在 | `unittest` 用例，覆盖原设计 §7.1 的 8 条用例，纯本地文件/字符串校验 |
| 原设计 §8 P1/P2 复选框 | `- [ ]`（`:142`、`:145`） | 由本文档 P0/P1 落地时翻为 `- [x]` 并补完成日期 |
| 原设计 §6.1 记录表 `implement` 行 | `未到达`（`:92`） | 由本文档 P1 回填结论与证据（commit SHA + 脚本输出） |
| 原设计 §6 维护规则 / §11 Commitments | §6 已有通用维护条款，§11 已列三站责任；P2 待落地的是 `implement` 行回填与责任落点的确认/细化 | 由本文档 P1 补齐 `review / refine / finalize` 记录责任落点 |

### 4.1 `tools/verify_chain.py` 契约

- 入口：`python3 tools/verify_chain.py [--repo-root <path>] [--scenario <path>] [--design <path>]`；默认 `--repo-root` 为仓库根，默认检查路径为 `docs/scenarios/verify-o1856-full-chain.md` 与 `docs/designs/2026.12/verify-o1856-full-chain.md`。
- 只读：只读文件与 `git status --porcelain`，不创建/修改/删除文件。
- 检查项（对应原设计 §5/§7.1）：
  1. scenario 结构：固定六段齐全；AC-1..AC-7 齐全且每条含 Given/When/Then；含来源追溯说明；
  2. design 结构：测试设计、分阶段实施计划（`- [ ]`/`- [x]` 复选框）、待审核决策点三个必备章节；引用 scenario 相对路径；AC-1..AC-7 可见；
  3. §6 记录：§6.1 表覆盖全部站点（`analyze`、`specify`、`design`、`implement`、`review`、`refine`、`finalize`）；结论值仅限 `通过 / 失败 / 未到达 / 不适用`；`失败` 行必须附原因；
  4. 工作区洁净度：读取 `git status --porcelain`，在摘要中输出独立一行（洁净 / 不洁净），不参与退出码（见 R2）。
- 输出：逐站结论摘要（每站结论与检查结果）+ 工作区洁净行；结构性检查失败时退出码非 0 并列出失败项（含缺失段名 / 缺失 AC 编号 / 未知结论值 / 失败无原因等定位信息）。
- 解析约定：章节标题按关键词匹配（如「测试设计」「分阶段」「待审核决策点」），结论值按表格单元格精确匹配，避免对后续文档措辞改动过敏。

### 4.2 `tools/test_verify_chain.py` 契约

- `unittest`，8 条用例（沿用原设计 §7.1 清单）：scenario 通过 / 缺段 / 缺 AC / 缺 GWT；design 通过 / 缺必备章节或无复选框；记录表通过 / 未知结论值或失败无原因。
- 全部使用临时目录或内存字符串，不依赖网络、不写仓库、无慢用例。
- 运行命令：`python3 -m unittest discover -s tools -v`。

> **P0 实施注记**：`tools/verify_chain.py` 以纯函数暴露三组结构检查（`check_scenario` / `check_design` / `check_record`）与 `workspace_status`，测试全部用内存字符串构造夹具，不建临时目录也不依赖仓库真实 git 状态（§7.1 允许「临时目录或内存字符串」）；场景段按标题关键词匹配、AC 块按 `**AC-N` 标记切分，§6 记录表按表头含 `站点` / `结论` 列定位（不依赖固定行号），站点名归一化剥离反引号与括号后缀，`失败` 行以证据列非空且非占位符（`-`/`—`/`无`/`待填`/`待补充`）判为附有原因；工作区洁净度输出 `洁净` / `不洁净` / `未知（git 不可用）`，始终不参与退出码（R2）；`--repo-root` 默认取脚本所在仓库根（`Path(__file__).resolve().parent.parent`），相对 `--scenario` / `--design` 路径按该根解析。

## 5. 不变量与约束（delta）

- 只读保证：`tools/verify_chain.py` 不产生任何写操作；测试不修改仓库文件。
- 依赖约束：仅 Python 标准库；不新增根 `package.json`、CI 配置或宿主门禁命令（`.cortana/environment.yaml` 保持仅 `language: wechat-miniprogram`）。
- 记录口径不变：§6 结论取值仍为 `通过 / 失败 / 未到达 / 不适用`；任何 `失败` 行必须写原因。
- AC 对应不变：AC-1..AC-7 编号与 Given/When/Then 原样保留，不重编号。
- 原设计 §9 四个决策仍有效：记录内嵌 §6、引入只读脚本 + unittest、review 站刻意触发退回重试、AC-1 接受无 O-NNN ID。
- 横切约束：宿主未声明 `constraints` 清单，无逐项判定项（同原设计 §1）。

## 6. 回归风险与守卫

| 风险 | 守卫 |
|------|------|
| 脚本对文档措辞/标题过于严格，后续站点编辑设计文档后误报失败 | 按关键词匹配必备章节，不匹配整句；用例 5/6 覆盖缺失章节与缺失复选框 |
| §6 表格解析被新增行/反引号站点名破坏 | 按站点名归一化后比对；用例 7/8 覆盖合法/非法结论与失败无原因 |
| 工作区洁净检查导致实现阶段验证自身失败 | 洁净度只作摘要报告行、不参与退出码（R2）；用例不依赖仓库真实 git 状态 |
| 只读脚本意外写文件破坏仓库 | 脚本只使用读 API 与 `git status`；评审时核对无写操作 |
| refine 落地后忘记翻原设计复选框，review 前置门禁再次失败 | P0/P1 的 Mandatory checklist 各自包含翻转原设计对应复选框的条目（§8 决策点 2） |

## 7. 测试设计

宿主 `.cortana/environment.yaml` 仅声明 `language: wechat-miniprogram`，未声明 test / lint / gate 命令，仓库无 CI；以下命令均在本地执行。

### 7.1 自动化测试（`tools/test_verify_chain.py`，`unittest`）

被测对象为 P0 新增的 `tools/verify_chain.py`。8 条用例，全部纯本地（无慢用例、无网络）：

1. scenario 六段齐全、AC-1..AC-7 齐全且各有 Given/When/Then → 通过；
2. scenario 缺任一固定段 → 失败并指出缺失段名；
3. scenario 缺任一 AC 编号 → 失败并指出缺失编号；
4. 某 AC 缺 Given/When/Then 三行 → 失败；
5. 设计文档三个必备章节齐全且引用 scenario → 通过；
6. 设计文档缺「待审核决策点」或分阶段计划无复选框 → 失败；
7. §6 记录表覆盖全部站点且结论合法、`失败` 行附原因 → 通过；
8. 记录表出现未知结论值或 `失败` 无原因 → 失败。

运行命令：`python3 -m unittest discover -s tools -v`。

### 7.2 手工验收清单（AC ↔ 验证方式）

每条标注验证方式（`script` / `agent` / `manual`）与所需能力（`stub` / `human`）；宿主未声明 live-acceptance 工作流，验收项由本地脚本与人工核对执行：

- [x] AC-1 链路起点可建立 — 校验 scenario 六段结构、GWT、来源追溯 → `script`（`stub`，P0）—— 2026-12-28 复核：`check_scenario` PASS。
- [x] AC-2 逐站产物可核验 — 逐站核对产物路径与结构，记录 commit SHA → `script` + `manual`（`stub`，P0/P1）—— 2026-12-28 复核：`python3 tools/verify_chain.py` 结构性检查 PASS，原设计 §6.1 已记录 commit SHA。
- [ ] AC-3 评审通过后入仓并推进 — 核对平台评审接受记录与对应入仓 commit、下一站已物化 → `manual`（`human`，review 站）
- [ ] AC-4 上下游输入衔接成立 — 核对下一站任务描述携带上一站产物路径且未因缺上游中断 → `manual`（`human`，下游站）
- [ ] AC-5 退回与重试不引起断链 — 在 review 站按原设计 §9 决策点 3 触发一次退回并重试，核对同一路径更新、再次评审、接受后推进 → `manual`（`human`，review 站）
- [ ] AC-6 链路可正常收尾 — 核对链状态完成、`git status --porcelain` 为空、收尾报告已入仓 → `manual` + `script`（`human` + `stub`，finalize 站）
- [x] AC-7 验证结果可读可定位 — 核对 §6 记录表覆盖全站、结论合法、失败有原因 → `script` + `manual`（`stub`，P0/P1）—— 2026-12-28 复核：`python3 tools/verify_chain.py` §6 记录表 PASS。

## 8. 待审核决策点

1. **§1 缺失 review 记录时的 refine scope 认定** — 任务描述给出的 review 记录路径回退为原设计文档本身，仓库不存在 `verify-o1856-full-chain-review.md` 且原设计无 Reviewed 标记；本文档的 scope 应如何确定？
   - Option A（以 review 前置门禁失败证据为 gap 清单，在本文档重规划原设计未落地的 P1/P2）— 优点：直接闭合阻塞，原设计全部 phase 落地后 review 前置门禁可通过；缺点：与原设计 P1/P2 内容有重叠，落地时需同步翻转原设计复选框。
   - Option B（不写 phase，只记录 review 记录缺失并交回上游）— 优点：不重复原设计；缺点：改进设计无 phase 可落地，implement 站无下一 phase，链路停在原地。
   - Option C（先补齐一次 review 记录再产改进设计）— 优点：满足 refinement mode 的输入前提；缺点：review 前置门禁要求全部 phase 已落地，顺序不可行，且本 skill 不代写 review 记录。
   - 倾向：Option A — 以仓库事实为准，先闭合唯一可行动的阻塞（P1/P2 未落地）。
   - 决策：采用 Option A（以 review 前置门禁失败证据为 gap 清单，在本文档重规划原设计未落地的 P1/P2），2026-12-28 拍板。

2. **§4/§5 原设计复选框与记录回填的落地方式** — 本文档 P0/P1 落地时，是否同步翻转原设计 §8 的 P1/P2 复选框并回填 §6 记录？
   - Option A（在本文档各 phase 内同步更新原设计文档）— 优点：原设计全部 phase 落地后 review 前置门禁才能通过，且符合原设计 §6 维护规则「站点入仓即更新记录」；缺点：每个 phase 需同时修改改进设计与原设计两处文档。
   - Option B（由 review 或后续站点统一补翻复选框）— 优点：refine phase 只动改进设计文档；缺点：与 review 前置门禁「所有 phase 已落地」冲突，review 会再次卡住。
   - 倾向：Option A — 原设计复选框是 review 门禁的机器判据，必须在 phase 落地时同步翻转。
   - 决策：采用 Option A（在本文档各 phase 内同步更新原设计文档：翻转 P1/P2 复选框并回填 §6 记录），2026-12-28 拍板。

## 9. 分阶段实施计划

各阶段顺序落地，每个阶段一个独立提交/PR；复选框由 `/cortana-phase-implement` 扫描推进。阶段编号为本改进设计文档自有编号，括号内注明对应的原设计 phase。

- [x] **P0** ✅ (deps: 无；承接原设计 P1) — 新增只读核验脚本 `tools/verify_chain.py` 与单元测试 `tools/test_verify_chain.py`（§4.1/§4.2），覆盖原设计 §7.1 的 8 条用例；落地后同步把原设计 §8 P1 复选框翻为 `[x]` 并补完成日期（§8 决策点 2）。（**2026-12-28 完成**）Validation: `python3 -m unittest discover -s tools -v` 全绿；`python3 tools/verify_chain.py` 输出逐站结论摘要（工作区洁净度单列报告）；原设计 P1 复选框为 `[x]`。
  - Mandatory checklist:
    - [x] 解决 §8 决策点 1（缺失 review 记录时的 refine scope 认定）——已决策：Option A，以门禁失败证据为 gap 清单重规划原设计 P1/P2。
    - [x] 解决 §8 决策点 2（原设计复选框与记录回填落地方式）——已决策：Option A，在本文档各 phase 内同步更新原设计文档。
    - [x] 原设计 §7.1 的 8 条用例全部落地且通过——`tools/test_verify_chain.py` 8 条用例全绿（2026-12-28）。
    - [x] 落地后把原设计 `docs/designs/2026.12/verify-o1856-full-chain.md` §8 的 P1 复选框翻为 `[x]` 并补完成日期——已翻为 `[x]`，日期 2026-12-28。
- [x] **P1** ✅ (deps: P0；承接原设计 P2) — 按原设计 §6 维护规则回填 §6.1 `implement` 行结论与证据（含 P0 提交 SHA 与脚本输出），并把 `review / refine / finalize` 记录责任写入 §6 维护规则与 §11 Commitments；同时按原设计 §6 维护规则更新 `refine` 行记录；落地后同步把原设计 §8 P2 复选框翻为 `[x]` 并补完成日期。（**2026-12-28 完成**）Validation: 原设计 §6.1 `implement` 行有 commit 证据且结论合法；`python3 tools/verify_chain.py` 结构性检查通过；后续站点记录责任有明确落点；原设计 P2 复选框为 `[x]`。
  - Mandatory checklist:
    - [x] 落实 §8 决策点 2 的决策：本 phase 同步翻转原设计 P2 复选框并补完成日期——原设计 P2 已翻为 `[x]`，日期 2026-12-28。
    - [x] 原设计 §6.1 `implement` 行已回填 commit SHA 与证据——已回填 `1f5c9ec`、`37afdb3`、测试与脚本输出。
    - [x] 原设计 §6 维护规则 / §11 Commitments 已写明 `review / refine / finalize` 三站记录责任——已确认写入（原设计 §6 与 §11 Commitments）。
    - [x] 落地后核对原设计 §8 不再有未勾选 phase，为回到 review 站做准备——原设计 §8 P0/P1/P2 均为 `[x]`。

> **P1 实施注记**：本 phase 由 review 站 `direct_fix` 步承接落地（2026-12-28，复盘记录 GAP-1），纯文档回填；同步回填原设计 §6.1 `implement` / `review` / `refine` 行并勾选两侧 §7.2 的可脚本验证项（AC-1/AC-2/AC-7）。

## 10. 非目标（重述）

- 不重跑或代写 review 记录 — review 站职责，前置门禁通过后由其产出。
- 不改产品功能与宿主约定 — 只补原设计承诺的验证脚本与记录。
- 不改原设计已决策事项 — §9 四个决策点均已有 Decision。
- 不改链路定义与站点配置 — 它们是既有流程资产。

## 11. 后续工作

### Commitments

- 本文档 P0/P1 落地并翻转原设计 P1/P2 复选框后，回到 review 站产出 `docs/designs/2026.12/verify-o1856-full-chain-review.md` 与 Reviewed 标记，并按原设计 §9 决策点 3 在 review 站执行 AC-5 退回重试取证。
- 原设计 §6 记录的 `review / refine / finalize` 行由对应站点入仓时按维护规则回填，`finalize` 汇总总体判定。

### Deferred notes

- 若后续宿主引入自动化测试栈或 CI，可将 `tools/verify_chain.py` 接入门禁；当前不预设。
- 若后续 origins 池补齐并可回写 O-NNN 条目，可补录 AC-1 的追溯 ID；当前不预设。
