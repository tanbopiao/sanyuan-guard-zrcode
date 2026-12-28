---
name: sanyuan-guard
description: 三垣·认知稳态防护网：给智能体输入流做三层防护（外层防御/中层锁界/内层净化）的纯标准库模块，含 MCP stdio 服务。需要净化智能体输入、拦截注入类指令、稳定会话状态时使用。
---

# 三垣 · 认知稳态防护网（sanyuan-guard）

## 何时使用

- 智能体输入流需要先净化再进上下文（敏感行、重复絮叨、急迫轰炸、注入指令）；
- 需要拦截注入类/外泄类输入（ignore previous instructions、忽略以上指令等）；
- 长会话状态被扰动带偏，需要稳态基线与自动升降档；
- 需要全程可审计（哈希链、只记指纹）。

## 最小用法

```python
from sanyuan_guard import SanyuanGuard

guard = SanyuanGuard(subject="my-agent")
r = guard.process("任意输入文本")
# r = {"ok": True, "verdict": "pass|damp|block", "text": 净化后文本,
#      "state": "NORMAL|ELEVATED|RECOVER|DERATED", "signals": [...], "actions": [...]}
```

## MCP 接入

```bash
pip install "sanyuan-guard-zrcode[mcp]"
claude mcp add sanyuan-guard -- python -m sanyuan_guard.mcp_server
```

4 个工具：`guard_process`（三层防护处理）、`guard_state`（档位与计数）、`guard_audit`（台账，只含指纹）、`guard_summary`（对账摘要）。

## 边界

管内容净化与状态稳态；不做网络访问控制，不替代人工审核。检测为启发式，不承诺拦截全部注入。
