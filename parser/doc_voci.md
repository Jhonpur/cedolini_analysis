## Obiettivo

L'obiettivo principale del codice è convertire la sezione tabellare delle voci variabili di un PDF in dati strutturati, con due sezioni distinte e parallele:

1.  **Codici e descrizioni** delle voci.
2.  **Valori numerici** associati (importi base, riferimento, trattenute, competenze).
Il risultato finale è un unico **DataFrame Pandas** facile da analizzare e utilizzare per successive elaborazioni.

---

## Struttura del Codice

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
