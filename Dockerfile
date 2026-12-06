FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd -g 10001 sentinel \
    && useradd -u 10001 -g sentinel sentinel
COPY backend/ backend/
COPY frontend/ frontend/
RUN mkdir -p /app/database && chown sentinel:sentinel /app/database
USER sentinel
EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
