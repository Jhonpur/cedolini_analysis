import json
import pdfplumber
from pathlib import Path
from typing import List, Dict, Any, Tuple

# ---------------- SINGLE TEXT EXTRACTION ----------------
def single_extraction(rules_path: str | Path, pages_to_skip: int = 15,  output_path: str | Path = "single_text_pdf.json") -> str:
    """
    Estrae tutto il testo da un PDF saltando le prime `pages_to_skip` pagine
    e lo salva in un file JSON.

    Args:
        rules_path: Percorso del file PDF.
        pages_to_skip: Numero di pagine iniziali da ignorare.
        output_path: Percorso del file JSON di output.

    Returns:
        Una stringa contenente il testo estratto.
    """
    rules_path = Path(rules_path)
    output_path = Path(output_path)

    if not rules_path.exists():
        raise FileNotFoundError(f"PDF non trovato: {rules_path}")

    text = []
    with pdfplumber.open(rules_path) as pdf:
        for page in pdf.pages[pages_to_skip:]:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)

    full_text = "\n".join(text)

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(full_text, f, indent=4, ensure_ascii=False)

    print(f"Testo estratto e salvato in: {output_path}")
    return full_text

# ---------------- SEPARETED EXTRACTION ----------------
def pdf_extraction(rules_path: str | Path, output_dir: str | Path = "output") -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Estrae testo e tabelle da un PDF e salva i risultati in due file JSON separati.

    Args:
        rules_path: Percorso del file PDF.
        output_dir: Cartella di output per i JSON.

    Returns:
        Una tupla con (text_dataset, table_dataset).
    """
    rules_path = Path(rules_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not rules_path.exists():
        raise FileNotFoundError(f"PDF non trovato: {rules_path}")

    text_dataset: List[Dict[str, Any]] = []
    table_dataset: List[Dict[str, Any]] = []

    with pdfplumber.open(rules_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            # --- 1. Estraggo il testo ---
            page_text = page.extract_text() or ""
            if page_text.strip():
                text_dataset.append({
                    "page": i,
                    "text": page_text.strip()
                })

            # --- 2. Estraggo le tabelle ---
            tables = page.find_tables()
            for t in tables:
                data = t.extract()
                if data and len(data[0]) >= 2:  # Filtra solo tabelle con >= 2 colonne
                    headers = data[0]
                    rows = data[1:]
                    records = [dict(zip(headers, row)) for row in rows if any(row)]
                    table_dataset.append({
                        "page": i,
                        "columns": headers,
                        "data": records
                    })

    # --- 3. Esporto JSON ---
    text_path = output_dir / "text_pdf_raw.json"
    table_path = output_dir / "table_pdf_raw.json"

    if text_dataset:
        with text_path.open("w", encoding="utf-8") as f:
            json.dump(text_dataset, f, indent=4, ensure_ascii=False)
    else:
        print("Nessun testo estratto.")

    if table_dataset:
        with table_path.open("w", encoding="utf-8") as f:
            json.dump(table_dataset, f, indent=4, ensure_ascii=False)
    else:
        print("Nessuna tabella estratta.")

    print(f"Creati:\n\b text path: {text_path}\n\b table path: {table_path}")
    return text_dataset, table_dataset

# ---------------- MAIN ----------------
if __name__ == "__main__":
    print("Estrazione dei dati dal PDF...")

    BASE_DIR = Path(__file__).resolve().parent  # cartella dello script
    pdf_path = BASE_DIR / ".." / "dataset" / "TERZIARIO - Confcommercio (H011).pdf"
    output_dir = BASE_DIR / ".." / "dataset" / "embeddings"

    pdf_extraction(pdf_path, output_dir=output_dir)