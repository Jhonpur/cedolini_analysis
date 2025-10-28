from pathlib import Path
import json
from pymupdf_estrattore import estrattore_pymupdf
from pdfplumber_estrattore import estrattore_pdfplumber
from extract_voices import extract_voci_variabili
from hashing import anonymize_dict, formatta_date


# ---------------- CONFIG ----------------
BASE_DIR = Path(__file__).resolve().parent.parent  # da parser -> cedolini_analysis
DATASET_DIR = BASE_DIR / "dataset" / "cedolini" / "cleaned"
OUTPUT_DIR = BASE_DIR / "dataset" / "payrolls_json"  # nuova cartella per i json

# Dizionario dei file PDF di input, dizionario che mappa ID numerico al path del cedolino così da selezionarlo più facilmente
PAYROLL_PATHS = {
    3: DATASET_DIR / "Azienda 200 dip 03 - mese 01.2025_clean.pdf",
    5: DATASET_DIR / "Azienda 200 dip 05 - mese 01.2025_clean.pdf",
    22: DATASET_DIR / "Azienda 200 dip 22 - mese 01.2025_clean.pdf",
    3: DATASET_DIR / "Azienda 200 dip 03 - mese 01.2025_clean.pdf",
    5: DATASET_DIR / "Azienda 200 dip 05 - mese 01.2025_clean.pdf",
    22: DATASET_DIR / "Azienda 200 dip 22 - mese 01.2025_clean.pdf",
}


# ---------------- FUNZIONI ----------------
def estrai_busta(payroll_path: Path) -> dict:
    """Esegue le 3 fasi di estrazione e ritorna il dizionario risultante."""
    busta_dict = {}

    # 1. estrazione testo principale
    estrattore_pdfplumber(payroll_path, busta_dict)
    # 2. estrazione aggiuntiva con pymupdf
    estrattore_pymupdf(payroll_path, busta_dict)
    # 3. estrazione delle voci variabili
    extract_voci_variabili(payroll_path, busta_dict)
    # 4. gestione date in formato (YY-MM-DD)
    formatta_date(busta_dict)

    return busta_dict


# ---------------- MAIN ----------------
def main():
    print("Payroll disponibili:", list(PAYROLL_PATHS.keys()))
    try:
        payroll_id = int(input("Inserisci il numero del payroll da estrarre: "))
        if payroll_id not in PAYROLL_PATHS:
            print(f"Payroll {payroll_id} non trovato.")
            return
    except ValueError:
        print("Inserisci un numero valido.")
        return

    payroll_path = PAYROLL_PATHS[payroll_id]
    print(f"\nElaborazione payroll: {payroll_path}")
    print(f"\nElaborazione payroll: {payroll_path}")

    # Estraggo i dati
    busta_dict = estrai_busta(payroll_path)

    # Stampo i dati
    print("\n=== Risultato estrazione ===")
    for chiave, valore in busta_dict.items():
        print(f"{chiave}: {valore}")

    # Anonimizzazione (se necessario)
    json_hash = anonymize_dict(busta_dict)

    # ---- Salvataggio JSON ----
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)  # crea la cartella se non esiste
    output_path = OUTPUT_DIR / f"payroll_{payroll_id}.json"

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(json_hash, f, ensure_ascii=False, indent=4)
    # Anonimizzazione (se necessario)
    json_hash = anonymize_dict(busta_dict)

    # ---- Salvataggio JSON ----
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)  # crea la cartella se non esiste
    output_path = OUTPUT_DIR / f"payroll_{payroll_id}.json"

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(json_hash, f, ensure_ascii=False, indent=4)

    print(f"\nDati salvati in: {output_path.resolve()}")
    print(f"\nDati salvati in: {output_path.resolve()}")


if __name__ == "__main__":
    main()
