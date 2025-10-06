from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
from langchain.prompts import PromptTemplate
from langchain.schema.runnable import RunnablePassthrough, RunnableMap
import json
import re
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import unicodedata

# ---------------- CONFIG ----------------
DATASET_DIR = Path("dataset")
MODEL = "phi3:mini"   # modello di default (puoi cambiarlo)
# llama:latest
# gemma3:4b

TEXT_DB_PATH = DATASET_DIR / "embeddings" / "vectorstore_text"
TABLE_DB_PATH = DATASET_DIR / "embeddings" / "vectorstore_tables"

PAYROLL_FILES = {
    3: DATASET_DIR / "payrolls_json" / "payroll_3.json",
    5: DATASET_DIR / "payrolls_json" / "payroll_5.json",
    22: DATASET_DIR / "payrolls_json" / "payroll_22.json",
}

SUGGESTED_QUERIES = [
    "Il valore del Contributo Fondo EST a carico del dipendente è corretto?",
    "L'importo delle ferie residue è calcolato correttamente?",
    "La trattenuta previdenziale corrisponde ai minimi contrattuali?",
]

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
    llm = ChatOllama(model=model_name, temperature=temperature)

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


# ---------------- FUNZIONI PIPELINE ----------------
def load_payroll(payroll_id: int) -> dict:
    """Carica un payroll dal dataset se disponibile."""
    if payroll_id not in PAYROLL_FILES:
        raise ValueError(f"Payroll {payroll_id} non trovato. Disponibili: {list(PAYROLL_FILES.keys())}")
    path = PAYROLL_FILES[payroll_id]
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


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
        "cedolino": payroll_context, # json.dumps(payroll, ensure_ascii=False, indent=2)
        "query": query
    })

    return res.content


# ---------------- MAIN ----------------
def main():
    mode = input("Scegli modalità (debug / utente): ").strip().lower()

    if mode == "debug":
        payroll_id = 3
        query = "Il valore del Contributo Fondo EST a carico del dipendente è corretto?"
        print(f"\nModalità DEBUG - Payroll: {payroll_id}, Query: {query}")

    elif mode == "utente":
        # Payroll
        try:
            payroll_id = int(input(f"\nQuale payroll vuoi analizzare {list(PAYROLL_FILES.keys())}? "))
            payroll = load_payroll(payroll_id)
        except Exception as e:
            print(e)
            return

        # Query
        print("\nEcco alcune query che puoi usare:")
        for q in SUGGESTED_QUERIES:
            print(f" - {q}")

        query = input("\nScrivi la tua query: ").strip()
        if not query:
            print("Nessuna query inserita, uscita.")
            return

        print(f"\nModalità UTENTE - Payroll: {payroll_id}, Query: {query}")

    else:
        print("Modalità non valida. Usa 'debug' o 'utente'.")
        return

    # Caricamento payroll
    payroll = load_payroll(payroll_id)

    # Caricamento VectorStore
    text_vectorstore, table_vectorstore = load_vectorstores()

    # cerco nel cedolino con embeddings FAISS
    payroll_context = search_payroll(query, payroll)

    # Esecuzione
    print("\nElaborazione in corso...")
    answer = run_query(query, payroll_context, text_vectorstore, table_vectorstore)

    print("\n==================== RISPOSTA ====================")
    print(answer)
    print("=================================================")


if __name__ == "__main__":
    main()





def search_payroll(query: str, payroll, index, docs, model, top_k=4):
    """
    Usa embeddings FAISS per cercare voci pertinenti nel cedolino.
    Ritorna un testo formattato per il prompt LLM.
    """
    # Inference sul campo (trattenute/competenze)
    def infer_field_from_query(q: str):
        q = q.lower()
        if "a carico del dipendente" in q or "a carico del lavoratore" in q:
            return "trattenute"
        if "a carico dell'azienda" in q or "a carico del datore" in q:
            return "competenze"
        return None
    
    docs = []
    # costruisci doc per ogni voce in voci_variabili (consigliato)
    if "voci_variabili" in payroll:
        for i, item in enumerate(payroll["voci_variabili"]):
            text = f"{item.get('codice')} - {item.get('descrizione')} - " \
                f"trattenute: {item.get('trattenute')} competenze: {item.get('competenze')}"
            docs.append({"id": len(docs), "text": text, "meta": item})

    field_hint = infer_field_from_query(query)

    # Embedding query
    q_emb = model.encode([query], convert_to_numpy=True).astype("float32")
    q_emb /= (np.linalg.norm(q_emb, axis=1, keepdims=True) + 1e-9)

    # Cerca in FAISS
    D, I = index.search(q_emb, top_k * 3)
    results = []
    for score, idx in zip(D[0], I[0]):
        if idx < 0:
            continue
        doc = docs[idx]
        if field_hint and doc["meta"].get(field_hint) is None:
            continue
        results.append(doc)
        if len(results) >= top_k:
            break

    # Formatta i risultati in testo leggibile
    formatted = []
    for r in results:
        meta = r["meta"]
        formatted.append(
            f"- Codice: {meta.get('codice')}, "
            f"Descrizione: {meta.get('descrizione')}, "
            f"Trattenute: {meta.get('trattenute')}, "
            f"Competenze: {meta.get('competenze')}"
        )
    return "\n".join(formatted) if formatted else "Nessuna voce pertinente trovata nel cedolino."
