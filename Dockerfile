# UPython slim image
FROM python:3.13-slim

ENV server_port=5000

# Set the working directory to /app
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Security and performance settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy the current directory contents into the container at /app
COPY . .

# Expose port
EXPOSE $server_port

# Set environment variables for Flask
ENV FLASK_APP=run
ENV FLASK_RUN_HOST=0.0.0.0
ENV FLASK_RUN_PORT=$server_port
ENV GUNICORN_REQUEST_TIMEOUT=3600
# equals to CPUs allocated for now
ENV GUNICORN_WORKERS=2

# Run the Flask app using Gunicorn
ENTRYPOINT ["sh", "-c", "gunicorn --workers $GUNICORN_WORKERS --timeout $GUNICORN_REQUEST_TIMEOUT -b $FLASK_RUN_HOST:$FLASK_RUN_PORT $FLASK_APP:app"]