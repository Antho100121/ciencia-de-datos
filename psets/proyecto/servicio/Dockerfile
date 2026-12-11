FROM python:3.11-slim-bookworm
WORKDIR /app
COPY servicio/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY modelado /app/modelado
COPY monitoreo /app/monitoreo
COPY servicio /app/servicio
EXPOSE 8000
CMD ["uvicorn", "servicio.api:app", "--host", "0.0.0.0", "--port", "8000"]
