# json_server/Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install Flask
RUN pip install --no-cache-dir flask

# Copy server script
COPY serve_json.py .

# Expose port
EXPOSE 8000

CMD ["python", "serve_json.py"]
