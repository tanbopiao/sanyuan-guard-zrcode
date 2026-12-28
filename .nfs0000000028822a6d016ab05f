# AGENTS.md — 给智能体的仓库说明

## 这是什么

`sanyuan_guard`：三层认知稳态防护网（外层防御 → 中层锁界 → 内层净化），纯标准库 Python 包，附可选 MCP stdio 服务。设计底稿见 `docs/mapping.md`。

## 快速事实

- 包名：`sanyuan-guard-zrcode`（PyPI）/ 导入名 `sanyuan_guard`
- 依赖：核心零依赖（纯标准库）；MCP 服务需 `mcp`（extra: `[mcp]`）
- Python：>= 3.8
- 测试：`python -m unittest discover -s tests`（33 项）
- 端到端：`python mcp_verify.py`（需 `mcp`，8 项断言）

## 架构（处理顺序）

```
输入 → outer.inspect（检视：pass/damp/block）
     → block: 拦截留痕，结束
     → middle.damp（按档位中和：折叠重复/标点、截断）
     → inner.purify（敏感行占位、空振行剔除）
     → state.record（状态机计数：NORMAL/ELEVATED/RECOVER/DERATED）
     → ledger.append（哈希链留痕，只记指纹）
```

## 硬性不变量（改代码前必读）

1. **纯防御**：不得引入 socket/subprocess/urllib 等任何对外能力（有静态检查测试）；
2. **限定范围**：`SanyuanGuard(subject=...)` 必填，跨主体不串线；
3. **指纹留痕**：任何敏感原文不得写入台账或返回结果（只记 SHA-256 前 16 位）；
4. **全自动触发**：状态机无手动激活入口。

## 改动纪律

- 改检测规则先跑 `tests/test_sanyuan_guard.py`，全绿再提交；
- 新增信号类型在 `outer.py` 登记 tier（outer/mid/inner）；
- 对外文档保持中性工程语言，边界声明（不做网络访问控制）不得删除。
