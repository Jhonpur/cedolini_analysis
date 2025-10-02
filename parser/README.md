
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
info_azienda: {'nome_azienda': 'G. MARIANI SRL', 'indirizzo_azienda': 'VIA VITTORIO EMANUELE 6, 20900 MONZA (MB)', 'codice_azienda': '000200', 'ragione_sociale': 'G. MARIANI SRL', 'codice_fiscale_azienda': '03672240151', 'posizione_inps': '4932021881/01', 'p.a.t. inail': '025054178/60', 'filliale': '0000000001 , monza'}

info_dipendente: {'nome_e_cognome_dip': 'MODICA ELISA', 'indirizzo_dipendente': 'via Piermarini Giuseppe 52, 20853 BIASSONO (MB)', 'codice_dipendente': '0000022', 'codice_fiscale_dipendente': 'MDCLSE74R68F704I', 'matricola': None, 'data_di_nascita': '28-10-1974'}
elementi_della_retribuzione: {'paga_base': 1192.46, 'conting.': 524.22, "3'elemen.": 11.36, 'sup.ass.': 1845.29, 'totale': 3573.33}

inps: {'inps_settimane': 4.0, 'inps_giorni': 26.0, 'inps_ore': 95.0}

minimale: {'minimale_giorni': None, 'minimale_ore': 95.0}

lavorato: {'lavorato_giorni': 15.0, 'lavorato_ore_ordinarie': 75.0, 'lavorato_ore_straordinarie': None}

lista_gorni_ore_lavorate: [('domenica 1', 0), ('lunedi 2', 0), ('martedi 3', 5.0), ('mercoledi 4', 5.0), ('giovedi 5', 5.0), ('venerdi 6', 5.0), ('sabato 7', 0), ('domenica 8', 0), ('lunedi 9', 0), ('martedi 10', 5.0), ('mercoledi 11', 5.0), ('giovedi 12', 5.0), ('venerdi 13', 5.0), ('sabato 14', 0), ('domenica 15', 0), ('lunedi 16', 0), ('martedi 17', 5.0), ('mercoledi 18', 5.0), ('giovedi 19', 5.0), ('venerdi 20', 5.0), ('sabato 21', 0), ('domenica 22', 0), ('lunedi 23', 0), ('martedi 24', 5.0), ('mercoledi 25', 0), ('giovedi 26', 0), ('venerdi 27', 5.0), ('sabato 28', 0), ('domenica 29', 0), ('lunedi 30', 0), ('martedi 31', 5.0)]

ore_ordinarie: 75.0
periodo_riferimento: Dicembre 2024
tipo_lavoro: Lavoro dipendente
periodo_di_retribuzione: Gennaio 2025
variabi_di: 12/2024
data_di_assunzione: 23-05-2023
data_cessazione: None
IMP: None
tipo_livello: Livello 4
percentuale_part_time: 50.0
giorni_detrazioni: 31.0
prossimo_scatto: 6-2026
netto_al_mese: 1000.0
totale_competenze: 3698.62
totale_trattenute: 2699.58
arrotondamento: 0.96
centro_di_costo: None
tipo_costo: None
ragg.app: None

progressivi: {'imp._inps': 1787.0, 'imp._inail': 810.0, 'imp._irpef': 1067.66, 'irpef_pagata': 579.52}

tfr: {'f.do_31/12': None, 'rivalutaz.': None, 'imp.rival.': None, 'quota_anno': 128.5, 'tfr_a_fondi': 128.5, 'anticipi': None}

ratei: {'ferie.residuo_AP': -49.3, 'ferie.Maturato': 7.0, 'ferie.Saldo': -42.3, 'perm.ex-fs.residuo_AP': -0.61667, 'perm.ex-fs.Maturato': 1.33333, 'perm.ex-fs.Saldo': 0.71666, 'permessi.residuo_AP': None, 'permessi.Maturato': None, 'permessi.Saldo': None}



## Note
Questo modulo si occupa solo del parsing: riceve PDF testuali e produce un dizionario con i dati estratti.
La validazione, gestione e utilizzo di questi dati è delegata ad altre parti del progetto.
nel file "suddivisione_busta_paga" viene riportato la divisione del file in zone che è stato usato nel progetto



## Obiettivo

L'obiettivo principale del codice è convertire la sezione tabellare delle voci variabili di un PDF in dati strutturati, con due sezioni distinte e parallele:

