from typing import Dict, Any, List, Optional, Union, Tuple
from .calculators.duration_utils import average, median_duration, detect_outliers_iqr
from .calculators.rates import pass_rate, flakiness_index, is_flaky
from .models.dut_session import DUTSession
from .models.test_result import TestResult


class Aggregator:
    """
    Computes aggregated statistics from test session data.

    This class provides static methods to calculate metrics based on different
    grouping levels (per test, per DUT, and overall).
    """

    @staticmethod
    def per_test(sessions: Dict[str, DUTSession]) -> List[Dict[str, Any]]:
        """
        Calculates detailed metrics grouped by individual test name.

        Args:
            sessions: Dictionary of DUTSession objects keyed by DUT name.

        Returns:
            List[Dict]: List of dictionaries, where each dictionary contains
                        metrics for one unique test (e.g., pass_rate, flakiness_index).
        """
        results: Dict[str, Dict[str, Any]] = {}
        results_list: List[Dict[str, Any]] = []

        # Collect counts and duration arrays for each unique test name
        for session in sessions.values():
            for t in session.tests:
                rec: Dict[str, Any] = results.setdefault(
                    t.name,
                    {
                        "passed": 0,
                        "failed": 0,
                        "skipped": 0,
                        "samples": [],  # List[Tuple[dut, duration]]
                    },
                )
                # Use status string directly as dictionary key
                rec[t.status] = rec[t.status] + 1  # type: ignore[operator]
                rec["samples"].append((t.dut, t.duration))

        # Compute all final metrics (rates, averages, indices)
        for name, rec in results.items():
            passed: int = rec["passed"]
            failed: int = rec["failed"]
            samples: List[Tuple[str, float]] = rec["samples"]
            durs: List[float] = [duration for _, duration in samples]

            results_list.append({
                "key": name,
                "passed": passed,
                "failed": failed,
                "skipped": rec["skipped"],
                "pass_rate": pass_rate(passed, failed),
                "avg_duration": average(durs),
                "median_duration": median_duration(durs),
                "flaky": is_flaky(passed, failed),
                "flakiness_index": flakiness_index(passed, failed),
                "outliers": detect_outliers_iqr(samples),
            })

        return results_list

    @staticmethod
    def per_dut(sessions: Dict[str, DUTSession]) -> List[Dict[str, Any]]:
        """
        Calculates summary metrics grouped by Device Under Test (DUT).

        Args:
            sessions: Dictionary of DUTSession objects keyed by DUT name.

        Returns:
            List[Dict]: List of dictionaries, where each dictionary contains
                        metrics for one DUT (e.g., pass_rate, median_duration).
        """
        results: List[Dict[str, Any]] = []

        for dut, s in sessions.items():
            total: int = len(s.tests)
            # Filter for executed tests (status is not 'skipped')
            executed: List[TestResult] = [t for t in s.tests if t.status != "skipped"]

            # Count passed/failed among executed tests
            passed: int = sum(t.status == "passed" for t in executed)
            failed: int = sum(t.status == "failed" for t in executed)
            durs: List[float] = [t.duration for t in s.tests]

            results.append({
                "key": dut,
                "total_tests": total,
                "executed": len(executed),
                "passed": passed,
                "failed": failed,
                "skipped": total - len(executed), # Calculated as total minus executed
                "pass_rate": pass_rate(passed, failed),
                "avg_duration": average(durs),
                "median_duration": median_duration(durs),
            })

        return results

    @staticmethod
    def overall(sessions: Dict[str, DUTSession]) -> Dict[str, Any]:
        """
        Calculates global summary metrics across all sessions and all tests.

        Args:
            sessions: Dictionary of DUTSession objects keyed by DUT name.

        Returns:
            Dict: Dictionary containing overall system metrics (e.g., total_tests, overall pass_rate).
        """
        # Flatten all tests from all sessions into a single list
        tests: List[TestResult] = [t for s in sessions.values() for t in s.tests]
        # Filter for executed tests
        executed: List[TestResult] = [t for t in tests if t.status != "skipped"]
        durs: List[float] = [t.duration for t in tests]

        passed: int = sum(t.status == "passed" for t in executed)
        failed: int = sum(t.status == "failed" for t in executed)

        return {
            "total_sessions": len(sessions),
            "total_tests": len(tests),
            "executed": len(executed),
            "passed": passed,
            "failed": failed,
            "skipped": len(tests) - len(executed), # Calculated as total minus executed
            "pass_rate": pass_rate(passed, failed),
            "avg_duration": average(durs),
            "median_duration": median_duration(durs),
        }