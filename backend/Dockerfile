FROM python:3.11-slim

WORKDIR /app

# Copiar requirements primero (mejor para cache de Docker)
COPY requirements.txt .

# Instalar dependencias Python directamente
# No necesitamos gcc porque usamos psycopg2-binary
RUN pip install --no-cache-dir --default-timeout=100 -r requirements.txt

# Copiar código de la aplicación
COPY . .

# Exponer puerto
EXPOSE 8000

# Comando para ejecutar
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
