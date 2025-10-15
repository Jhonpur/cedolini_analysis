# Query da poter chiamare

- query3_1 = "Il contributo Fondo Est a carico del dipendente è corretto?"
- query3_2 = "Il QU.A.S. a chi è in carico? è giusto così?"

- query5_1 = "Lo scatto di anzianità è corretto?"
- query5_2 = "Il 3elem fornito è corretto?"
- query5_2 = "La detrazione del L.207/24 è corretta?"

- query22_1 = "Il dipendente ha diritto al contributo Negri?"
- query22_2 = "L'imponibile IRPEF ha subito delle variazioni?"
- query22_3 = "L'imposta da pagare è corretta?"

- Azienda 200 dip 03 - Inserito Fondo Est di 12 (al posto di 2) carico dipendente e Quas di 150 carico dipendente (importo e categoria sbagliati, spetta solo ai Quadri)
- Azienda 200 dip 05 - Scatti di anzianità aumentati e 3elem diminuito. In aggiunta, Ulteriore detrazione L.207/24 sbagliata
- Azienda 200 dip 22 - Inserito contributo Negri carico dipendente (spetta solo ai Dirigenti), imponibile IRPEF diminuito e imposta da pagare alzata.

# Diversi tipi di template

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

- le risposte sono troppo lunghe e mi ritorna un json