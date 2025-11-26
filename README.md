## DUTy-calls – Real-Time Test Reporting & Monitoring

### 1. Overview

`DUTy-calls` is a small, containerized pipeline that connects automated tests (Pytest) with a Grafana dashboard.  
Instead of only producing a static report at the end, the system **aggregates test results as they run** and makes the **latest report available** to Grafana via a lightweight Flask JSON API.

The interesting part of this project is how it uses **Pytest’s lifecycle hooks**:
- A custom `conftest.py` uses `pytest_runtest_makereport` to intercept the result of each test case right after it finishes.
- These results are fed into a central `ReportGenerator`, which keeps an in-memory representation of the full session and writes an aggregated JSON report at session end.
- A small Flask server (`json_server/serve_json.py`) exposes the latest report at `/latest`, which Grafana consumes using the **Infinity data source plugin** for pass/fail statistics, durations, and basic flakiness insights.

The setup is inspired by how continuous test monitoring on real DUTs might work. Real-time aggregation and monitoring were not strictly required for the assignment, but they were included to:
- Explore Pytest customization (hooks, parametrization, session fixtures).
- Experiment with combining test execution, aggregation, and monitoring in one simple pipeline.

### 2. System Architecture

- **Test Runner (Pytest + custom hooks)**
  - Location: `tests/`, `conftest.py`, `reporting/`
  - Runs a parameterized test suite that simulates a test matrix across multiple DUTs.
  - Uses `pytest_runtest_makereport` to:
    - Capture status (`passed/failed/skipped`) and duration of each test call.
    - Track which DUT each test instance ran on.
  - At the end of the session, `ReportGenerator.write_json(...)` writes a **timestamped JSON report** into `reports/report_YYYY-MM-DD_HH-MM-SS.json`.

- **Aggregation & Metrics**
  - Location: `reporting/`
  - `ReportGenerator` orchestrates:
    - Collection of raw results into `DUTSession` / `TestResult` objects.
    - Aggregation via `Aggregator` into:
      - `per_test`: per-test pass rates, flakiness index, durations, outliers, etc.
      - `per_dut`: summary by device (executed tests, skipped tests, pass rate).
      - `overall`: global statistics across the session.
  - `Exporter` writes these aggregated views to JSON, ready for consumption by external tools (Grafana).

- **Report API Gateway (Flask JSON server)**
  - Location: `json_server/serve_json.py`
  - Runs as a standalone microservice in Docker.
  - Mounts the `reports/` directory as `/data` and exposes:
    - `GET /latest`: returns the newest `report_*.json` file (sorted by timestamp).
    - `GET /<filename>`: direct access to specific historical JSON reports.
  - **This is the single stable URL that Grafana uses as its data source**, guaranteeing the dashboard always reflects the newest available report.

- **Monitoring Dashboard (Grafana + Infinity Plugin)**
  - Location: `grafana/`
  - Docker image extends `grafana/grafana` and installs the **yesoreyeram-infinity-datasource** plugin.
  - Provisioning:
    - Dashboards: `grafana/dashboards/dashboard_1.json`
    - Datasources: `grafana/provisioning/datasources/json.yaml`
  - The Infinity data source:
    - Fetches JSON from the Flask server’s `/latest` endpoint.
    - Applies **JQ-style transformations** to turn the aggregated JSON into:
      - Tables (e.g. per DUT summary, per test statistics).
      - Time-series or bar charts for durations, pass rates, flakiness indices.
  - Because `/latest` always serves the most recent report, **refreshing the dashboard (or using Grafana auto-refresh)** gives you **automatic updates** as soon as a new test run completes.

### 3. Configuration-Driven Test Matrix & Simulation

The dummy test suite is designed to be **configurable and “playable”**, so you can easily explore how different test behaviors affect the aggregated metrics and Grafana visuals.

- **Configuration file: `config.yaml`**
  - Defines **which DUTs exist** and **which tests are skipped per DUT**:

```yaml
dut_list:
  - DUT_A
  - DUT_B
  - DUT_C
  - DUT_D
  - DUT_E
  - DUT_F
  - DUT_G
  - DUT_H

skip_matrix:
  DUT_A:
    - test_a
    - test_b
  DUT_B:
    - test_b
  DUT_D:
    - test_c
    - test_d
    - test_e
  DUT_E:
    - test_b
```

  - `dut_list`: controls which devices are part of the simulated test matrix.
  - `skip_matrix`: maps each DUT to a list of test names that should be skipped for that DUT.
    - This is applied at runtime by `skip_if_needed(...)` in `tests/helpers.py`, using `pytest.skip` so the skip information appears correctly in the report.

- **Helpers: `tests/helpers.py`**
  - `dummy_test_execution(...)` simulates execution characteristics:

