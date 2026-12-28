# 架构变更日志（architecture changelog）

> 条目约定：每次 `cortana-scenario-finalize` 收尾追加一条（只追加、不改写历史）：日期开头、至多三行，
> 写明摘要（有/无架构变化）、链名、scenario / 设计文档链接；若记录架构级决策，附 ADR 链接。
> 稳态架构图见同目录 `architecture.md`（本宿主尚未提供该文件）。

## 2026-12-28 — verify o1856 full chain — 无架构变化（no architecture change）
- 链：`chain/6b326c98579d07020d63ce39`；scenario：[`verify-o1856-full-chain.md`](../scenarios/verify-o1856-full-chain.md)。
- 设计族：[`verify-o1856-full-chain.md`](../designs/2026.12/verify-o1856-full-chain.md)、[`verify-o1856-full-chain-refine.md`](../designs/2026.12/verify-o1856-full-chain-refine.md)（review 记录：[`verify-o1856-full-chain-review.md`](../designs/2026.12/verify-o1856-full-chain-review.md)）。
- 落地仅新增只读核验工具 `tools/verify_chain.py` 与单元测试 `tools/test_verify_chain.py`，未改变 `miniprogram/`、`cloudfunctions/notifier/` 的架构形态；无 ADR。
