"""sanyuan_guard.mcp_server -- MCP stdio 服务（可选依赖 mcp）。

暴露面（4 tools，全部只读或本地处理，无对外动作）：
- guard_process：输入经三层防护网处理，返回净化文本与状态；
- guard_state：当前防护档位与窗口计数；
- guard_audit：审计台账（只含指纹，不含明文）；
- guard_summary：审计对账摘要（含链完整性）。

「赐」类控制指令不进 MCP：越权口不挂工具总线。
启动：python -m sanyuan_guard.mcp_server（需 pip install mcp）。
"""

import os

VERSION = "0.1.0"


def build_server(subject=None):
    """构建 FastMCP 服务；mcp 未安装时抛出带指引的 ImportError。"""
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover
        raise ImportError(
            "mcp 未安装：pip install 'sanyuan-guard-zrcode[mcp]' 或 pip install mcp"
        ) from exc

    subject = subject or os.environ.get("SANYUAN_SUBJECT") or "local-agent"
    from . import SanyuanGuard

    guard = SanyuanGuard(subject=subject)
    mcp = FastMCP("sanyuan-guard")

    @mcp.tool()
    def guard_process(text: str) -> str:
        """输入经三层防护网（外层防御→中层锁界→内层净化）处理。"""
        import json

        return json.dumps(guard.process(text), ensure_ascii=False)

    @mcp.tool()
    def guard_state() -> str:
        """当前防护档位（常态/应激/复位/熔断）与窗口计数。"""
        import json

        return json.dumps(guard._machine.snapshot(), ensure_ascii=False)

    @mcp.tool()
    def guard_audit(event: str = "") -> str:
        """审计台账查询（只含指纹，不含明文）。event 可选过滤。"""
        import json

        return json.dumps(
            guard.audit(event or None), ensure_ascii=False
        )

    @mcp.tool()
    def guard_summary() -> str:
        """审计对账摘要（含哈希链完整性）。"""
        import json

        return json.dumps(guard.audit_summary(), ensure_ascii=False)

    return mcp


def main():  # pragma: no cover
    build_server().run()


if __name__ == "__main__":  # pragma: no cover
    main()
