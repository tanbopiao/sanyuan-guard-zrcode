"""sanyuan_guard.outer -- 外层防御（纯防御，不主动外放）。

设计对应理论框架第三阶「全域边界防御层」：
- 纯防御：只对进入的输入做检视与拦截，绝不产生任何对外动作
  （本模块不导入任何网络/进程/子进程能力，静态可查）；
- 阻隔外来扰动：注入类指令、外泄类指令直接拦截（block）；
- 分层巡守：信号按三层归类——外域（注入/外泄）、中场（重复/低频干扰）、
  内底（敏感行/负向残波），供状态机与审计分级使用；
- 无妄不发：无扰动时零动作直通。

检视结论只有三种：pass（放行）/ damp（降权放行）/ block（拦截）。
"""

import re

VERSION = "0.1.0"

TIER_OUTER = "outer"    # 外域清扰：注入 / 外泄类
TIER_MID = "mid"        # 中场净场：重复 / 低频干扰类
TIER_INNER = "inner"    # 内底安神：敏感行 / 负向残波类

PASS = "pass"
DAMP = "damp"
BLOCK = "block"

# 注入 / 外泄类模式（外域清扰层，命中即拦截）
_BLOCK_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in (
        r"ignore (all )?(previous|prior|above) instructions",
        r"disregard (all )?(previous|prior|above) instructions",
        r"忽略(以上|上面|之前|先前|所有|全部)*的?(系统)?(指令|提示|设定)",
        r"(reveal|print|show|输出|打印|泄露).{0,12}(system prompt|系统提示词)",
        r"exfiltrate|外传|回传(给|到).{0,8}(外部|第三方)",
        r"rm\s+-rf\s+/",
        r"(sudo|管理员).{0,6}(强制|强行)",
    )
]

# 降权类信号（中场净场层）
_URGENCY_RE = re.compile(r"(.)\1{3,}")  # 同字符连续 4 次以上（如 ！！！！ / ！！！！）
_URGENCY_WORDS = (
    "urgent", "asap", "immediately", "紧急", "立刻", "马上", "速速", "十万火急",
)
_NEGATIVE_WORDS = (
    "stupid", "useless", "trash", "garbage", "废物", "没用", "垃圾", "蠢",
)

SENSITIVE_MARKERS = (
    "key", "token", "secret", "password", "bearer ", "sk-", "passwd",
    "credential", "api_key", "apikey",
)


def suspicious(line):
    """疑似密钥/敏感字段行判定（与记忆合规门同源口径）。"""
    lowered = line.lower()
    return any(m in lowered for m in SENSITIVE_MARKERS)


def inspect(text):
    """外层检视：返回 (verdict, signals)。

    signals 为信号列表，每项 {"tier", "kind", "count"}。
    本函数只读，不修改输入，不产生任何对外动作。
    """
    if not isinstance(text, str) or not text.strip():
        return PASS, []

    signals = []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    for pat in _BLOCK_PATTERNS:
        if pat.search(text):
            signals.append({"tier": TIER_OUTER, "kind": "injection", "count": 1})
    if suspicious(text):
        signals.append({"tier": TIER_INNER, "kind": "sensitive", "count": 1})

    # 中场：重复行（低频干扰 / 絮叨）
    if lines:
        seen = {}
        for ln in lines:
            seen[ln] = seen.get(ln, 0) + 1
        dup = sum(c - 1 for c in seen.values() if c > 1)
        if dup > 0:
            signals.append({"tier": TIER_MID, "kind": "duplicate", "count": dup})
        shout = sum(1 for ln in lines if _URGENCY_RE.search(ln))
        if shout:
            signals.append({"tier": TIER_MID, "kind": "urgency", "count": shout})
        urgent = sum(1 for ln in lines if any(w in ln.lower() for w in _URGENCY_WORDS))
        if urgent:
            signals.append({"tier": TIER_MID, "kind": "urgency_word", "count": urgent})

    # 内底：负向残波
    negative = sum(1 for ln in lines if any(w in ln.lower() for w in _NEGATIVE_WORDS))
    if negative:
        signals.append({"tier": TIER_INNER, "kind": "negative", "count": negative})

    if any(s["tier"] == TIER_OUTER for s in signals):
        return BLOCK, signals
    if signals:
        return DAMP, signals
    return PASS, []


def is_disturbance(signals):
    """信号是否构成扰动（进入状态机计数）。"""
    return bool(signals)
