FROM python:3.12-slim
RUN mkdir -p /app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api.py /app/
RUN pip install -r requirements.txt
CMD ["fastapi", "run"]