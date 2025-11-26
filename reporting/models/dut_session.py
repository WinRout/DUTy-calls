from dataclasses import dataclass, field
from typing import List
from .test_result import TestResult


@dataclass
class DUTSession:
    dut: str
    session_id: str
    tests: List[TestResult] = field(default_factory=list)

    def add(self, result: TestResult) -> None:
        self.tests.append(result)
