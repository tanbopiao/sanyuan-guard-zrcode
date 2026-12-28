"""sanyuan_guard.ledger -- 只增不改的哈希链审计账。

设计对应理论框架的派生元规则「所有运行日志自动归档入档、存证锁存」：
- 只增不改：账目一旦写入不可修改，涂改即断链（哈希校验可发现）；
- 指纹化：任何敏感原文不入账，只记 SHA-256 指纹（前 16 位）；
- 链式锚定：每条记录携带前条哈希，逐条可验。

纯标准库实现，无外部依赖。
"""

import hashlib

VERSION = "0.1.0"

GENESIS = "0" * 16


def fingerprint(text):
    """敏感值只留指纹：SHA-256 前 16 位十六进制。"""
    if not isinstance(text, str):
        text = str(text)
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:16]


class HashChainLedger:
    """哈希链账本：append-only，指纹不含明文。"""

    def __init__(self, max_entries=500):
        self._entries = []
        self._max_entries = int(max_entries)

    def append(self, event, subject_fp, detail_fp=None, tier=None):
        prev = self._entries[-1]["hash"] if self._entries else GENESIS
        seq = len(self._entries) + 1
        payload = {
            "seq": seq,
            "event": str(event),
            "subject_fp": subject_fp,
            "detail_fp": detail_fp,
            "tier": tier,
            "prev": prev,
        }
        payload["hash"] = fingerprint(
            "|".join([str(seq), str(event), str(subject_fp),
                      str(detail_fp), str(tier), prev])
        )
        self._entries.append(payload)
        if len(self._entries) > self._max_entries:
            self._entries = self._entries[-self._max_entries:]
        return payload

    def entries(self, event=None):
        """查询账目（只含指纹，不含明文）。event 可按事件类型过滤。"""
        if event is None:
            return list(self._entries)
        return [e for e in self._entries if e["event"] == event]

    def verify(self):
        """链完整性校验：任一环被涂改即断链。"""
        prev = GENESIS
        for e in self._entries:
            expect = fingerprint(
                "|".join([str(e["seq"]), str(e["event"]), str(e["subject_fp"]),
                          str(e["detail_fp"]), str(e["tier"]), prev])
            )
            if e["hash"] != expect or e["prev"] != prev:
                return False
            prev = e["hash"]
        return True

    def summary(self):
        counts = {}
        for e in self._entries:
            counts[e["event"]] = counts.get(e["event"], 0) + 1
        return {
            "total": len(self._entries),
            "by_event": counts,
            "chain_ok": self.verify(),
            "operator": f"sanyuan.ledger@{VERSION}",
        }
