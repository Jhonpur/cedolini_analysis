# 📊 Cedolini Analysis

Sistema intelligente per l'analisi automatica e la validazione di cedolini paga basato su normative contrattuali CCNL Terziario Confcommercio. Il progetto combina tecniche di parsing avanzato, validazione deterministica tramite regole e analisi semantica con modelli LLM per garantire la conformità e l'accuratezza dei cedolini.

---

## 🎯 Obiettivi del Progetto

Il sistema **Cedolini Analysis** è progettato per:

- **Automatizzare l'estrazione** di dati strutturati e non strutturati da documenti PDF di cedolini
- **Validare la conformità** rispetto alle normative contrattuali CCNL
- **Identificare anomalie** e potenziali errori nei calcoli retributivi
- **Fornire analisi conversazionali** tramite LLM per interrogazioni avanzate
- **Garantire la privacy** attraverso l'anonimizzazione dei dati sensibili

---

## 🏗️ Architettura del Sistema

### Struttura delle Directory

```
cedolini_analysis/
├── api/                    # API per richieste esterne
├── backend/                # Logica applicativa principale
│   ├── main.py            # FastAPI server con endpoints
│   ├── pipeline_llm.py    # Pipeline RAG con LangChain + Ollama
│   ├── known_errors.py    # Sistema di validazione basato su regole
│   └── known_anomalies.py # Definizione anomalie CCNL
├── database/               # Gestione dati
│   ├── cedolini/          # PDF originali
│   ├── json_cedolini/     # Dati estratti e anonimizzati
│   └── salvataggioDB.py   # Persistenza su PostgreSQL
├── dataset/                # Dataset e modelli
│   ├── cedolini/          # Cedolini di test
│   └── embeddings/        # VectorStores FAISS
├── frontend/               # Interfaccia utente Streamlit
│   ├── app.py             # Applicazione principale
│   └── Dockerfile.frontend
├── parser/                 # Estrazione dati da PDF
│   ├── pymupdf_estrattore.py
│   ├── pdfplumber_estrattore.py
│   ├── extract_voices.py  # Estrazione voci variabili
│   └── hashing.py         # Anonimizzazione dati
├── rules/                  # Sistema RAG per normativa
│   ├── 1_pdf_extraction.py
│   ├── 2_chunks_embeddings_vectordb.py
│   ├── 3_LLM.py
│   └── 5_query_execution.py
├── docker-compose.yml      # Orchestrazione container
├── Dockerfile.ollama       # Container LLM
├── Dockerfile.payroll      # Container applicazione
└── requirements.txt        # Dipendenze Python
```

---

## 🛠️ Stack Tecnologico

### Backend
- **FastAPI**: Framework web ad alte prestazioni per REST API
- **Python 3.11+**: Linguaggio principale
- **Uvicorn**: ASGI server per produzione

### Parsing & Estrazione Dati
- **PyMuPDF (fitz)**: Estrazione testo e metadati da PDF
- **pdfplumber**: Analisi avanzata layout e tabelle
- **Pandas**: Manipolazione dati tabulari
- **NumPy**: Calcoli numerici

### Machine Learning & NLP
- **LangChain**: Framework orchestrazione LLM
- **Ollama**: Runtime locale per modelli LLM (phi3:mini)
- **Sentence Transformers**: Modelli embedding semantici
- **HuggingFace**: Modelli pre-addestrati (all-MiniLM-L6-v2)
- **FAISS**: Vector database per similarity search
- **scikit-learn**: Algoritmi ML classici

### Database
- **PostgreSQL 15**: Database relazionale principale
- **SQLAlchemy**: ORM per interazioni DB
- **Alembic**: Migrazioni schema database
- **psycopg2**: Driver PostgreSQL

### Frontend
- **Streamlit**: Framework web interattivo per data apps
- **Pillow**: Manipolazione immagini
- **Requests**: HTTP client per comunicazione con backend

### DevOps & Containerizzazione
- **Docker**: Containerizzazione applicazioni
- **Docker Compose**: Orchestrazione multi-container
- **Git**: Version control

### Utilities
- **python-multipart**: Gestione file upload
- **rapidfuzz**: Fuzzy string matching
- **TextBlob**: Sentiment analysis base
- **tabulate**: Formattazione tabelle output
- **ipywidgets, JupyterLab**: Notebooks interattivi per sviluppo

---

## 🚀 Come Funziona

### 1️⃣ Upload e Parsing del Cedolino

Quando un cedolino PDF viene caricato:

