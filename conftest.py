"""
Pytest Configuration and Hook Definitions (conftest.py)

This module defines session-scoped fixtures and hooks necessary to intercept
test execution results and aggregate them for final JSON reporting.
It serves as the central control point for custom test reporting.
"""


import datetime
from typing import Any, Optional, Iterator
import pytest
from reporting.summary import ReportGenerator


@pytest.fixture(scope="session", autouse=True)
def report_generator(pytestconfig: pytest.Config) -> Iterator[ReportGenerator]:
    """
    Creates and manages a single ReportGenerator instance for the entire test session.

    The generator is stored in the pytest configuration object to ensure it is
    accessible by subsequent hooks.
    """
    gen: ReportGenerator = ReportGenerator()
    pytestconfig._report_generator = gen  # Store reference for access by hooks
    yield gen

    # Write Report after session ends
    timestamp: str = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    gen.write_json(
        path = pytestconfig.rootpath / "reports" / f"report_{timestamp}.json"
    )


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Optional[pytest.TestReport]:
    """
    Hook to collect the result (status, duration, DUT) for an individual test
    after its main execution phase ('call').
    """
    # Only process results after the main test execution phase ('call')
    if call.when != "call":
        return None

    gen: ReportGenerator = getattr(item.config, "_report_generator")

    test_name: str = getattr(item, "originalname")

    dut: str = "Unknown"
    # Check for 'dut' parameter from parametrization
    if hasattr(item, "callspec") and "dut" in item.callspec.params:
        dut = str(item.callspec.params["dut"])

    status: str
    if call.excinfo is None:
        status = "passed"
    else:
        exc: pytest.ExceptionInfo[BaseException] = call.excinfo
        # Check if the exception is a specific Skip exception
        if exc.errisinstance(pytest.skip.Exception):
            status = "skipped"
        else:
            status = "failed"

    duration: float = getattr(call, "duration", 0.0)
    # Fallback to stop-start calculation if duration field is missing/zero
    if duration == 0.0 and hasattr(call, "stop") and hasattr(call, "start"):
        duration = float(call.stop - call.start)

    gen.add(
        dut=dut,
        name=test_name,
        status=status,
        duration=round(duration, 3),
    )

    return None