# NUOVE REGOLE DA AGGIUNGERE A known_errors.py

Copia queste 4 nuove funzioni nel file `backend/known_errors.py` PRIMA della sezione "FUNZIONE PRINCIPALE DI VALIDAZIONE".

## 1. check_minimo_tabellare()
Verifica che la paga base rispetti i minimi contrattuali CCNL per ogni livello

## 2. check_terzo_elemento()  
Verifica che il 3° elemento sia presente e abbia il valore corretto (11.36€)

## 3. check_scatti_anzianita()
Verifica che gli scatti siano calcolati correttamente (numero scatti x valore scatto)

## 4. check_detrazione_irpef_avanzata()
Verifica dettagliata della detrazione L.207/24 in base alle fasce di reddito

---

## STEP 1: Rimuovi check_totale_trattenute dalla lista regole

Nella funzione `validate_payroll()`, commenta la riga:

```python
regole = [
    check_fondo_est,
    check_quas_dipendente,
    check_contributo_negri,
    check_detrazioni_fiscali,
    check_coerenza_imponibili,
    # check_totale_trattenute,  # <-- COMMENTA QUESTA
    check_netto_busta
]
```

## STEP 2: Aggiungi le nuove regole alla lista

```python
regole = [
    check_fondo_est,
    check_quas_dipendente,
    check_contributo_negri,
    check_coerenza_imponibili,
    check_minimo_tabellare,           # NUOVO
    check_terzo_elemento,              # NUOVO
    check_scatti_anzianita,            # NUOVO
    check_detrazione_irpef_avanzata,  # NUOVO
    check_netto_busta
]
```

## STEP 3: Aggiorna i valori da contratto

Devi aprire il PDF "TERZIARIO - Confcommercio (H011).pdf" e trovare:

1. **Minimi tabellari per livello** (aggiorna in check_minimo_tabellare)
2. **Valore 3° elemento** (aggiorna in check_terzo_elemento)
3. **Valore scatto di anzianità** (aggiorna in check_scatti_anzianita)

---

Ti scrivo ora le funzioni complete in un formato che puoi copiare facilmente.
