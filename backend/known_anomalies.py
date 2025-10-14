'''
- Azienda 200 dip 03 - Inserito Fondo Est di 12 (al posto di 2) carico dipendente e Quas di 150 carico dipendente (importo e categoria sbagliati, spetta solo ai Quadri)
- Azienda 200 dip 05 - Scatti di anzianità aumentati e 3elem diminuito. In aggiunta, Ulteriore detrazione L.207/24 sbagliata
- Azienda 200 dip 22 - Inserito contributo Negri carico dipendente (spetta solo ai Dirigenti), imponibile IRPEF diminuito e imposta da pagare alzata.

'''

def match_known_errors(payroll_json, known_errors):
    rilevati = []

    # Voci variabili per confronto
    voci = payroll_json.get("voci_variabili", [])
    tipo_livello = payroll_json.get("tipo_livello", "")

    for err in known_errors:
        codice = err.get("codice_voce")
        condizione = err.get("condizione")
        campo = err.get("campo_controllato")
        nota = err.get("note")

        for voce in voci:
            if voce.get("codice") == codice:
                valore = voce.get(campo)

                # Match semplice: importo != 2.00
                if "importo != 2.00" in condizione:
                    if valore and round(float(valore), 2) != 2.00:
                        rilevati.append({
                            "codice": codice,
                            "descrizione": voce.get("descrizione"),
                            "valore": valore,
                            "condizione": condizione,
                            "note": nota
                        })

                # QUAS solo per Quadri
                elif "valore_presente == True" in condizione:
                    if tipo_livello != "Quadro":
                        rilevati.append({
                            "codice": codice,
                            "descrizione": voce.get("descrizione"),
                            "valore": valore,
                            "condizione": "QUAS presente ma livello != Quadro",
                            "note": nota
                        })

                # Diminuzione del 3° elemento
                elif "3ELEM" in codice and "importo < valore_storico" in condizione:
                    valore_corrente = voce.get("importo_base") or voce.get("competenze")
                    valore_storico = err.get("valore_storico")  # da popolare tu
                    if valore_corrente and valore_storico and float(valore_corrente) < float(valore_storico):
                        rilevati.append({
                            "codice": codice,
                            "descrizione": voce.get("descrizione"),
                            "valore": valore_corrente,
                            "condizione": f"{valore_corrente} < {valore_storico}",
                            "note": nota
                        })

                # Aggiungi altri controlli qui…

    return rilevati