1. **Validazione preliminare**: Controllo formato e dimensione (max 5MB)
2. **Estrazione multi-layer**:
   - `pdfplumber`: Estrae testo principale e layout
   - `PyMuPDF`: Recupera metadati aggiuntivi e font
   - `extract_voices`: Identifica voci variabili (competenze/trattenute)
3. **Anonimizzazione**: Applica hash SHA-256 a dati sensibili (CF, nome, cognome)
4. **Salvataggio**: 
   - PDF originale → `database/cedolini/`
   - JSON anonimizzato → `database/json_cedolini/`

### 2️⃣ Analisi Preliminare (Rule-Based)

Il sistema applica **regole deterministiche** basate su CCNL Terziario Confcommercio:

- **Validazione retribuzione base**: Verifica conformità livelli contrattuali
- **Controllo contributi**: Calcola percentuali INPS (9.19% lavoratore, 30% azienda)
- **Verifica TFR**: Valida calcolo 6.91% su retribuzione utile
- **Anomalie comuni**: Identifica errori ricorrenti (arrotondamenti, scaglioni, ecc.)

Ogni errore è classificato per severità:
- 🔴 **Critical**: Violazioni gravi (errori calcolo contributivo)
- 🟡 **Warning**: Anomalie da verificare (valori inattesi)
- 🔵 **Info**: Segnalazioni informative

Output: **Score 0-1**, sentiment analysis, report dettagliato anomalie.

### 3️⃣ Chat Conversazionale (RAG + LLM)

Per domande complesse, il sistema usa **Retrieval-Augmented Generation**:

1. **Embedding della query**: Trasforma domanda utente in vettore semantico
2. **Retrieval da VectorStore FAISS**:
   - Normativa CCNL → top-4 chunks rilevanti (MMR search)
   - Tabelle retributive → top-4 tabelle (similarity search)
   - Dati cedolino → semantic matching su voci variabili + altre sezioni
3. **Prompt engineering**: Costruisce prompt strutturato con:
   ```
   - Normativa recuperata
   - Tabelle di riferimento
   - Contesto cedolino specifico
   - Domanda utente
   ```
4. **Generazione risposta**: LLM (phi3:mini via Ollama) produce risposta contestuale
5. **Post-processing**: Validazione output e formattazione finale

### 4️⃣ Pipeline Dati Completa

```
PDF Upload → Parser (multi-tool) → JSON Extraction → Anonymization
                                         ↓
                                  Rule Validation
                                    ↓         ↓
                            [PASSED]      [ERRORS]
                                ↓              ↓
                           PostgreSQL    Error Report
                                ↓
                          Vectorization (FAISS)
                                ↓
                         LLM Query Interface
```

---

## 📦 Installazione e Setup

### Prerequisiti

- **Docker Desktop** (per containerizzazione)
- **Git** (per version control)
- **Node.js** (opzionale, per estensioni frontend)
- **PostgreSQL** (se non usi Docker)

### Setup con Docker (Raccomandato)

1. **Clone del repository**:
   ```bash
   git clone <repository-url>
   cd cedolini_analysis
   ```

2. **Configurazione ambiente**:
   Crea file `.env` nella root:
   ```env
   LLM_MODEL=phi3:mini
   DATABASE_URL=postgresql://postgres:postgres@db:5432/cedolini
   OLLAMA_HOST=http://ollama:11435
   ```

3. **Build e avvio container**:
   ```bash
   docker compose build
   docker compose up
   ```

   Servizi avviati:
   - Backend API: `http://localhost:8001`
   - Frontend Streamlit: `http://localhost:8501`
   - Ollama LLM: `http://localhost:11435`
   - PostgreSQL: `localhost:5433`

4. **Download modello LLM** (prima esecuzione):
   ```bash
   docker exec -it ollama /bin/bash
   ollama pull phi3:mini
   ```

### Setup Manuale (Sviluppo)

1. **Ambiente virtuale Python**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   .venv\Scripts\activate     # Windows
   ```

2. **Installazione dipendenze**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup database**:
   ```bash
   # Crea database PostgreSQL
   createdb cedolini_db
   
   # Esegui migrazioni
   alembic upgrade head
   ```

4. **Avvio servizi**:
   ```bash
   # Backend (terminale 1)
   cd backend
   uvicorn main:app --reload --port 8001
   
   # Frontend (terminale 2)
   cd frontend
   streamlit run app.py
   
   # Ollama (terminale 3 - se non già avviato)
   ollama serve
   ```

---

## 🔧 Comandi Utili

### Docker

```bash
# Pulizia completa sistema
docker system prune -a --volumes

# Rebuild completo
docker compose build --no-cache

