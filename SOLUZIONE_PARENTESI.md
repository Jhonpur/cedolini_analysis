# 🔧 Soluzione al Problema delle Parentesi nei Cedolini

## 📋 Problema Identificato

Nei cedolini, i valori tra parentesi `(12,00)` rappresentano importi che **NON devono essere sommati** nel calcolo del totale trattenute. Tuttavia, il parser attualmente:

1. Cattura `(12,00)` con il regex
2. La funzione `to_float()` rimuove le parentesi 
3. Converte il valore in `12.00` (positivo)
4. Viene sommato nel totale → causando discrepanza

## ✅ Soluzione Proposta

Modifichiamo `to_float()` in `parser/extract_voices.py` per:
- **Rilevare** se il valore originale è tra parentesi
- **Restituire `None`** se è tra parentesi (così non viene sommato)
- OPPURE **restituire valore negativo** (se preferisci tenerli come negativi)

### Opzione 1: Ignorare Completamente (Consigliata)

```python
def to_float(val):
    if val is None:
        return None
    
    s = str(val).strip()
    
    # 🔧 NUOVO: Se il valore è tra parentesi, restituisci None
    if s.startswith('(') and s.endswith(')'):
        return None
    
    # Controllo se contiene lettere (non è un numero)
    if re.search(r"[a-zA-Z]", s):
        return s
    
    # Gestione multipli punti
    if s.count(".") > 1 and "," not in s:
        parts = s.split(".")
        s = "".join(parts[:-1]) + "." + parts[-1]
    
    # Conversione
    try:
        return float(s)
    except ValueError:
        # Formato italiano (punto migliaia, virgola decimale)
        s2 = s.replace(".", "").replace(",", ".")
        try:
            return float(s2)
        except ValueError:
            return s
```

### Opzione 2: Trattare come Negativi

```python
def to_float(val):
    if val is None:
        return None
    
    s = str(val).strip()
    
    # 🔧 NUOVO: Se il valore è tra parentesi, trattalo come negativo
    is_negative = False
    if s.startswith('(') and s.endswith(')'):
        is_negative = True
        s = s[1:-1]  # Rimuovi le parentesi
    
    # Controllo se contiene lettere
    if re.search(r"[a-zA-Z]", s):
        return s
    
    # Gestione multipli punti
    if s.count(".") > 1 and "," not in s:
        parts = s.split(".")
        s = "".join(parts[:-1]) + "." + parts[-1]
    
    # Conversione
    try:
        result = float(s)
        return -result if is_negative else result
    except ValueError:
        # Formato italiano
        s2 = s.replace(".", "").replace(",", ".")
        try:
            result = float(s2)
            return -result if is_negative else result
        except ValueError:
            return s
```

## 🎯 Quale Scegliere?

### Se scegli **Opzione 1** (None):
- ✅ Pro: Semplice e chiaro
- ✅ Pro: I valori tra parentesi vengono completamente ignorati nelle somme
- ❌ Contro: Perdi l'informazione che c'era un valore

### Se scegli **Opzione 2** (Negativo):
- ✅ Pro: Mantieni l'informazione del valore
- ✅ Pro: Puoi fare analisi più avanzate (es. sommare negativi e positivi)
- ❌ Contro: Devi modificare `get_valore_numerico()` in `known_errors.py` per gestire i negativi

## 📝 Modifica da Fare

**File da modificare**: `parser/extract_voices.py`

**Linee da sostituire**: ~60-76 (la funzione `to_float()`)

**Dopo la modifica**:
1. Ri-processa i cedolini caricandoli di nuovo
2. I nuovi JSON avranno `null` (se Opzione 1) o valori negativi (se Opzione 2) per i valori tra parentesi
3. La regola `check_totale_trattenute()` non li conterà più nella somma

## 🧪 Test

Dopo la modifica, riprocessa questi cedolini e verifica:
- **Azienda 200 dip 05**: Il totale trattenute dovrebbe ora corrispondere
- **Azienda 200 dip 22**: Il totale trattenute dovrebbe ora corrispondere

## ⚠️ Nota Importante

Dopo aver modificato `to_float()`, devi:
1. Cancellare i JSON esistenti in `database/json_cedolini/`
2. Ricaricare i PDF tramite l'endpoint `/secure-upload`
3. I nuovi JSON avranno i valori tra parentesi gestiti correttamente

---

**Quale opzione preferisci? Ti implemento quella che scegli.**
