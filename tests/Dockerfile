FROM python:3.12-slim

WORKDIR /app

# Install runtime and test dependencies
RUN pip install --no-cache-dir pytest pyyaml click

# Copy project files needed for running the tests and generating reports
COPY pyproject.toml .
COPY config.yaml .
COPY conftest.py .
COPY reporting ./reporting
COPY tests ./tests

CMD ["pytest"]


