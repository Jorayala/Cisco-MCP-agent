# Mirror of docker.io/library/python — avoids Docker Hub anonymous rate limits during build
FROM public.ecr.aws/docker/library/python:3.11-slim

WORKDIR /app

# Install Python dependencies
RUN pip install --no-cache-dir \
    fastapi==0.115.5 \
    uvicorn==0.32.1 \
    numpy==1.26.4 \
    pydantic==2.10.3

# Copy the API service
COPY ./cts_api_service.py /app/

# Expose port
EXPOSE 8004

# Run the service
CMD ["uvicorn", "cts_api_service:app", "--host", "0.0.0.0", "--port", "8004"]

