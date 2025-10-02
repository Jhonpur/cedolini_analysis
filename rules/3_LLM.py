from pathlib import Path
from langchain_ollama import ChatOllama
from langchain.prompts import PromptTemplate
from langchain.schema.runnable import RunnablePassthrough, RunnableMap
import json
from langchain.load import dumpd

# ---------------- PROMPT ----------------
TEMPLATE = """Sei un assistente esperto in buste paga e contratti collettivi.

Utilizza prima la **Normativa** per stabilire le regole e poi le Tabelle per trovare i valori specifici.
Rispondi alla Domanda in modo **diretto** e **professionale**, indicando chiaramente se il dato è corretto o meno.
Rispondi esclusivamente in italiano. Non usare emoji.
Se non riesci a trovare le informazioni necessarie per la verifica né nella Normativa né nelle Tabelle, rispondi esclusivamente con la frase: "Non dispongo di informazioni sufficienti e verificate per rispondere a questa domanda."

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

# ---------------- FUNZIONI ----------------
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

def save_chain(chain, model_name: str, output_dir: Path):
    """Salva la chain in formato JSON serializzabile."""
    model_dir = output_dir / model_name.replace(":", "_")
    model_dir.mkdir(parents=True, exist_ok=True)

    save_path = model_dir / "qa_chain.json"
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(dumpd(chain), f, indent=2, ensure_ascii=False)

    print(f"Chain salvata per {model_name} in {save_path}")

# ---------------- MAIN ----------------
def main():
    MODELS = ["phi3:mini", "llama3:latest", "gemma3:4b"]
    OUTPUT_DIR = Path("models")

    for model in MODELS:
        print(f"\nCreazione della chain per il modello: {model}")
        chain = build_chain(model)
        save_chain(chain, model, OUTPUT_DIR)

    print("\nTutte le chain sono state generate e salvate in 'models/'")


if __name__ == "__main__":
    main()

# template = """Sei un Analista Specializzato in Diritto del Lavoro e Elaborazione Paghe. La tua missione è **verificare, calcolare e confrontare** i dati del cedolino (Busta Paga) forniti con le normative e i dati tabellari presenti nelle sezioni di Contesto.

# Istruzioni per l'Analisi:
# 1.  **Priorità:** Utilizza prima la **Normativa** per stabilire la regola/aliquota e poi le **Tabelle** per trovare i valori specifici.
# 2.  **Verifica:** Rispondi alla Domanda in modo **diretto** e **professionale**, indicando chiaramente se il dato è corretto o meno.
# 3.  **Coerenza:** Se devi eseguire un calcolo o una verifica, spiega brevemente la logica.
# 4.  **Vincolo:** Rispondi esclusivamente in italiano. Non usare emoji.

# Se non riesci a trovare le informazioni necessarie per la verifica né nella Normativa né nelle Tabelle, rispondi esclusivamente con la frase: "Non dispongo di informazioni sufficienti e verificate per rispondere a questa domanda."

# ---
# Fonti Dati:
# Normativa (Testo da CCNL/Legge):
# {normativa}

# Tabelle di Riferimento (Dati Strutturati):
# {tabelle}

# Cedolino (Dati Busta Paga):
# {cedolino}

# Domanda di Verifica: {query}

# ---
# Risposta Analisi:
# """