```python
def dummy_test_execution(
    success_rate: float = 0.95,
    mean_duration: float = 0.05,
    sigma: float = 0.05
) -> None:
    """
    Simulate test execution with configurable pass rate and median execution time.
    """
```

  - Parameters:
    - `success_rate`: probability that the test passes (otherwise it calls `pytest.fail`).
    - `mean_duration` and `sigma`: define a Gaussian distribution for simulated execution time.
  - By tweaking these values per test, you can change the behavior of the test suite (e.g., more flaky tests, slower DUTs) and see how the aggregated metrics and Grafana charts respond.

- **Test suite: `tests/test_suite.py`**
  - The tests are **parameterized over all DUTs** listed in `config.yaml`:

```python
@pytest.mark.parametrize("dut", DUT_LIST)
def test_a(dut):
    skip_if_needed(dut)
    dummy_test_execution(success_rate=0.99, mean_duration=0.1, sigma=0.05)

@pytest.mark.parametrize("dut", DUT_LIST)
def test_b(dut):
    skip_if_needed(dut)
    dummy_test_execution(success_rate=0.8, mean_duration=0.05, sigma=0.05)

# ... and similarly for test_c, test_d, ..., test_n
```

  - `DUT_LIST` is loaded from `config.yaml`, so adding/removing DUTs is a config change.
  - `skip_if_needed(dut)` checks the `skip_matrix` and calls `pytest.skip` when needed.
  - Each test uses `dummy_test_execution` with different `success_rate` and timing parameters, allowing:
    - Some tests to be **almost always passing and slightly slower** (e.g. `test_a`).
    - Others to be **more flaky** or **faster**.
  - This setup lets you **experiment**:
    - Change `dut_list` to simulate more/fewer devices.
    - Adjust `skip_matrix` to model partial coverage per DUT.
    - Tune `dummy_test_execution` parameters to see how flakiness and performance metrics move in Grafana.

### 4. Running the Solution

#### 4.1. Prerequisites

- Docker
- Docker Compose

#### 4.2. Start Grafana and the JSON API server

From the project root:

```bash
docker-compose up --build -d
```

This will:
- Build and start the **Grafana** container (with Infinity plugin installed).
- Build and start the **Flask JSON API** container (`json_server`), exposing:
  - `http://localhost:8000/latest` – latest JSON report (used by Grafana).
  - `http://localhost:8000/` – simple listing of available report files.
- Create and mount the shared `reports/` directory into both containers.

#### 4.3. Run the test suite to generate a report

Still from the project root:

```bash
docker-compose run --rm tests pytest tests/test_suite.py
```

What happens:
- The `tests` service:
  - Uses the `tests/Dockerfile` (Python 3.12 + `pytest`, `PyYAML`).
  - Runs the parameterized test suite defined in `tests/test_suite.py`.
  - Uses `conftest.py` to aggregate results in real time as each test finishes.
- At session end, `ReportGenerator` writes a timestamped JSON file into:
  - `/app/reports` inside the container.
  - `./reports` on the host (via bind mount).
- The Flask `json_server` immediately sees this new file under `/data` and will serve it as the newest report at `/latest`.

#### 4.4. View the real-time dashboard in Grafana

1. Open Grafana in your browser: `http://localhost:3000/`.
2. Log in (default Grafana credentials, user:admin, pswd: admin).
3. Open the provisioned dashboard (defined in `grafana/dashboards/dashboard_1.json`).
4. Make sure the data source is the **Infinity** data source pointing to the Flask server’s `/latest` endpoint.
5. Trigger new test runs with:

   ```bash
   docker-compose run --rm tests pytest tests/test_suite.py
   ```

6. Refresh the dashboard (or enable auto-refresh). Because it always reads from `/latest`, the charts and tables will **automatically update to reflect the newest test session**.

### 5. Design Decisions (Short Note)

- **Real-time aggregation via Pytest hooks**
  - Instead of only parsing a static JUnit XML or JSON after the fact, this project uses `pytest_runtest_makereport` to **listen to every test call in real time**.

- **Separation of concerns via containers**
  - The system is split into three main services:
    - Test runner (**Pytest**).
    - Report API gateway (**Flask**).
    - Visualization layer (**Grafana + Infinity**).
  - This separation keeps the structure clear and makes it easier to adjust or replace individual pieces (for example, changing the dashboard or the way tests are run).

- **Configuration-driven simulation**
  - `config.yaml` and the parameterized tests (`@pytest.mark.parametrize`) are used to:
    - Resemble a simple DUT matrix (DUT vs test names).
    - Allow quick experimentation: change YAML, re-run tests, see impact in Grafana.
  - `dummy_test_execution` provides a way to simulate different stability and performance profiles without needing real hardware.

- **Why this level of complexity (even if not strictly required)**
  - The assignment could have been solved with a simpler one-off report. The choices here were mainly motivated by:
    - Learning more about Pytest internals (hooks, config objects, session fixtures).
    - Getting some practical experience with a basic real-time reporting pipeline.
    - Trying out how to connect test execution, aggregation, and monitoring in a small, containerized setup.

