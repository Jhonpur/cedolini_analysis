# Documentazione Backend - Payroll AGM


Questo backend, sviluppato con FastAPI, è il motore principale per la gestione, analisi e interrogazione dei cedolini paga (PDF) caricati tramite frontend. Supporta:
- Upload sicuro dei cedolini
- Parsing e anonimizzazione dei dati
- Analisi automatica con modelli LLM (Ollama + LangChain)
- Verifica di errori noti
- Accesso ai file PDF e ai dati anonimizzati

## Stack Tecnologico

| Componente     | Descrizione |
|----------------|-------------|
| **FastAPI**    | Web framework asincrono per API REST |
| **LangChain**  | Orchestrazione della pipeline LLM |
| **Ollama**     | Modello LLM locale (es. `phi3:mini`) |
| **TextBlob**   | Analisi del sentiment semplice |
| **pdfplumber** + **PyMuPDF** | Parsing del contenuto dei PDF |
| **FileSystem** | Gestione dei PDF e JSON anonimizzati su disco |

## API Endpoints

- POST /secure-upload : Upload di un PDF e anonimizzazione dei dati.

- GET /list-pdf : Restituisce l'elenco dei PDF disponibili nel sistema.

- GET /get-pdf/{pdf_name}

- POST /analyze : Esegue una chat-query con il contenuto del cedolino + normativa.

- POST /preliminary-analysis : Analizza il cedolino confrontandolo con errori noti, via LLM.