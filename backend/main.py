import sys
import os
import json
import tempfile
import traceback
import requests
import random
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from textblob import TextBlob  # Per la sentiment analysis base


# --- Percorsi e import locali ---
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from parser.pymupdf_estrattore import estrattore_pymupdf
from parser.pdfplumber_estrattore import estrattore_pdfplumber
from parser.extract_voices import extract_voci_variabili
from parser.hashing import anonymize_dict

# Importa la tua pipeline LangChain + Ollama
from pipeline_llm import load_vectorstores, run_query, get_payroll_prompt


# --- Configurazioni ---
app = FastAPI()

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PDF_DIR = os.path.join(BASE_DIR, "database", "cedolini")
JSON_DIR = os.path.join(BASE_DIR, "database", "json_cedolini")

os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(JSON_DIR, exist_ok=True)

# OLLAMA_URL = "http://localhost:11434/api/generate" # per il mio pc
# OLLAMA_MODEL = "phi3:mini"  # o un altro modello già scaricato  per il mio pc
OLLAMA_MODEL = os.getenv("LLM_MODEL", "phi3:mini")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11435")

class PDFRequest(BaseModel):
    pdf_name: str

# --- Endpoint principale ---
@app.post("/secure-upload")
async def secure_upload(uploaded_file: UploadFile = File(...)):
    """
    Riceve un file PDF di un cedolino, lo elabora, salva il PDF e il relativo JSON anonimizzato.
    """
    # --- Controlli preliminari ---
    if not uploaded_file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Caricare solo file PDF")

    contents = await uploaded_file.read()
    if len(contents) > 5 * 1024 * 1024:  # max 5MB
        raise HTTPException(status_code=400, detail="File troppo grande (max 5MB)")

    busta_dict = {}

    try:
        # --- Salvataggio temporaneo ---
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        # --- Copia permanente del PDF ---
        pdf_path = os.path.join(PDF_DIR, uploaded_file.filename)
        with open(pdf_path, "wb") as f_out:
            f_out.write(contents)

        # --- Estrazione dei dati ---
        estrattore_pdfplumber(tmp_path, busta_dict)
        estrattore_pymupdf(tmp_path, busta_dict)
        extract_voci_variabili(tmp_path, busta_dict)

        # --- Anonimizzazione ---
        busta_dict_anon = anonymize_dict(busta_dict)

        # --- Salvataggio JSON anonimizzato ---
        json_filename = os.path.splitext(uploaded_file.filename)[0] + ".json"
        json_path = os.path.join(JSON_DIR, json_filename)
        with open(json_path, "w", encoding="utf-8") as json_file:
            json.dump(busta_dict_anon, json_file, ensure_ascii=False, indent=4)

    except Exception as e:
        print("ERRORE:", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Errore durante l'elaborazione: {str(e)}")

    finally:
        # --- Pulizia file temporaneo ---
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            os.remove(tmp_path)

    # --- Risposta API ---
    return JSONResponse(
        content={
            "Messaggio": f"File '{uploaded_file.filename}' processato correttamente.",
            "Percorso_PDF": os.path.abspath(pdf_path),
            "Percorso_JSON": os.path.abspath(json_path),
            "Dati_anonimizzati": busta_dict_anon
        },
        status_code=200
    )

@app.get("/list-pdf")
async def list_pdfs():
    """Restituisce la lista dei PDF presenti nella cartella cedolini."""
    try:
        files = [f for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf")]
        return JSONResponse({"files": files})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Errore nella lettura dei file: {e}")

@app.get("/get-pdf/{pdf_name}")
async def get_pdf(pdf_name: str):
    pdf_path = os.path.join(PDF_DIR, pdf_name)
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="PDF non trovato")
    return FileResponse(pdf_path, media_type="application/pdf")

@app.post("/analyze")
async def analyze_pdf(request: dict):
    """
    Esegue l'analisi di un cedolino utilizzando Ollama + LangChain (normativa, tabelle, JSON del cedolino).
    """
    pdf_name = request.get("pdf_name")
    question = request.get("question")

    if not pdf_name or not question:
        raise HTTPException(status_code=400, detail="Parametri mancanti")

    # --- Calcolo percorso JSON corrispondente ---
    json_name = os.path.splitext(pdf_name)[0] + ".json"
    json_path = os.path.join(JSON_DIR, json_name)

    if not os.path.exists(json_path):
        raise HTTPException(status_code=404, detail=f"File JSON '{json_name}' non trovato.")

    try:
        # --- Carica il cedolino anonimizzato ---
        with open(json_path, "r", encoding="utf-8") as f:
            payroll_json = json.load(f)

        # --- Caricamento dei vectorstore (normativa + tabelle) ---
        text_vectorstore, table_vectorstore = load_vectorstores()

        # --- Estrazione del contesto dal cedolino ---
        payroll_context_text = get_payroll_prompt(question, payroll_json)

        # --- Esecuzione query LLM con pipeline LangChain ---
        answer = run_query(
            query=question,
            payroll_context=payroll_context_text,
            text_vectorstore=text_vectorstore,
            table_vectorstore=table_vectorstore
        )

        return JSONResponse({"answer": answer})

    except Exception as e:
        print("ERRORE:", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Errore durante l'elaborazione: {str(e)}")
    

KNOWN_ERRORS_PATH = os.path.join(BASE_DIR, "database", "known_errors.json")

from langchain_ollama import ChatOllama

@app.post("/preliminary-analysis")
async def preliminary_analysis(data: PDFRequest):
    """
    Analisi preliminare: usa Ollama + lista di errori noti per controllare il cedolino.
    """
    pdf_name = data.pdf_name
    json_name = os.path.splitext(pdf_name)[0] + ".json"
    json_path = os.path.join(JSON_DIR, json_name)

    if not os.path.exists(json_path):
        raise HTTPException(status_code=404, detail=f"File JSON '{json_name}' non trovato.")

    try:
        # --- Carica dati del cedolino ---
        with open(json_path, "r", encoding="utf-8") as f:
            payroll_json = json.load(f)

        # --- Carica errori noti (se esistono) ---
        known_errors = {}
        if os.path.exists(KNOWN_ERRORS_PATH):
            with open(KNOWN_ERRORS_PATH, "r", encoding="utf-8") as f:
                known_errors = json.load(f)

        # --- Determina chiave identificativa (es. “Azienda 200 dip 03”) ---
        # azienda = payroll_json.get("azienda", "Sconosciuta")
        # dipendente = payroll_json.get("matricola", "") or payroll_json.get("dipendente", "")
        # key = f"{azienda} dip {dipendente}".strip()

        # related_errors = known_errors.get(key, [])
        # error_context = "\n".join(f"- {err}" for err in related_errors) if related_errors else "Nessun errore noto registrato."

        error_context = "\n".join(
            f"- Codice: {err.get('codice_voce', 'N/D')}  |  {err.get('descrizione_voce', '')}  |  Condizione: {err.get('condizione', '')}  |  Note: {err.get('note', '')}"
            for err in known_errors
        ) if known_errors else "Nessun errore noto registrato."

        prompt = f"""
        Sei un esperto di paghe e contributi. Analizza attentamente il seguente cedolino (anonimizzato)
        e confrontalo con gli errori noti associati all'azienda o al dipendente.

        Dati del cedolino:
        {json.dumps(payroll_json, ensure_ascii=False, indent=2)}

        Errori noti per:
        {error_context}

        Istruzioni:
        1. Identifica se nel cedolino ci sono anomalie che corrispondono o sono simili agli errori noti.
        2. Descrivi brevemente il motivo (es. importo errato, voce non dovuta, mancanza, etc.).
        3. Concludi con una valutazione sintetica del sentiment generale:
        - "positivo" → nessun errore o cedolino coerente
        - "neutro" → lievi differenze o anomalie minori
        - "negativo" → errori significativi o ricorrenza di errori noti

        Fornisci la risposta nel seguente formato JSON:

        {{
        "analisi": "<testo breve con osservazioni>",
        "valutazione_sentiment": "<positivo | neutro | negativo>",
        "errori_rilevati": [ "<descrizione_errore1>", "<descrizione_errore2>" ]
        }}
        """

        # --- Richiesta a Ollama ---
        # prompt

        llm = ChatOllama(model=OLLAMA_MODEL, temperature=0, host=OLLAMA_HOST)
        res = llm.invoke(prompt)

        # payload = {"model": 'phi3:mini', "prompt": prompt, "stream": False}
        # response = requests.post(OLLAMA_HOST, json=payload, timeout=360)

        # if response.status_code != 200:
        #     raise HTTPException(status_code=500, detail=f"Errore Ollama: {response.text}")

        # result = response.json()


        # answer = result.get("response", "").strip()
        answer = res.content.strip()


        # --- Sentiment Analysis ---
        blob = TextBlob(answer)
        polarity = blob.sentiment.polarity
        score = round((polarity + 1) / 2, 2)

        if score >= 0.9:
            sentiment = "positivo"
        elif score >= 0.6:
            sentiment = "neutro"
        else:
            sentiment = "negativo"

        return {
            "score": score,
            "sentiment": sentiment,
            "ollama_response": answer,
            "related_errors": known_errors
        }

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Errore durante l'analisi: {str(e)}")
    

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)