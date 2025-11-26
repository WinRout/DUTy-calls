from dataclasses import dataclass


@dataclass
class TestResult:
    name: str
    status: str
    duration: float
    dut: str
    session_id: str
