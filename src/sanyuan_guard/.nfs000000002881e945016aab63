"""sanyuan_guard.inner -- 内层净化（常态稳态基底）。

设计对应理论框架第一阶「本命场」：
- 常态静默自持：无扰动时低功耗，仅做最小清理（控制字符、行尾空白）；
- 自动净化杂频：剔除纯标点/纯符号的空振行；
- 负向残波清理：敏感行以占位符替换（原文不保留、不外传）；
- 固守基线：维护近期净输入的稳定指纹，作为「稳态」参照。
"""

import hashlib

from .outer import suspicious

VERSION = "0.1.0"

REDACTED = "[已净化]"


def purify(text, state):
    """内层净化：返回 (clean_text, notes)。

    notes 记录实际发生的净化动作。
    """
    notes = []
    if not isinstance(text, str):
        return text, notes

    out_lines = []
    for ln in text.splitlines():
        cleaned = ln.rstrip()
        if cleaned != ln:
            notes.append("trim_trailing")
        stripped = cleaned.strip()
        if stripped and suspicious(stripped):
            out_lines.append(REDACTED)
            notes.append("redact_sensitive")
            continue
        # 空振行：仅由标点/符号构成且无任何文字
        if stripped and not any(ch.isalnum() or "\u4e00" <= ch <= "\u9fff" for ch in stripped):
            notes.append("drop_noise_line")
            continue
        out_lines.append(cleaned)

    clean = "\n".join(out_lines)
    return clean, notes


def baseline_fingerprint(clean_text):
    """稳态基线指纹：近期净输入的稳定哈希（只留指纹）。"""
    return hashlib.sha256(clean_text.encode("utf-8", "replace")).hexdigest()[:16]
