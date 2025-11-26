"""
Pytest JSON API Server for Grafana Infinity Data Source

This simple Flask application serves the latest Pytest JSON report
to a monitoring system (like Grafana). It is designed to run as a
containerized microservice alongside Grafana.

Endpoint: /latest - Used by Grafana for real-time dashboard data.
Endpoint: /<path:filename> - Used for accessing historical or specific reports.
"""


from flask import Flask, send_file
from pathlib import Path


app = Flask(__name__)
DATA_DIR = Path("/data")  # Mounted volume with JSON files


@app.route("/latest")
def latest_report():
    json_files = sorted(DATA_DIR.glob("report_*.json"))
    if not json_files:
        return "No JSON report found", 404
    latest_file = json_files[-1]  # Last file = newest
    return send_file(latest_file, mimetype="application/json")

@app.route("/<path:filename>")
def serve_file(filename):
    file_path = DATA_DIR / filename
    if not file_path.exists():
        return "File not found", 404
    return send_file(file_path, mimetype="application/json")

@app.route("/")
def list_files():
    return "<br>".join(f.name for f in DATA_DIR.glob("*.json"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
