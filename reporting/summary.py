from typing import Dict, Any, List, Optional
from .aggregator import Aggregator
from .exporter import Exporter
from .models.dut_session import DUTSession
from .models.test_result import TestResult


class ReportGenerator:
    """
    Manages the collection and final aggregation of test results across all
    Devices Under Test (DUTs) and sessions.
    """
    def __init__(self) -> None:
        # Dictionary to hold active DUT sessions, keyed by DUT name (str).
        self.sessions: Dict[str, DUTSession] = {}

    def add(self, dut: str, name: str, status: str, duration: float) -> None:
        """
        Adds a single test result to the corresponding DUT session.

        If the DUT session does not exist, a new session is initialized.
        """
        if dut not in self.sessions:
            # Create a unique session ID for the new DUT session
            sid: str = f"session_{len(self.sessions)+1:03}"
            self.sessions[dut] = DUTSession(dut, sid)

        self.sessions[dut].add(
            TestResult(name, status, duration, dut, self.sessions[dut].session_id)
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Aggregates raw session data into structured reporting formats.

        Returns:
            Dict: A dictionary containing raw sessions, and aggregated views
                  (per_test, per_dut, overall).
        """
        return {
            "sessions": {
                dut: [
                    {"name": t.name, "status": t.status, "duration": t.duration}
                    for t in s.tests
                ]
                for dut, s in self.sessions.items()
            },
            # Use Aggregator methods to calculate summary statistics
            "per_test": Aggregator.per_test(self.sessions),
            "per_dut": Aggregator.per_dut(self.sessions),
            "overall": Aggregator.overall(self.sessions),
        }

    def write_json(self, path: str = "reports/report.json") -> None:
        """Writes the comprehensive report dictionary to a standard JSON file."""
        Exporter.to_json(self.to_dict(), path)
