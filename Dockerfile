# Multi-stage Dockerfile for Student Doubt Clarification System
# Stage 1: Build stage
FROM python:3.11-slim AS builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy Python dependencies from builder
COPY --from=builder /root/.local /root/.local

# Copy application files
COPY backend/ ./backend/
COPY app.py .
COPY requirements.txt .

# Set PATH to use installed packages
ENV PATH=/root/.local/bin:$PATH

# Create directory for database
RUN mkdir -p /app/backend

# Expose ports
EXPOSE 8000 8501

# Health check for backend
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command: start both backend and frontend
CMD ["sh", "-c", "cd /app/backend && python main.py & sleep 3 && cd /app && streamlit run app.py --server.port=8501 --server.address=0.0.0.0"]
