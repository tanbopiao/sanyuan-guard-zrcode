# Contributing

1. 改动前读 AGENTS.md 的硬性不变量（纯防御、限定范围、指纹留痕、全自动触发）。
2. 提交前跑 `python -m unittest discover -s tests`，全绿再提。
3. 新增检测信号在 `src/sanyuan_guard/outer.py` 登记 tier。
4. 对外文档保持中性工程语言；边界声明（不做网络访问控制）不得删除。
