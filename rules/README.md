# 1 Estrazione del pdf
- Contiene i passaggi fondamentali di un sistema Retrieval-Augmented Generation (RAG), preparando un documento PDF per una successiva ricerca semantica con un modello di linguaggio (LLM)
- soluzione 1: tutto in un unico file di testo
- soluzione 2: dividere testo e tabelle (più onerosa in termini di tempo)
page.extract_test() di pdf_plumebr deforma il contenuto delle tabelle. page.extract_tabales ottiene una lista di tabelle facilmente analizzabili
Per LLM serve del testo puro da inserire automaticamente e delle tabelle in un formato leggibile (JSON), oppure in un database vettoriale separato per effettuare RAG

- per la soluzione 2 serve prendere tutti i box delle tabelle manualmente
- aprire l'immagine -> identifica la tabella -> stimare x0 (sinistra) y0 (alto), x1 (destra) y1 (basso). Questo per trovare le coordinate.
Punti = Pixel / Risoluzione. Se la risoluzione = 150, Coordinate in punti = coordinate in pixel /150

# 2 Fase di chunking
- per la prima soluzione abbiamo un chunk unico.
- Per la seconda soluzione bisogna evitare che i chunk separino le tabelle
- Il testo estratto è troppo lungo per essere gestito in una volta sola da un modello LLM o da un database vettoriale

# 3 Creare Embeddings
- il testo viene convertito in un formato numerico che i computer possono utilizzare per calcolare la similarità semantica
- azione: ogni chunk viene elaborato da questo modello, e il risultato è un lungo vettore che ne rappresenta il significato

# 4 Database Vettoriale
- i vettori creati devono essere archiviati e indicizzati per consentire una ricerca rapida

# 5 Query

# 6 Modello LLM
- Ollama è uno strumento che permette di eseguire LLM di grande dimensioni direttamente su pc.
1) scaricare ed instalalre Ollama dal sito ufficiale
2) ollama run llama3
- capire come farlo girare su di un server
- scaricare l'app Ollama. Eseguire da linea di comando: ollama run llama3

#### Librerie
- langchain-community: per integrare ollama


## Cose da aggiungere
- estrazione del testo
- ricezione dati json del payroll
- tradurre in italiano
- combinare, query e dati
- capire se è possibile usare più query insieme