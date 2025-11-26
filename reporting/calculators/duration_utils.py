from typing import List, Dict, Union, Tuple
from statistics import mean, median

from click.types import BoolParamType


def average(durations: List[float]) -> float:
    return round(mean(durations), 3) if durations else 0.0


def median_duration(durations: List[float]) -> float:
    return round(median(durations), 3) if durations else 0.0


def detect_outliers_iqr(
    samples: List[Tuple[str, float]]
) -> Dict[str, Union[bool, int, List[Dict[str, Union[str, float]]]]]:
    """Basic IQR outlier detection, keeping track of DUT and duration."""
    if len(samples) < 4:
        return {"has_outliers": False, "count": 0, "values": []}

    durations: List[float] = [duration for _, duration in samples]
    sorted_d = sorted(durations)
    q1 = sorted_d[len(sorted_d) // 4]
    q3 = sorted_d[len(sorted_d) * 3 // 4]
    iqr = q3 - q1

    upper = q3 + 1.5 * iqr
    outliers = [
        {"dut": dut, "duration": duration}
        for dut, duration in samples
        if duration > upper
    ]

    return {
        "has_outliers": bool(outliers),
        "count": len(outliers),
        "values": outliers,
    }
