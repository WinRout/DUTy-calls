"""
Pytest Test Helper Functions

Contains utility functions for simulating test execution outcomes and duration,
and for applying skip conditions based on a configuration matrix.
"""
import random
import time
import pytest
import inspect
import yaml
from pathlib import Path
from typing import Dict, List, Any


CONFIG_PATH: Path = Path(__file__).parent.parent / "config.yaml"
with open(CONFIG_PATH) as f:
    config: Dict[str, Any] = yaml.safe_load(f)

# SKIP_MATRIX is assumed to map DUT names (str) to lists of test names (List[str])
SKIP_MATRIX: Dict[str, List[str]] = config.get("skip_matrix", {})
DUT_LIST: List[str] = config["dut_list"]


def skip_if_needed(dut: str) -> None:
    """
    Skip the test if it is configured in the skip_matrix for the given DUT.
    Automatically detects the calling test function's name.
    """
    # The caller function is at stack[1]
    test_name: str = inspect.stack()[1].function
    if test_name in SKIP_MATRIX.get(dut, []):
        pytest.skip(f"Skipped {test_name} for {dut}")


def dummy_test_execution(success_rate: float = 0.95, mean_duration: float = 0.05, sigma: float = 0.05) -> None:
    """
    Simulate test execution with configurable pass rate and median execution time.
    """
    duration: float = round(random.gauss(mean_duration, sigma), 3)
    duration = max(duration, 0.0)  # ensure non-negative
    time.sleep(duration)  # simulate actual execution

    # Simulate pass/fail outcome based on success_rate
    passed: bool = random.random() < success_rate
    if not passed:
        pytest.fail(f"Test failed (simulated)")