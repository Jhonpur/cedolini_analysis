# Frontend WebUI

<!-- FROM node:18-alpine

WORKDIR /usr/src/app

COPY package*.json ./
RUN npm install

COPY . .

EXPOSE 3001
CMD ["npm", "start"] -->


# OpenWebUI


- Non devo scrivere codice come in React, ma devo preparare dei tools in JSON o Python
- OpenWebUI usa la connessione diretta a ollama, quindi si può conversare in real-tie con il modello e grazie ai tool si possono richiamare i diversi endpoint



# dockerfile openwebui
🔍 Spiegazione passo-passo
🧩 Fase 1 – Node Builder

Usa node:20 per compilare il frontend Svelte.

Installa le dipendenze e crea la build statica (npm run build → produce /app/build).

🧩 Fase 2 – Python Backend

Usa python:3.11-slim per un’immagine leggera.

Installa le dipendenze dal requirements.txt di Open WebUI.

Copia dentro:

il backend Python (/backend)

il frontend statico già buildato (/frontend/build)

Avvia il backend integrato con FastAPI, che serve anche i file statici.





dentro open-web ui

npm install --legacy-peer-deps // per problema legato a dipendenzenp