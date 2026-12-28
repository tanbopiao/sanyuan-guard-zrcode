"""sanyuan_guard.middle -- 中层锁界（对内静定，对外化散）。

设计对应理论框架第二阶「星网锁界」：
- 对内静定：应激/熔断档下基线冻结，内部状态不被扰动带偏；
- 对外化散：对降权类输入做结构化中和——折叠重复行、
  收敛连续标点、截断超长行；不改写语义，只降扰动烈度；
- 遇扰升维：扰动越强，中和动作越多（由状态档位驱动）；
- 无事内敛：常态下除必要去重外零改写。
"""

import re

VERSION = "0.1.0"

MAX_LINE = 500

_PUNCT_RUN = re.compile(r"([！!？?。.])\1{2,}")


def damp(text, state, signals):
    """按档位中和扰动烈度，返回 (text, actions)。

    actions 记录实际发生的中和动作，供审计与测试断言。
    """
    actions = []
    if not isinstance(text, str):
        return text, actions

    lines = text.splitlines()

    # 中和一：折叠连续标点（应激及以上档位）
    if state in ("ELEVATED", "DERATED") and any(
        s["kind"] in ("urgency", "urgency_word") for s in signals
    ):
        lines = [_PUNCT_RUN.sub(r"\1", ln) for ln in lines]
        actions.append("collapse_punctuation")

    # 中和二：折叠连续重复行（应激及以上档位）
    if state in ("ELEVATED", "DERATED") and any(
        s["kind"] == "duplicate" for s in signals
    ):
        out, prev = [], None
        dup_dropped = 0
        for ln in lines:
            if ln.strip() and ln.strip() == prev:
                dup_dropped += 1
                continue
            out.append(ln)
            prev = ln.strip()
        if dup_dropped:
            lines = out
            actions.append(f"drop_consecutive_duplicates({dup_dropped})")

    # 中和三：超长行截断（全档位，防上下文冲击）
    trimmed = False
    capped = []
    for ln in lines:
        if len(ln) > MAX_LINE:
            capped.append(ln[:MAX_LINE])
            trimmed = True
        else:
            capped.append(ln)
    if trimmed:
        lines = capped
        actions.append("truncate_long_lines")

    # 对内静定：应激/熔断档位下由门面冻结基线（见 facade.process）
    if state in ("ELEVATED", "DERATED"):
        actions.append("baseline_frozen")

    return "\n".join(lines), actions
