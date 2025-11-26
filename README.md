## DUTy-calls – Real-Time Test Reporting & Monitoring

### 1. Overview and Architecture

`DUTy-calls` is a small, containerized setup that connects Pytest with a Grafana dashboard.  
The goal is to experiment with **real-time style aggregation** of test results and see them immediately in Grafana.

- **Pytest + hooks**
  - `conftest.py` uses `pytest_runtest_makereport` to collect status, duration, and DUT for each test call.
  - `ReportGenerator` (in `reporting/`) aggregates all results and writes a timestamped JSON file into `reports/`.

- **Flask JSON server**
  - `json_server/serve_json.py` exposes:
    - `/latest` → newest `report_*.json`.
    - `/<filename>` → specific report file.
  - Grafana uses `/latest` as its data source, so each new test run is reflected as soon as the report is written.

- **Grafana + Infinity data source**
  - `grafana/` contains a Grafana image with the Infinity plugin and a provisioned dashboard.
  - The Infinity data source fetches JSON from the Flask server and turns it into simple tables and charts (per test, per DUT, overall).

Real-time aggregation and monitoring were not strictly required for this assignment. They were added mainly to explore Pytest hooks and to learn how to connect tests, a small API, and a dashboard in a simple way.

### 2. Configuration-Driven Test Matrix & Simulation

The test suite is kept simple but configurable, so it is easy to “play” with the system and see how Grafana reacts.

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

### 3. Running the Solution

#### 3.1. Prerequisites

- Docker
- Docker Compose

#### 3.2. Start Grafana and the JSON API server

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

#### 3.3. Run the test suite to generate a report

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

#### 3.4. View the real-time dashboard in Grafana

1. Open Grafana in your browser: `http://localhost:3000/`.
2. Log in (default Grafana credentials, user:admin, pswd: admin).
3. Open the provisioned dashboard (defined in `grafana/dashboards/dashboard_1.json`).
4. Make sure the data source is the **Infinity** data source pointing to the Flask server’s `/latest` endpoint.
5. Trigger new test runs with:

   ```bash
   docker-compose run --rm tests pytest tests/test_suite.py
   ```

6. Refresh the dashboard (or enable auto-refresh). Because it always reads from `/latest`, the charts and tables will **automatically update to reflect the newest test session**.

### 4. Short Note on Design Choices

- The project could have been done with a single static report, but real-time aggregation with Pytest hooks was used to learn more about Pytest internals and to get a feel for how continuous test monitoring might work in practice.
- Keeping Pytest, the Flask API, and Grafana in separate services is mainly to keep responsibilities clear and to make it easier to swap or extend parts later.
- The combination of `config.yaml`, parametrized tests, and `dummy_test_execution` is meant for experimentation rather than realism, so it is straightforward to adjust DUTs, skip rules, and behavior and immediately see the effect in the dashboard.