# Logs specifici servizio
docker compose logs -f backend

# Accesso shell container
docker exec -it ollama /bin/bash
```

### Git Workflow

```bash
# Cambia branch
git checkout nome-branch

# Aggiorna da remoto
git fetch origin
git pull origin main

# Merge branch
git merge main

# Push modifiche
git push origin nome-branch

# Salva modifiche temporanee
git stash
git stash pop
```

### Database

```bash
# Accesso PostgreSQL via Docker
docker exec -it postgres-db psql -U postgres -d cedolini_db

# Backup database
docker exec postgres-db pg_dump -U postgres cedolini_db > backup.sql
```

---

## 📡 API Endpoints

### POST `/secure-upload`
Upload e analisi cedolino PDF
```json
// Request: multipart/form-data
{
  "uploaded_file": <file>
}

// Response
{
  "Messaggio": "File 'cedolino.pdf' processato correttamente.",
  "Percorso_PDF": "/path/to/pdf",
  "Percorso_JSON": "/path/to/json",
  "Dati_anonimizzati": { ... }
}
```

### GET `/list-pdf`
Lista cedolini disponibili
```json
{
  "files": ["cedolino1.pdf", "cedolino2.pdf"]
}
```

### POST `/analyze`
Query LLM su cedolino specifico
```json
// Request
{
  "pdf_name": "cedolino.pdf",
  "question": "Qual è l'importo del TFR?"
}

// Response
{
  "answer": "Il TFR maturato nel mese è di €123.45..."
}
```

### POST `/preliminary-analysis`
Validazione basata su regole
```json
// Request
{
  "pdf_name": "cedolino.pdf"
}

// Response
{
  "score": 0.85,
  "sentiment": "neutro",
  "sentiment_message": "Alcune anomalie da verificare",
  "severity_summary": {
    "critical": 0,
    "warning": 2,
    "info": 1,
    "totale": 3
  },
  "errori_trovati": [ ... ]
}
```

---

## 🧪 Testing

### Jupyter Notebooks

Il progetto include notebooks interattivi per testing:
- `testing.ipynb`: Test end-to-end pipeline
- `rules/extract_rules.ipynb`: Validazione regole normativa
- `parser/0_test_extraction.ipynb`: Test parsing PDF

### Dataset di Test

I cedolini di esempio si trovano in `dataset/cedolini/cleaned/`:
- Azienda 200 dipendenti, vari profili
- Mesi diversi per test stagionalità
- Casi edge per validazione robustezza

---

## 🔒 Privacy e Sicurezza

- **Anonimizzazione automatica**: Tutti i dati sensibili sono hashati SHA-256
- **Isolamento dati**: Container separati per DB, LLM e applicazione
- **No storage browser**: Nessun uso di localStorage/sessionStorage
- **Validazione input**: Controlli dimensione/formato file
- **CORS configurabile**: Protezione cross-origin

---

## 📈 Performance

- **Parsing PDF**: ~2-5 secondi/cedolino
- **Validazione regole**: <1 secondo
- **Query LLM**: 3-10 secondi (dipende da complessità)
- **Embedding semantico**: ~100ms/query
- **Database**: Ottimizzato per <1000 cedolini (scalabile)

---

## 🤝 Contribuire

### Branch Strategy
- `main`: Codice stabile produzione
- `develop`: Feature in sviluppo
- `feature/*`: Singole funzionalità

### Code Style
- PEP 8 per Python
- Type hints preferiti
- Docstrings per funzioni pubbliche
- Commenti per logica complessa

---

## 📝 Note Tecniche

### Limitazioni Attuali
- Modello LLM: phi3:mini (7B parametri) - considerare upgrade a phi4
- Database: PostgreSQL single-instance (considerare replication per HA)
- Frontend: Streamlit (considerare migration a React per scalabilità)

### Roadmap
- [ ] Supporto multi-CCNL
- [ ] Export report Excel/PDF
- [ ] API autenticazione JWT
- [ ] Dashboard analytics avanzato
- [ ] OCR per cedolini scansionati
- [ ] Batch processing cedolini multipli

---

## 📄 Licenza

Proprietario - AGM Solutions

---

## 👥 Team

Sviluppato da AGM Solutions
- Backend & ML: Sistema di validazione e pipeline LLM
- Parsing: Estrattori multi-tool per PDF
- Frontend: Interfaccia Streamlit

---

## 📞 Supporto

Per issue o domande:
- Repository Issues: <repository-url>/issues
- Email: support@agmsolutions.it

---

**Versione**: 1.0.0  
**Ultimo aggiornamento**: Ottobre 2025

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