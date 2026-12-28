"""sanyuan_guard.state -- 三态状态机（常态 / 应激 / 复位）＋过载熔断。

设计对应理论框架的「自治触发元规则」：
- 常态模式：静默后台常驻，轻量净化，不干扰正常输入；
- 应激模式：扰动出现时逐级自动展开，过滤加严、基线冻结；
- 复位模式：扰动消散后自动内敛回归常态，不滞留过量状态。

另设熔断档（DERATED）：扰动密度超过硬阈值时自动降载，
只保留最小安全处理并全程留痕（过载自动降载，维持稳态平衡）。

状态流转全自动，无手动激活入口（常驻自治，无需召请）。
"""

VERSION = "0.1.0"

NORMAL = "NORMAL"
ELEVATED = "ELEVATED"
RECOVER = "RECOVER"
DERATED = "DERATED"

_ALL_STATES = (NORMAL, ELEVATED, RECOVER, DERATED)


class StateMachine:
    """滚动窗口状态机：扰动计数驱动升档，静默计数驱动回落。"""

    def __init__(self, config=None, **overrides):
        cfg = dict(config or {})
        cfg.update({k: v for k, v in overrides.items() if v is not None})
        self.window_size = int(cfg.get("window_size", 20))
        self.escalate_threshold = int(cfg.get("escalate_threshold", 3))
        self.recover_quiet = int(cfg.get("recover_quiet", 5))
        self.breaker_ratio = float(cfg.get("breaker_ratio", 0.5))
        self.breaker_min = int(cfg.get("breaker_min", 6))
        if self.window_size < 1 or self.escalate_threshold < 1:
            raise ValueError("window_size and escalate_threshold must be >= 1")
        self._recent = []  # (is_disturbance: bool)

    @property
    def state(self):
        recent = self._recent[-self.window_size:]
        disturbances = sum(1 for d in recent if d)
        if len(recent) >= self.breaker_min and disturbances / len(recent) >= self.breaker_ratio:
            return DERATED
        # 回落优先：尾部连续静默达到复位阈值，即开始回落复位
        quiet_tail = 0
        for d in reversed(self._recent):
            if d:
                break
            quiet_tail += 1
        if self._recent and quiet_tail >= self.recover_quiet:
            return RECOVER if disturbances > 0 else NORMAL
        if disturbances >= self.escalate_threshold:
            return ELEVATED
        return NORMAL

    def record(self, is_disturbance):
        """记录一次处理结果（True=检出扰动），并返回当前状态。"""
        self._recent.append(bool(is_disturbance))
        if len(self._recent) > self.window_size * 2:
            self._recent = self._recent[-self.window_size * 2:]
        return self.state

    def counts(self):
        recent = self._recent[-self.window_size:]
        return {
            "window": len(recent),
            "disturbances": sum(1 for d in recent if d),
            "quiet": sum(1 for d in recent if not d),
        }

    def snapshot(self):
        return {
            "state": self.state,
            "counts": self.counts(),
            "operator": f"sanyuan.state@{VERSION}",
        }
