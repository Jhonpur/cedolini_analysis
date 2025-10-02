# -----------------------------
# Stage 1: Python Environment
# -----------------------------
FROM python:3.11-slim AS python-base

# Impostazioni base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Aggiorna pacchetti e installa dipendenze comuni
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

# Crea virtualenv per il progetto
WORKDIR /app
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copia requirements (se già definiti)
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

# -----------------------------
# Stage 2: Node + WebUI
# -----------------------------
# Stage Node
#FROM node:20-slim AS node-base


# WORKDIR /app
# da scommentare quando sarà implementato il frontend
# COPY package*.json ./ 
# RUN npm install

# -----------------------------
# Stage 3: Final image
# -----------------------------
FROM python:3.11-slim

# Imposta path del venv
ENV PATH="/opt/venv/bin:$PATH"

# Copia da python-base
COPY --from=python-base /opt/venv /opt/venv

# Copia da node-base
#COPY --from=node-base /app/node_modules /app/node_modules

# Copia codice sorgente
WORKDIR /app
COPY . .

# Espone porte per API e WebUI + jupyter
EXPOSE 8000 3000 8888

# Comando di default (FastAPI + WebUI)
# CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port 8000"] # & npm run dev --prefix webui

# Comando di default (FastAPI + WebUI)
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload"]