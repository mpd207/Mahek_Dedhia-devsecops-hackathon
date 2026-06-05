# Use a specific, slim Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Create a non-root user
RUN useradd -m appuser

# Copy only the requirements file first to leverage Docker cache
COPY requirements.txt .

# Update package lists and upgrade system packages to apply latest security patches
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

# Upgrade pip, setuptools, and wheel to get rid of vulnerable pre-installed versions
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Install dependencies securely without cache
RUN pip install --no-cache-dir -r requirements.txt

# Copy only the required application code
COPY app.py .

# Ensure ownership of the application files belongs to the non-root user
RUN chown -R appuser:appuser /app

# Switch to the non-root user
USER appuser

# Expose the application port
EXPOSE 5000

# Start the Flask app
CMD ["python", "app.py"]
