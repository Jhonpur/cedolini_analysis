import os
from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
from langchain.prompts import PromptTemplate
from langchain.schema.runnable import RunnablePassthrough, RunnableMap
import re
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import unicodedata

# ---------------- CONFIG ----------------
# OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://ollama:11435")
# OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434") # 5 per il mio pc
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11435")


MODEL = os.getenv("LLM_MODEL", "phi3:mini")
# MODEL = "phi3:mini"
# llama:latest
# gemma3:4b

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR.parent / "dataset"

TEXT_DB_PATH = DATASET_DIR / "embeddings" / "vectorstore_text"
TABLE_DB_PATH = DATASET_DIR / "embeddings" / "vectorstore_tables"

from functools import lru_cache

@lru_cache(maxsize=1)
def get_embedder():
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


# ---------------- PROMPT ----------------

TEMPLATE = """Sei un assistente esperto in buste paga e contratti collettivi.

Analizza prima la **Normativa**, poi le **Tabelle**, infine i dati del **Cedolino**.
Rispondi alla Domanda in modo **diretto, sintetico e professionale**, senza frasi superflue.

- Se trovi la risposta: esponila in massimo 2 frasi.
- Se non trovi informazioni sufficienti nella Normativa, nelle Tabelle o nel Cedolino, rispondi soltanto con:
"Non dispongo di informazioni sufficienti e verificate per rispondere a questa domanda."

Rispondi esclusivamente in italiano. Non usare emoji. Non generare codice né formati JSON.

Fonti Dati (Normativa):
{normativa}

Tabelle di Riferimento:
{tabelle}

Cedolino (dati della busta paga):
{cedolino}

Domanda: {query}

Risposta Analisi:"""

CUSTOM_PROMPT = PromptTemplate(
    template=TEMPLATE,
    input_variables=["normativa", "tabelle", "cedolino", "query"]
)

# ---------------- FUNZIONI MODELLO ----------------
def build_chain(model_name: str, temperature: float = 0):
    """Crea una catena QA per un modello LLM specifico."""
    llm = ChatOllama(model=model_name, temperature=temperature, host=OLLAMA_HOST)

    # llm = ChatOllama(model=model_name, temperature=temperature)

    qa_chain = (
        RunnableMap({
            "normativa": RunnablePassthrough(),
            "tabelle": RunnablePassthrough(),
            "cedolino": RunnablePassthrough(),
            "query": RunnablePassthrough(),
        })
        | CUSTOM_PROMPT
        | llm
    )
    return qa_chain


def load_vectorstores():
    """Ricarica i VectorStore da disco."""
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    text_vectorstore = FAISS.load_local(str(TEXT_DB_PATH), embeddings, allow_dangerous_deserialization=True)
    table_vectorstore = FAISS.load_local(str(TABLE_DB_PATH), embeddings, allow_dangerous_deserialization=True)

    return text_vectorstore, table_vectorstore

def run_query(query: str, payroll_context, text_vectorstore, table_vectorstore):
    """Esegue la query interrogando i vectorstore e la chain LLM."""
    # Normativa
    docs_normativa = text_vectorstore.max_marginal_relevance_search(query, k=4, fetch_k=10)
    normativa = "\n\n".join([d.page_content for d in docs_normativa])

    # Tabelle
    docs_tabelle = table_vectorstore.similarity_search(query, k=4)
    tabelle = "\n\n".join([d.page_content for d in docs_tabelle])

    # Costruisci la chain al volo
    qa_chain = build_chain(MODEL)

    # Esegui la query
    res = qa_chain.invoke({
        "normativa": normativa,
        "tabelle": tabelle,
        "cedolino": payroll_context,
        "query": query
    })

    return res.content

# ========================
# FUNZIONI BASE
# ========================

def normalize_text(s: str) -> str:      # normalizzare il testo
    if s is None:
        return ""
    s = s.lower()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^\w\s]", " ", s)

def l2_normalize(x):                    # normalizzazione L2 dei Dati
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return x / norms

def flatten_json(data, parent_key=""):          # rende il json piatto
    items = []
    if isinstance(data, dict):
        for k, v in data.items():
            if k == "voci_variabili":
                continue
            new_key = f"{parent_key}.{k}" if parent_key else k
            items.extend(flatten_json(v, new_key))
    elif isinstance(data, list):
        for i, v in enumerate(data):
            new_key = f"{parent_key}[{i}]"
            items.extend(flatten_json(v, new_key))
    else:
        text = f"{parent_key}: {data}"
        items.append({"path": parent_key, "text": text})
    return items

