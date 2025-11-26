def pass_rate(passed: int, failed: int) -> float:
    total = passed + failed
    return round(passed / total * 100, 2) if total else 0.0


def flakiness_index(passed: int, failed: int) -> float:
    """
    Metric: ratio of the minority result
    50/50 → 0.5
    80/20 → 0.2
    """
    total = passed + failed
    return round(min(passed, failed) / total, 3) if total else 0.0


def is_flaky(passed: int, failed: int) -> bool:
    return passed > 0 and failed > 0
