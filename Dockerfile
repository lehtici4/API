FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api.py .

# não roda como root dentro do container
RUN useradd --create-home --uid 10001 app
USER app

EXPOSE 8000
# a API_KEY vem de fora: docker run -e API_KEY=...
CMD ["fastapi", "run", "api.py", "--port", "8000"]
