# 📄 Documentazione – Funzione di Anonimizzazione Dati

## 📌 Obiettivo
Questo modulo implementa una funzione di **anonimizzazione dei dati sensibili** contenuti nei dizionari generati dal parsing dei cedolini.  
L'anonimizzazione avviene tramite **hashing SHA256**, che garantisce:
- **irreversibilità** (non è possibile risalire al valore originale);
- **unicità consistente** (lo stesso valore produce sempre lo stesso hash);
- **non collisione** (ridotta probabilità che due valori diversi producano lo stesso hash).

---

## ⚙️ Funzionalità principali
- **`hash_value(s: str)`**  
  Funzione di utilità che calcola l’hash SHA256 di una stringa e restituisce l’esadecimale.

- **`SENSITIVE_KEYS`**  
  Insieme di chiavi considerate sensibili (codice fiscale, nome e cognome, indirizzi, P.A.T. INAIL, posizione INPS, ecc.).  
  Solo i valori associati a queste chiavi vengono anonimizzati.

- **`anonymize_dict(data: dict)`**  
  Funzione ricorsiva che:
  - Hasha i valori corrispondenti alle chiavi sensibili.
  - Gestisce **dizionari annidati**, **liste** e **liste di tuple**.
  - Mantiene intatta la struttura del dizionario di input.

---

## 🏗️ Struttura del codice

```python
def hash_value(s: str) -> str:
    """Calcola l'hash SHA256 di una stringa e restituisce l'esadecimale."""
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

SENSITIVE_KEYS = {
    "nome_azienda",
    "indirizzo_azienda",
    "nome_e_cognome_dip",
    "indirizzo_dipendente",
    "codice_fiscale",
    "pat_inail",
    "posizione_inps",
    "ragione_sociale",
    "indirizzo",
    "codice_fiscale_2",
    "p.a.t. inail",
    "cognome_e_nome_2",
    "codice_fiscale_pagina_2",
    "data_di_nascita",
    "codice_fiscale_dipendente",  
    "codice_fiscale_azienda",
}

def anonymize_dict(data: dict) -> dict:
    """
    Hasha inline i valori sensibili in base alle chiavi specificate.
    Ritorna un nuovo dict anonimizzato, mantenendo la struttura originale.
    """
    anon_data = {}
    for key, value in data.items():
        if key in SENSITIVE_KEYS and value:
            anon_data[key] = hash_value(str(value))
        elif isinstance(value, dict):  
            anon_data[key] = anonymize_dict(value)
        elif isinstance(value, list):
            anon_list = []
            for v in value:
                if isinstance(v, tuple) and len(v) == 2:  
                    tuple_key, tuple_value = v
                    if tuple_key in SENSITIVE_KEYS and tuple_value:
                        anon_list.append((tuple_key, hash_value(str(tuple_value))))
                    else:
                        anon_list.append(v)
                elif isinstance(v, dict):
                    anon_list.append(anonymize_dict(v))
                else:
                    anon_list.append(v)
            anon_data[key] = anon_list
        else:
            anon_data[key] = value
    return anon_data
```

---

## 🔒 Esempio d’uso

### Input
```python
parsed_dict = {
    "info_azienda": {
        "nome_azienda": "G. MARIANI SRL",
        "indirizzo_azienda": "VIA VITTORIO EMANUELE 6, MONZA",
        "codice_fiscale_azienda": "03672240151"
    },
    "info_dipendente": {
        "nome_e_cognome_dip": "MODICA ELISA",
        "codice_fiscale_dipendente": "MDCLSE74R68F704I",
        "data_di_nascita": "28-10-1974"
    }
}
```

### Output
```python
{
    "info_azienda": {
        "nome_azienda": "f2a2f2f7c2a1...",
        "indirizzo_azienda": "0b83e1d0e432...",
        "codice_fiscale_azienda": "d92f85b61df7..."
    },
    "info_dipendente": {
        "nome_e_cognome_dip": "deaa8b2a1cde...",
        "codice_fiscale_dipendente": "f92f6db9d41e...",
        "data_di_nascita": "7c5a68e3d7cf..."
    }
}
```

---

## 🧪 Note sulle versioni di test
All’interno del file sono presenti **script e funzioni commentate** (`anonymize_text`, `anonymize_value`, ecc.).  
Questi sono **esperimenti iniziali** per testare diversi approcci all’anonimizzazione (regex dirette, hashing dell’intera riga, anonimizzazione ricorsiva).  
La versione attuale consolidata da usare in produzione è **`anonymize_dict` con `SENSITIVE_KEYS`**.

---

## 🚀 Come usare
1. Importa la funzione nel tuo script:
   ```python
   from anonymizer import anonymize_dict
   ```
2. Passa il dizionario con i dati estratti:
   ```python
   anonymized = anonymize_dict(parsed_dict)
   ```
3. Utilizza `anonymized` per storage, analisi o esportazione.

---

## ✅ Vantaggi
- Mantiene **integrità della struttura dati**.  
- Hashing consistente → utile per correlazioni anonime (es. stesso CF sempre lo stesso hash).  
- Gestisce correttamente dizionari complessi con **liste, tuple e annidamenti**.  
- Facile da integrare in pipeline di parsing ed ETL.
