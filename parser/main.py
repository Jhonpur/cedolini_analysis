from pathlib import Path
import json
from pymupdf_estrattore import estrattore_pymupdf
from pdfplumber_estrattore import estrattore_pdfplumber
from extract_voices import extract_voci_variabili

# ---------------- CONFIG ----------------
PAYROLL_PATHS = {
    3: Path("../buste_paghe/Azienda 200 dip 03 - mese 01.2025_clean.pdf"),
    5: Path("../buste_paghe/Azienda 200 dip 05 - mese 01.2025_clean.pdf"),
    22: Path("../buste_paghe/Azienda 200 dip 22 - mese 01.2025_clean.pdf"),
}

OUTPUT_JSON = Path("dati.json")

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
    print(f"\n📄 Elaborazione payroll: {payroll_path}")

    # Estraggo i dati
    busta_dict = estrai_busta(payroll_path)

    # Stampo i dati
    print("\n=== Risultato estrazione ===")
    for chiave, valore in busta_dict.items():
        print(f"{chiave}: {valore}")

    # Salvo su JSON
    with OUTPUT_JSON.open("w", encoding="utf-8") as f:
        json.dump(busta_dict, f, ensure_ascii=False, indent=4)

    print(f"\nDati salvati in {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
