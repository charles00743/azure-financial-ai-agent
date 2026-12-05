
# 1. Select the Python base image
FROM python:3.14-slim

# 2. Configure Python runtime behavior
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Set the application working directory
WORKDIR /app

# 4. Copy dependency configuration files
COPY requirements.txt constraints.txt ./

# 5. Install Python dependencies
RUN pip install --no-cache-dir \
    -r requirements.txt \
    -c constraints.txt

# 6. Copy application source code
COPY . .

# 7. Document application ports
EXPOSE 8000 8001

# 8. Define the default startup command
CMD ["python", "-m", "uvicorn", "agent_api:app", "--app-dir", "05_api_deployment", "--host", "0.0.0.0", "--port", "8001"]
