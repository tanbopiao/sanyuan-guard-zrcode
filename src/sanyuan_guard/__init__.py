"""sanyuan_guard -- 三垣 · 认知稳态防护网。

把「三层稳态防护」理论框架工程化为可验证的纯标准库模块：
外层防御（纯防御不外放）→ 中层锁界（对内静定、对外化散）→
内层净化（常态稳态基底），由三态状态机（常态/应激/复位）驱动，
过载自动熔断降载，全程哈希链审计（只记指纹不记原文）。

四条不变量（代码层强制，测试层断言）：
1. 纯防御：公开接口不产生任何对外动作（无网络/进程能力）；
2. 限定范围：只护绑定主体，跨主体不串线；
3. 过载熔断：扰动密度超阈值自动降载；
4. 指纹留痕：敏感原文不入账，只记哈希指纹。

本工具管输入净化、扰动降权与状态稳态，不做网络访问控制，
不替代人工审核与专业处置。
"""

from .state import StateMachine, NORMAL, ELEVATED, RECOVER, DERATED
from .ledger import HashChainLedger, fingerprint
from .outer import inspect as outer_inspect, PASS, DAMP, BLOCK
from .middle import damp as middle_damp
from .inner import purify as inner_purify, baseline_fingerprint

__version__ = "0.1.0"

__all__ = [
    "SanyuanGuard",
    "StateMachine",
    "HashChainLedger",
    "fingerprint",
    "NORMAL",
    "ELEVATED",
    "RECOVER",
    "DERATED",
]


class SanyuanGuard:
    """三垣门面：process 一条龙，audit 全程可查。"""

    def __init__(self, subject, config=None):
        if not subject or not isinstance(subject, str):
            raise ValueError("subject is required (scope-bound invariant)")
        self.subject = subject
        self.subject_fp = fingerprint(subject)
        cfg = dict(config or {})
        self._machine = StateMachine(cfg)
        self._ledger = HashChainLedger(max_entries=cfg.get("ledger_max", 500))
        self._baseline = None
        self._frozen_baseline = None

    @property
    def state(self):
        return self._machine.state

    def process(self, text):
        """输入经外→中→内三层防护，返回处理结果。

        返回 dict：ok / verdict / text / state / signals / actions。
        被拦截的输入不产生净化文本（text 为空串）。
        """
        verdict, signals = outer_inspect(text)
        disturbance = bool(signals)
        state = self._machine.record(disturbance)

        actions = []
        clean = ""
        if verdict == BLOCK:
            self._ledger.append("block", self.subject_fp,
                                detail_fp=fingerprint(text or ""), tier="outer")
            return {
                "ok": True,
                "verdict": BLOCK,
                "text": "",
                "state": state,
                "signals": signals,
                "actions": ["blocked_at_perimeter"],
            }

        if verdict == DAMP:
            text, damp_actions = middle_damp(text, state, signals)
            actions.extend(damp_actions)
            self._ledger.append("damp", self.subject_fp,
                                detail_fp=fingerprint(text), tier="mid")
        else:
            self._ledger.append("pass", self.subject_fp,
                                detail_fp=fingerprint(text or ""), tier=None)

        clean, purify_notes = inner_purify(text, state)
        actions.extend(purify_notes)

        # 对内静定：应激/熔断档位下基线冻结，不被扰动带偏
        if state in (ELEVATED, DERATED):
            if self._frozen_baseline is None:
                self._frozen_baseline = self._baseline
        else:
            self._baseline = baseline_fingerprint(clean)
            self._frozen_baseline = None

        return {
            "ok": True,
            "verdict": verdict,
            "text": clean,
            "state": state,
            "signals": signals,
            "actions": actions,
        }

    @property
    def baseline(self):
        """当前生效基线（应激档位下返回冻结基线，对内静定）。"""
        if self.state in (ELEVATED, DERATED) and self._frozen_baseline is not None:
            return self._frozen_baseline
        return self._baseline

    def audit(self, event=None):
        """审计台账（只含指纹，不含明文）。"""
        return self._ledger.entries(event)

    def audit_summary(self):
        """审计对账摘要。"""
        return self._ledger.summary()

    def verify_chain(self):
        """审计链完整性校验。"""
        return self._ledger.verify()
