# ==============================
# Dockerfile - App Python Leggera
# ==============================
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Dipendenze di sistema leggere
RUN apt-get update && apt-get install -y \
    curl git libpq-dev \
 && rm -rf /var/lib/apt/lists/*

# Copia e installa dipendenze Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia il codice
COPY . .

# Dataset e vectorstore FAISS come volume (fuori dall’immagine)
VOLUME ["/app/dataset"]

# Porta backend API (Ollama sarà in un container separato)
EXPOSE 8001

# Avvia Python direttamente
CMD ["python", "main.py"]
