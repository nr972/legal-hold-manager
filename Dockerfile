FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY lhm_app/ lhm_app/
COPY lhm_frontend/ lhm_frontend/
COPY data/sample/ data/sample/

RUN pip install --no-cache-dir .

EXPOSE 8000

CMD ["uvicorn", "lhm_app.main:app", "--host", "0.0.0.0", "--port", "8000"]
