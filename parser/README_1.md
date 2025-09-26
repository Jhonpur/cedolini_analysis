# Modulo di Parsing – Parser

Questa componente fa parte del progetto **Cedolini analysis** e si occupa della **fase di parsing delle buste paga in PDF testuale**.  
L’obiettivo è leggere i documenti e restituire un **dizionario Python strutturato** con tutte le informazioni principali.

---

## Funzionalità
- Estrazione di dati **anagrafici e aziendali**.
- Parsing dei dati relativi a **dipendente, retribuzione, ore lavorate, trattenute, progressivi, TFR e ratei ecc..**.
- Analisi di PDF **testuali** (non scansionati) tramite coordinate e regex.
- Output in un **dizionario** facilmente riutilizzabile dal resto del progetto.

---

## Tecnologie utilizzate
- [Python 3.10+](https://www.python.org/)  
- [pdfplumber](https://github.com/jsvine/pdfplumber) – estrazione di testo e tabelle.  
- [PyMuPDF (fitz)](https://pymupdf.readthedocs.io/) – lavoro sulle coordinate del PDF.  
- [regex (re)](https://docs.python.org/3/library/re.html) – parsing di stringhe.  

---

## Installazione
Installa le dipendenze necessarie contenute nel file requirements.txt della cartella mediante il commando pip seguente:

pip install -r requirements.txt

## Utilizzo

Il modulo mette a disposizione due funzioni principali (contenute in due script Python).
Entrambe ricevono come parametri: Il path del PDF (str) e Un dizionario (dict) → che verrà popolato con i dati estratti.

dallo script pymupdf_estrattore.py si deve importare la funzione estrattore_pymupdf 
dallo script pdfplumber_estrattore.py si deve importare la funzione estrattore_pdfplumber

esempio:
```
    from parser.pdfplumber_estrattore import estrattore_pdfplumber
    from parser.pymupdf_estrattore import estrattore_pymupdf

    pdf_path = "busta_paga.pdf"
    busta_dict = {}

    # Estrazione dei dati
    #prima si usa estrattore_pdfplumber e poi estrattore_pymupdf
    estrattore_pdfplumber(pdf_path, busta_dict)
    estrattore_pymupdf(pdf_path, busta_dict)

    print(busta_dict)

```

esempio di output:
{
  "info_azienda": [
    ("nome_azienda", "G. MARIANI SRL"),
    ("indirizzo_azienda", "VIA VITTORIO EMANUELE 6, 20900 MONZA (MB)"),
    ("codice_azienda", "000200"),
    ("ragione_sociale", "G. MARIANI SRL"),
    ("codice_fiscale_azienda", "03672240151"),
    ("posizione_inps", "4932021881/01"),
    ("p.a.t. inail", "025038632/58"),
    ("filliale", "0000000001 , monza")
  ],
  "info_dipendente": [
    ("nome_e_cognome_dip", "COLOMBI ELISA"),
    ("indirizzo_dipendente", "VIA DON ETTORE CAZZANIGA 13, 20845 SOVICO (MB)"),
    ("codice_dipendente", "0000003"),
    ("codice_fiscale_dipendente", "CLMLSE69D46I690O"),
    ("matricola", "000015"),
    ("data_di_nascita", "06-04-1969")
  ],
  "elementi_della_retribuzione": [
    ("paga_base", "1.613,11000"),
    ("scatti_n.9,00", "205,47000"),
    ("conting.", "532,54000"),
    ("3'elemen.", "11,36000"),
    ("s.minimo_s", "171,64000"),
    ("sup.ass.", "514,56000"),
    ("totale", "3.048,68000")
  ],
  "inps": [
    ("inps_settimane", "4"),
    ("inps_giorni", "26"),
    ("inps_ore", "139")
  ],
  "minimale": [
    ("minimale_giorni", "1"),
    ("minimale_ore", "139")
  ],
  "lavorato": [
    ("lavorato_giorni", "19"),
    ("lavorato_ore_ordinarie", "113,50"),
    ("lavorato_ore_straordinarie", None)
  ],
  "lista_gorni_ore_lavorate": [
    ("DO 1", 0),
    ("LU 2", 0),
    ("MA 3", "6,30"),
    ("ME 4", "6,30"),
    ("GI 5", "6,30"),
    ("VE 6", "6,30"),
    ("SA 7", "4,00"),
    ...
  ],
  "ore_ordinarie": "113,30",
  "periodo_riferimento": "Dicembre 2024",
  "tipo_lavoro": "Lavoro dipendente",
  "periodo_di_retribuzione": "Gennaio 2025",
  "variabi_di": "12/2024",
  "data_di_assunzione": "02-01-1991",
  "data_cessazione": None,
  "OPE": None,
  "tipo_livello": "Livello 2",
  "qta_part_time": "75.00%",
  "giorni_detrazioni": "31",
  "prossimo_scatto": "7-2027",
  "netto_al_mese": "1.679,00€",
  "totale_competenze": "4.660,96",
  "totale_trattenute": "2.981,96",
  "arrotondamento": None,
  "centro_di_costo": "LABORATORIO 2",
  "tipo_costo": None,
  "ragg.app": None,
  "progressivi": [
    ("imp._inps", "2.287,00"),
    ("imp._inail", "1.562,00"),
    ("imp._irpef", "1.908,23"),
    ("irpef_pagata", "176,23")
  ],
  "tfr": [
    ("f.do_31/12", "22.090,07"),
    ("rivalutaz.", "124,10"),
    ("imp.rival.", "21,10"),
    ("quota_anno", "164,45"),
    ("tfr_a_fondi", None),
    ("anticipi", None)
  ],
  "ratei": [
    ("ferie.residuo_AP", "-572,11382"),
    ("ferie.Maturato", "10,50000"),
    ("ferie.Saldo", "-561,61382"),
    ("perm.ex-fs.residuo_AP", "-9,42004"),
    ("perm.ex-fs.Maturato", "2,00000"),
    ("perm.ex-fs.Saldo", "-7,42004"),
    ("permessi.residuo_AP", "-23,86085"),
    ("permessi.Maturato", "3,50000"),
    ("permessi.Saldo", "-20,36085")
  ]
}



## Note
Questo modulo si occupa solo del parsing: riceve PDF testuali e produce un dizionario con i dati estratti.
La validazione, gestione e utilizzo di questi dati è delegata ad altre parti del progetto.
nel file "suddivisione_busta_paga" viene riportato la divisione del file in zone che è stato usato nel progetto