1.  **Codici e descrizioni** delle voci.
2.  **Valori numerici** associati (importi base, riferimento, trattenute, competenze).
Il risultato finale è un unico **DataFrame Pandas** facile da analizzare e utilizzare per successive elaborazioni.

---

# Struttura del Codice di Estrazione voci

Il file è organizzato in diverse funzioni, ognuna con un compito specifico, garantendo modularità e chiarezza.

### 1. `extract_pdf(path_cedolino, bbox)` 

Coordina l'intero processo di estrazione, pulizia e strutturazione dei dati.

| Parametro | Descrizione | Default |
| :--- | :--- | :--- |
| `path_cedolino` | Percorso del file PDF da analizzare. | File di test (`dataset/cedolini/cleaned`) |
| `bbox` | **Bounding box** (coordinate) per ritagliare l'area di interesse del PDF (sezione voci variabili). | *Nessuno* (richiesto) |

**Procedura:**

1.  Apre il PDF con `pdfplumber`, seleziona la **seconda pagina** (`pdf.pages[1]`) e applica il **ritaglio** (`crop`) in base al `bbox`.
2.  Estrae il testo, lo suddivide in righe e lo pulisce tramite `clean_list` e `clean_string`.
3.  Elabora due liste parallele: voci (`lista_info`) e campi numerici (`lista_info_campi`).
4.  Chiama `extract_code_descriptions()` e `extract_values()` per strutturare i dati.
5.  Unisce i risultati in un **unico DataFrame finale**.

**Output (Esempio di Colonne):**

| `CODICE` | `DESCRIZIONE` | `IMPORTOsBASE` | `RIFERIMENTO` | `TRATTENUTE` | `COMPETENZE` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| $\text{A001}$ | $\text{Stipendio Base}$ | $\dots$ | $\dots$ | $\dots$ | $\dots$ |

---

### 2. `clean_string(s, campo=False)`

Funzione di **pulizia testuale** per uniformare il testo: rimuove parentesi, unisce valori numerici a unità di misura (`ORE`, `GG`, `%`) con un underscore (`_`), e gestisce l'allineamento delle righe.

### 3. `clean_list(lista, campi=False)`

Applica `clean_string()` a ogni riga della lista fornita.

### 4. `extract_code_descriptions(lista)`

Estrae il **`CODICE`** (stringa alfanumerica di 6 caratteri, pattern `^[A-Za-z0-9]{6}`) e la **`DESCRIZIONE`** (testo descrittivo) dalle righe, creando un DataFrame parziale.

### 5. `extract_values(lista_info_campi)`

Estrae e tabula i valori numerici. Identifica le posizioni delle colonne (`IMPORTOsBASE`, etc.) e ricostruisce la tabella valore per valore.

### 6. `gestisci_riga_speciale(riga)`

Gestisce righe che non seguono lo schema regolare, come:
* **"Residuo"**: Assegna i valori a `RIFERIMENTO` e `TRATTENUTE`.
* **"Voce Tariffa"**: Riconosce il codice e assegna i valori a tutte le colonne numeriche.


### 7. `extract_voci_variabili(path, busta_dict)` - *Funzione Principale*

coordina l'estrazione e mette i dati nel formato desiderato nel dizionario che rappresenta la busta paga.

| Parametro | Descrizione | Default |
| :--- | :--- | :--- |
| `path` | Percorso del file PDF da analizzare.
| `busta_dict` | rappresenta la busta pagha in formato di dizionario.  

**Procedura:**

1.  chiama la funzione extract_pdf per ottenere il dataframe corrispondente alle voci variabili del documento.
2.  itera sulle righe del dataframe per riga e per ogni riga aggiunge i suoi campi individualmente in un dizionario
3.  aggiunge il dizionario nella lista delle voci variabili

---

## ⚙️ Flusso di Lavoro Riassunto

1.  **Lettura e Ritaglio** del PDF tramite `pdfplumber`.
2.  **Pulizia** del testo estratto (`clean_list`, `clean_string`).
3.  **Separazione** in due dataset paralleli: Voci e Valori.
4.  **Strutturazione** di Codici/Descrizioni (`extract_code_descriptions`) e Valori Numerici (`extract_values`).
5.  **Gestione** dei casi speciali (`gestisci_riga_speciale`).
6.  **Merge** dei risultati in un unico DataFrame finale.
---

