# Progetto RAG con LLM per la Validazione di Dati dei Cedolini (Payroll)

## Descrizione del Progetto

Questo progetto mira a costruire un sistema di **Retrieval-Augmented Generation (RAG)** per automatizzare la **validazione dei dati numerici** estratti dai cedolini di payroll confrontandoli con le regole e normative contenute in un documento PDF (TERZIARIO - Confcommercio (H011) - Contratto collettivo nazionale di lavoro per i dipendenti da aziende del terziario: distribuzione e servizi - Codice contratto: H011 - CCNL in vigore: 22/03/2024)

L'obiettivo finale è creare un "checker" che utilizzi un LLM per:
1.  **Recuperare** le norme pertinenti (ad esempio, minimo tabellare, aliquote contributive) tramite una **query semantica** sul database vettoriale.
2.  **Confrontare** i valori recuperati con i dati numerici forniti in formato JSON (i dati del cedolino).
3.  **Segnalare** eventuali non conformità.

---

## 🏗 Architettura del Sistema

Il sistema RAG si articola nelle seguenti fasi principali:

### 1. Estrazione e Preparazione del Documento PDF

Questa fase è cruciale per trasformare il PDF in dati strutturati e interrogabili.

* **Obiettivo:** Ottenere testo puro e tabelle in un formato leggibile per l'LLM e il database vettoriale.
* **Strumento:** Si utilizza `pdfplumber`.
* **Strategie di Estrazione (da definire):**
    * **Soluzione 1 (Semplice):** Estrarre tutto in un'unica stringa di testo (`page.extract_text()`), scartando le parti inutili. Questo è il percorso più veloce.
    * **Soluzione 2 (Più accurata):** Dividere testo e tabelle. `page.extract_tables()` produce una lista di tabelle facilmente analizzabili, idealmente in formato **JSON** o archiviate in un **database vettoriale separato**. Questa soluzione richiede un'analisi manuale per definire le coordinate delle tabelle (stimando $x_0, y_0, x_1, y_1$ in pixel e convertendo in punti: $Punti = \frac{Pixel}{Risoluzione}$ - se $Risoluzione = 150$).

### 2. Chunking (Suddivisione del Testo)

Il testo estratto è troppo lungo per essere gestito in una sola volta dall'LLM o dal database vettoriale.

* **Azione:** Il testo viene suddiviso in blocchi (chunk) di dimensioni gestibili.
* **Considerazioni:**
    * **Soluzione 1:** Avremo un chunk unico.
    * **Soluzione 2:** Bisogna assicurarsi che l'algoritmo di chunking **non separi le tabelle** dal testo circostante (se integrate) o che le gestisca separatamente.

### 3. Creazione degli Embeddings

* **Azione:** Ogni chunk di testo viene elaborato da un modello di embedding (vettorizzazione).
* **Risultato:** Il testo viene convertito in un **lungo vettore numerico** che ne rappresenta il significato semantico, permettendo al computer di calcolare la similarità.

### 4. Database Vettoriale

* **Obiettivo:** Archiviare e indicizzare i vettori creati per una ricerca semantica rapida e efficiente.
* **Strumento:** Si utilizzerà **FAISS** (sviluppato da Facebook).

### 5. Modello LLM e Interrogazione (Query)

* **Strumento:** Si utilizza **Ollama** per eseguire LLM di grandi dimensioni in locale o su un server.
* **Modelli in Prova (Versione 2):** Per ridurre la complessità e velocizzare i tempi di risposta, si stanno provando modelli più piccoli come:
    * `ollama pull mistral`
    * `ollama pull mistral:7b-instruct-q4`
    * `ollama pull gemma:7b-instruct-q4`
    * `ollama pull phi3:mini`
* **Chain Type (Metodo di Aggregazione della Risposta):**
    * Si valuteranno diverse tipologie di catene di LangChain (es. **`stuff`**, **`map_reduce`**, **`refine`**) per ottimizzare la qualità della risposta.

---

### Dati e Prompt Ottimali

* **Dati in JSON:**
    * Normalizzare i valori numerici in **float**.
    * Garantire chiavi chiare e attributi **parlanti** (senza abbreviazioni).
    * Date in formato `anno-mese-giorno`.
* **Prompt per l'LLM:**
    * Deve essere **esplicito** e non contenere parole con puntini di sospensione.
    * Spiegare anche le sigle.
    * Dimensioni ideali: qualche KB.

---

## Valutazione del Modello

La valutazione del sistema è fondamentale per garantire l'affidabilità e la correttezza delle risposte.

### Metriche Quantitative (LangChain Evaluation)

Si può preparare un **dataset di test** con domande e risposte attese per valutare automaticamente il sistema (usando `qa.invoke`).

* **Metriche RAG:** `recall@k`, `precision@k`, **Mean Reciprocal Rank (MRR)**, valutate sulle risposte raccolte dal vectorstore.

### Metriche Qualitative (Valutazione Umana)

* **Focalizzarsi su:** Correttezza, completezza, chiarezza, stile, sicurezza e affidabilità.


## Documenti da testare
## Errori da trovare
- Azienda 200 dip 03 – Inserito Fondo Est di 12 (al posto di 2) carico dipendente e Quas di 150 carico dipendente (importo e categoria sbagliati, spetta solo ai Quadri)
- Azienda 200 dip 05 – Scatti di anzianità aumentati e 3elem diminuito. In aggiunta, Ulteriore detrazione L.207/24 sbagliata
- Azienda 200 dip 22 – Inserito contributo Negri carico dipendente (spetta solo ai Dirigenti), imponibile IRPEF diminuito e imposta da pagare alzata

- Azienda 200 dip 06 – Cedolino Corretto
- Azienda 200 dip 10 – Modificato minimo tabellare (obbligatorio da contratto nazionale)