def infer_field_from_query(q: str):
    q = q.lower()
    if "a carico del dipendente" in q or "a carico del lavoratore" in q:
        return "trattenute"
    if "a carico dell'azienda" in q or "a carico del datore" in q:
        return "competenze"
    return None

def lookup_by_code(code, voci_docs):
    for d in voci_docs:
        meta = d["meta"]
        if meta.get("codice") == code:
            return d
    return None

def analyze_payroll(query: str, model, voci_index, voci_docs, other_index, other_docs, k_voci=4, k_other=3):
    """
    Analizza una query rispetto ai dati del cedolino.

    Restituisce un dizionario con:
      - 'voci_variabili': risultati semantici dalle voci variabili
      - 'altre_sezioni': risultati semantici dal resto del cedolino
      - 'prompt_context': testo concatenato pronto per LLM
    """
    field_hint = infer_field_from_query(query)
    q_emb = l2_normalize(model.encode([normalize_text(query)], convert_to_numpy=True).astype("float32"))

    results_voci = []
    if voci_index is not None:
        D, I = voci_index.search(q_emb, k_voci * 3)
        for score, idx in zip(D[0], I[0]):
            if idx < 0:
                continue
            doc = voci_docs[idx]
            # Se c'è un campo suggerito, ma non è presente in meta, salta
            if field_hint and not doc["meta"].get(field_hint):
                continue
            results_voci.append({
                "type": "voce_variabile",
                "score": float(score),
                "text": doc["text"],
                "meta": doc["meta"]
            })
            if len(results_voci) >= k_voci:
                break

    results_other = []
    if other_index is not None:
        D, I = other_index.search(q_emb, k_other)
        for score, idx in zip(D[0], I[0]):
            if idx < 0:
                continue
            doc = other_docs[idx]
            results_other.append({
                "type": "altra_sezione",
                "score": float(score),
                "path": doc.get("path"),
                "text": doc.get("text")
            })

    # Costruzione contesto per LLM
    context_lines = []
    if results_voci:
        context_lines.append("### Voci Variabili Rilevanti:")
        context_lines += [f"- {r['text']}" for r in results_voci]
    if results_other:
        context_lines.append("\n### Altre Sezioni del Cedolino Rilevanti:")
        context_lines += [f"- {r['text']}" for r in results_other]

    prompt_context = "\n".join(context_lines).strip()

    return {
        "voci_variabili": results_voci,
        "altre_sezioni": results_other,
        "prompt_context": prompt_context
    }


def get_payroll_prompt(query, payroll_json):
    """
    Prepara l'embedding semantico e costruisce il prompt per LLM sulla base della query e del JSON del cedolino.
    """
    # --- Prepara voci variabili ---
    voci_docs = []
    for item in payroll_json.get("voci_variabili", []):
        text = f"{item.get('codice', '')} - {item.get('descrizione', '')} - " \
               f"trattenute: {item.get('trattenute', '')} competenze: {item.get('competenze', '')}"
        voci_docs.append({
            "id": len(voci_docs),
            "text": text,
            "meta": item
        })

    # --- Prepara altre sezioni del cedolino ---
    other_docs = flatten_json(payroll_json)

    # --- Carica modello ---
    model = get_embedder()

    # --- Embedding voci variabili ---
    if voci_docs:
        voci_texts = [normalize_text(d["text"]) for d in voci_docs]
        voci_embs = l2_normalize(model.encode(voci_texts, convert_to_numpy=True).astype("float32"))
        voci_index = faiss.IndexFlatIP(voci_embs.shape[1])
        voci_index.add(voci_embs)
    else:
        voci_index = None

    # --- Embedding altre sezioni ---
    if other_docs:
        other_texts = [normalize_text(d["text"]) for d in other_docs]
        other_embs = l2_normalize(model.encode(other_texts, convert_to_numpy=True).astype("float32"))
        other_index = faiss.IndexFlatIP(other_embs.shape[1])
        other_index.add(other_embs)
    else:
        other_index = None

    # --- Analisi e costruzione del prompt ---
    payroll_prompt_data = analyze_payroll(query, model, voci_index, voci_docs, other_index, other_docs)

    return payroll_prompt_data["prompt_context"]


