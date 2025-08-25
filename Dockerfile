# syntax=docker/dockerfile:1

FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PATH="/root/.local/bin:${PATH}"

WORKDIR /app

# Install runtime deps (curl for healthcheck/logging convenience)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip and install Python dependencies
RUN python -m pip install --upgrade pip

# Install app dependencies explicitly (matches pyproject.toml)
RUN pip install \
    pandas>=2.3.1 \
    plotly>=6.2.0 \
    python-dotenv>=1.1.1 \
    requests>=2.32.4 \
    streamlit>=1.46.1 \
    watchdog>=6.0.0 \
    beautifulsoup4>=4.12.3

# Copy source code
COPY . /app

# Expose Streamlit default port
EXPOSE 8501

# Create mount point for SQLite DB (persist via volume)
VOLUME ["/app/db"]

# Default command runs Streamlit app
CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0"]


