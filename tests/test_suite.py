"""
Simulated Pytest Suite for Report Generation Testing

This module contains parameterized test functions designed to simulate the execution
of a large test suite against multiple Devices Under Test (DUTs).

The primary goal is to generate diverse and statistically realistic test results
(including passed, failed, skipped, and varying durations) to thoroughly test the
functionality of the custom report aggregation hooks defined in conftest.py
and the data visualization capabilities in Grafana.
"""


import pytest
import yaml
from .helpers import dummy_test_execution
from .helpers import skip_if_needed
from pathlib import Path


CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"
with open(CONFIG_PATH) as f:
    config = yaml.safe_load(f)

DUT_LIST = config["dut_list"]


@pytest.mark.parametrize("dut", DUT_LIST)
def test_a(dut):
    skip_if_needed(dut)
    dummy_test_execution(success_rate=0.99, mean_duration=0.1, sigma=0.05)

@pytest.mark.parametrize("dut", DUT_LIST)
def test_b(dut):
    skip_if_needed(dut)
    dummy_test_execution(success_rate=0.8, mean_duration=0.05, sigma=0.05)

@pytest.mark.parametrize("dut", DUT_LIST)
def test_c(dut):
    skip_if_needed(dut)
    dummy_test_execution(success_rate=0.9, mean_duration=0.1, sigma=0.05)

@pytest.mark.parametrize("dut", DUT_LIST)
def test_d(dut):
    skip_if_needed(dut)
    dummy_test_execution(success_rate=0.85, mean_duration=0.03, sigma=0.05)

@pytest.mark.parametrize("dut", DUT_LIST)
def test_e(dut):
    skip_if_needed(dut)
    dummy_test_execution(success_rate=0.5, mean_duration=0.14, sigma=0.05)

@pytest.mark.parametrize("dut", DUT_LIST)
def test_f(dut):
    skip_if_needed(dut)
    dummy_test_execution()

@pytest.mark.parametrize("dut", DUT_LIST)
def test_g(dut):
    skip_if_needed(dut)
    dummy_test_execution()

@pytest.mark.parametrize("dut", DUT_LIST)
def test_h(dut):
    skip_if_needed(dut)
    dummy_test_execution()

@pytest.mark.parametrize("dut", DUT_LIST)
def test_i(dut):
    skip_if_needed(dut)
    dummy_test_execution()

@pytest.mark.parametrize("dut", DUT_LIST)
def test_j(dut):
    skip_if_needed(dut)
    dummy_test_execution()

@pytest.mark.parametrize("dut", DUT_LIST)
def test_k(dut):
    skip_if_needed(dut)
    dummy_test_execution()

@pytest.mark.parametrize("dut", DUT_LIST)
def test_l(dut):
    skip_if_needed(dut)
    dummy_test_execution()

@pytest.mark.parametrize("dut", DUT_LIST)
def test_m(dut):
    skip_if_needed(dut)
    dummy_test_execution()

@pytest.mark.parametrize("dut", DUT_LIST)
def test_n(dut):
    skip_if_needed(dut)
    dummy_test_execution()