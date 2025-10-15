# Cedolini Analysis

## Struttura Progetto
- `api`: API per le richieste
- `database`: database relazionale e non relazionale per memorizzare i dati
- `dataset`: cartella con tutti i file e i documenti necessari
- `frontend`: cartella con piccola interfaccia utente implementata con WebUI
- `parser`: posizione del parser del documento
- `rules`: implementazione RAG del modello LLM per l'analisi delle query dei payroll 

### Comandi utili per lavorare con Git
- c'è sempre un branch selezionato
- `git checkout nomebranch` cambia il branch in VS
- `git fetch origin` prende gli aggiornamenti da remoto
- `git pull origin main` aggiorna il branch locale con le modifiche da remoto
- `git merge main` unisce le modifiche del main nel branch in cui stai lavorando
- `git push origin nomebranch` per aggiornare il branch remoto origin/nomebranch con le modifiche locali
- `git branch` per vedere tutti i branch locali
- `git stash` per salvare le modifiche in stash
- `git stash pop` per riprendere le modifiche salvate

# Docker
- installare queste estensioni su VSCode: Docker (Microsoft), Dev Containers (Microsoft), Python (Microsoft), ESLint (per Node)
- installare sul proprio PC: Git, Node.js, PostgreSQL, Docker Desktop
File essenziali Docker
- `.devcontainer/devcontainer.json` così tutti lavoriamo nello stesso container
- quello da fare è `Reopen in Container` per aprire il container e lavorare lì dentro. Su docker desktop vedrete una container pronto
- per applicare le modifiche su git dovete però uscire dal container. Da fixare
- `dockerfile`: è il file principale per creare l'immagine docker
- `docker-compose.yml`: strumento per avviare più container insieme, collegati tra loro. In questo caso a noi servirà per il database ed anche per il modello LLM. Comunicano tra di loro tramite delle porte.
- ci saranno vari container ognuno con le proprie applicazioni


- wsl --shutdown
Optimize-VHD -Path "C:\Users\gabriele.greco\AppData\Local\Docker\wsl\disk\docker_data.vhdx" -Mode Full

- docker system df
- docker container prune (rimuove i container fermati)
- docker image prune -a (rimuove le immagini non collegate a container attivi)
- docker volume prune (rimuove i volumi non usati)
- docker system prune -a --volumes (pulizia completa, tutto)
- docker builder prune (controlla la cache di build)
- C:\Users\<NomeUtente>\AppData\Local\Docker\wsl\data\
- C:\Users\<NomeUtente>\AppData\Local\Docker\wsl\disk\docker_data


- docker compose build
- docker compose up
- docker compose run --rm app python main.py

- git fetch origin
- git reset --hard origin/main

- problema aspose-pdf (per rimozione del)


- docker exec -it ollama /bin/bash (per entrare dentro il container ollama)
- ollama list
- ollama pull phi3:mini


# Per far partire il tutto da terminale
- bisogna essere nella cartella corrispondente (per backend e frontend)
- backend: uvicorn main:app --reload --port 8001
- frontend: streamlit run app.py
- ollama: già partita se si ha l'app ollama
- db