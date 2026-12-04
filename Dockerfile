FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt requirements-rag.txt ./
RUN pip install --no-cache-dir -r requirements-rag.txt
COPY servicio/ servicio/
RUN useradd --create-home --uid 10001 app && mkdir /datos_rag && chown app:app /datos_rag
USER app
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=3s --retries=3 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/salud', timeout=2).read()"]
CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
