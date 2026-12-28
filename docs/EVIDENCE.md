# EVIDENCE.md — 声明即对账

> 原则：只写真实跑过的命令与结果。每条声称对应可复现命令与预期输出。

## 对账表

| 产品声称 | 证据类型 | 如何复现 | 预期结果 |
|---|---|---|---|
| 核心库纯标准库零依赖 | 静态检查 | `python -m unittest tests.test_sanyuan_guard.TestDefenseOnlyInvariant` | OK（无网络/进程能力导入） |
| 注入类输入可拦截 | 单测 | `python -m unittest tests.test_sanyuan_guard.TestOuterPerimeter.test_block_injection` | OK |
| 敏感行净化且原文不保留 | 单测 | `python -m unittest tests.test_sanyuan_guard.TestInnerPurifier.test_redact_sensitive_line` | OK |
| 应激档自动升降、安静后回落 | 单测 | `python -m unittest tests.test_sanyuan_guard.TestStateMachine` | OK |
| 过载自动熔断降载 | 单测 | `python -m unittest tests.test_sanyuan_guard.TestStateMachine.test_breaker_derates` | OK |
| 审计账只增不改、涂改即断链 | 单测 | `python -m unittest tests.test_sanyuan_guard.TestLedger` | OK |
| 跨主体不串线 | 单测 | `python -m unittest tests.test_sanyuan_guard.TestSanyuanGuardFacade.test_scope_isolation` | OK |
| MCP 服务 4 工具可用、7 项行为断言 | 端到端 | `pip install "sanyuan-guard-zrcode[mcp]" && python mcp_verify.py` | `8 passed, 0 failed` |

## 一键复现

```bash
git clone https://github.com/tanbopiao/sanyuan-guard-zrcode.git
cd sanyuan-guard-zrcode
pip install -e ".[mcp]"
python -m unittest discover -s tests && python mcp_verify.py
```

预期：`Ran 33 tests ... OK` ＋ `8 passed, 0 failed`。

## 验证记录

- 2026-12-29：单测 33/33 全绿（Python 3.11，纯标准库）；端到端 stdio 8/8 全过（list_tools 4 工具＋7 项行为断言：净化直通、注入拦截、敏感净化、指纹审计、链校验、状态可查、应激升档）。
