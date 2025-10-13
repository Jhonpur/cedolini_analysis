import psycopg2

# da togliere crea problemi instaurando connessione globale
# conn = psycopg2.connect(
#     dbname="cedolini",
#     user="postgres",
#     password="Smantellato2_",
#     host="localhost",
#     port="5432"
# )
# cur = conn.cursor()

def inserisci_dipendente_e_azienda(cur, dati_json):
    """
    Inserisce i dati di dipendente e azienda nelle relative tabelle PostgreSQL.
    Richiede un cursore psycopg2 già attivo (cur).
    """
    # === DIPENDENTE ===
    info_dip = dati_json.get("informazioni_dipendente", {})

    dipendente = {
        "codice_dipendente": info_dip.get("codice_dipendente"),
        "nome_cognome": info_dip.get("nome_e_cognome_dipendente"),
        "codice_fiscale_dip": info_dip.get("codice_fiscale_dipendente"),
        "indirizzo_dip": info_dip.get("indirizzo_dipendente"),
        "matricola": info_dip.get("matricola"),
        "data_di_nascita": info_dip.get("data_di_nascita"),
        "data_assunzione": dati_json.get("data_di_assunzione"),
        "data_cessazione": dati_json.get("data_cessazione"),
        "tipo_ccnl": dati_json.get("tipo_contratto"),
        "livello": dati_json.get("tipo_livello"),
        "orario_contrattuale": dati_json.get("percentuale_part_time"),
    }

    query_dip = """
    INSERT INTO Dipendenti (
        codice_dipendente, nome_cognome, codice_fiscale_dip, indirizzo_dip, matricola,
        data_di_nascita, data_assunzione, data_cessazione, tipo_ccnl, livello, orario_contrattuale
    )
    VALUES (
        %(codice_dipendente)s, %(nome_cognome)s, %(codice_fiscale_dip)s, %(indirizzo_dip)s, %(matricola)s,
        %(data_di_nascita)s, %(data_assunzione)s, %(data_cessazione)s, %(tipo_ccnl)s, %(livello)s, %(orario_contrattuale)s
    )
    ON CONFLICT (codice_dipendente) DO NOTHING;
    """
    cur.execute(query_dip, dipendente)

    # === AZIENDA ===
    info_az = dati_json.get("informazioni_azienda", {})

    azienda = {
        "codice_azienda": info_az.get("codice_azienda"),
        "ragione_sociale": info_az.get("ragione_sociale"),
        "indirizzo": info_az.get("indirizzo_azienda"),
        "codice_fiscale_az": info_az.get("codice_fiscale_azienda"),
        "posizione_inps": info_az.get("posizione_inps"),
        "p_a_t_inail": info_az.get("p.a.t. inail"),
        "dipendenza_filiale": info_az.get("filiale"),
    }

    query_az = """
    INSERT INTO Aziende (
        codice_azienda, ragione_sociale, indirizzo, codice_fiscale_az,
        posizione_inps, pat_inail, dipendenza_filiale
    )
    VALUES (
        %(codice_azienda)s, %(ragione_sociale)s, %(indirizzo)s, %(codice_fiscale_az)s,
        %(posizione_inps)s, %(p_a_t_inail)s, %(dipendenza_filiale)s
    )
    ON CONFLICT (codice_azienda) DO NOTHING;
    """
    cur.execute(query_az, azienda)


def inserisci_cedolino(cur, dati):
    """
    Estrae i dati necessari dal JSON annidato e inserisce un record nella tabella Cedolini.
    Restituisce l'ID del cedolino inserito.
    """
    info_dip = dati.get("informazioni_dipendente", {})
    info_az = dati.get("informazioni_azienda", {})

    cedolino = {
        "periodo_riferimento": dati.get("periodo_riferimento"),
        "periodo_retribuzione": dati.get("periodo_di_retribuzione"),
        "codice_dipendente": dati.get("informazioni_dipendente", {}).get("codice_dipendente"),
        "codice_azienda": dati.get("informazioni_azienda", {}).get("codice_azienda"),
        "centro_costo": dati.get("centro_di_costo"),
        "tipo_costo": dati.get("tipo_costo"),
        "ragg_app": dati.get("ragg.app"),
        "paga_base": dati.get("elementi_della_retribuzione", {}).get("paga_base"),
        "scatti": None,
        "contingenti": dati.get("elementi_della_retribuzione", {}).get("conting."),
        "elemento_3": dati.get("elementi_della_retribuzione", {}).get("3'elemen."),
        "superminimo": dati.get("elementi_della_retribuzione", {}).get("sup.ass."),
        "superminimo_assorbibile": None,
        "totale_elementi": dati.get("elementi_della_retribuzione", {}).get("totale"),
        "settimane_inps": dati.get("inps", {}).get("inps_settimane"),
        "giorni_inps": dati.get("inps", {}).get("inps_giorni"),
        "ore_inps": dati.get("inps", {}).get("inps_ore"),
        "minimale_giorni": dati.get("minimale", {}).get("minimale_giorni"),
        "minimale_ore": dati.get("minimale", {}).get("minimale_ore"),
        "giorni_lavorato": dati.get("lavorato", {}).get("lavorato_giorni"),
        "ore_ordinarie_lavorato": dati.get("lavorato", {}).get("lavorato_ore_ordinarie"),
        "ore_straordinarie_lavorato": dati.get("lavorato", {}).get("lavorato_ore_straordinarie"),
        "giorni_detrazione": dati.get("giorni_detrazioni"),
        "imponibile_inps": dati.get("progressivi", {}).get("imp._inps"),
        "imponibile_inail": dati.get("progressivi", {}).get("imp._inail"),
        "imponibile_irpef": dati.get("progressivi", {}).get("imp._irpef"),
        "irpef_pagata": dati.get("progressivi", {}).get("irpef_pagata"),
        "fondo_31_12": dati.get("tfr", {}).get("f.do_31/12"),
        "rivalutazione": dati.get("tfr", {}).get("rivalutaz."),
        "importo_rivalutato": dati.get("tfr", {}).get("imp.rival."),
        "quota_anno": dati.get("tfr", {}).get("quota_anno"),
        "tfr_a_fondi": dati.get("tfr", {}).get("tfr_a_fondi"),
        "anticipi": dati.get("tfr", {}).get("anticipi"),
        "totale_competenze": dati.get("totale_competenze"),
        "totale_trattenute": dati.get("totale_trattenute"),
        "arrotondamento": dati.get("arrotondamento"),
        "netto_mese": dati.get("netto_al_mese"),
    }

    query = """
    INSERT INTO Cedolini (
        periodo_riferimento, periodo_retribuzione, codice_dipendente, codice_azienda,
        centro_costo, tipo_costo, ragg_app,
        paga_base, scatti, contingenti, elemento_3, superminimo, superminimo_assorbibile, totale_elementi,
        settimane_inps, giorni_inps, ore_inps, minimale_giorni, minimale_ore,
        giorni_lavorato, ore_ordinarie_lavorato, ore_straordinarie_lavorato, giorni_detrazione,
        imponibile_inps, imponibile_inail, imponibile_irpef, irpef_pagata,
        fondo_31_12, rivalutazione, importo_rivalutato, quota_anno,
        tfr_a_fondi, anticipi,
        totale_competenze, totale_trattenute, arrotondamento, netto_mese
    ) VALUES (
        %(periodo_riferimento)s, %(periodo_retribuzione)s, %(codice_dipendente)s, %(codice_azienda)s,
        %(centro_costo)s, %(tipo_costo)s, %(ragg_app)s,
        %(paga_base)s, %(scatti)s, %(contingenti)s, %(elemento_3)s, %(superminimo)s, %(superminimo_assorbibile)s, %(totale_elementi)s,
        %(settimane_inps)s, %(giorni_inps)s, %(ore_inps)s, %(minimale_giorni)s, %(minimale_ore)s,
        %(giorni_lavorato)s, %(ore_ordinarie_lavorato)s, %(ore_straordinarie_lavorato)s, %(giorni_detrazione)s,
        %(imponibile_inps)s, %(imponibile_inail)s, %(imponibile_irpef)s, %(irpef_pagata)s,
        %(fondo_31_12)s, %(rivalutazione)s, %(importo_rivalutato)s, %(quota_anno)s,
        %(tfr_a_fondi)s, %(anticipi)s,
        %(totale_competenze)s, %(totale_trattenute)s, %(arrotondamento)s, %(netto_mese)s
    ) RETURNING cedolino_id;
"""
    cur.execute(query, cedolino)
    return cur.fetchone()[0]  # restituisce l'ID del cedolino


def inserisci_presenza(cur, cedolino_id, dati):
    """
    Inserisce una presenza nella tabella PresenzeOre.
    presenza: dict con chiavi 'giorno', 'ore_ordinarie'
    """
    query = """
    INSERT INTO PresenzeOre (
        cedolino_id, giorno, ore_ordinarie
    ) VALUES (%s, %s, %s)
    RETURNING presenza_id;
    """
    presenze = (
        cedolino_id,
        dati.get("giorno"),
        dati.get("ore_ordinarie", 0),
        #dati.get("ore_straordinarie")
    )

    cur.execute(query, presenze)
    return cur.fetchone()[0]

# non la usaiamo
# def inserisci_giustificativo(cur, presenza_id, giustificativo):
#     query = """
#     INSERT INTO Giustificativi (presenza_id, codice, ore, minuti, descrizione)
#     VALUES (%s, %s, %s, %s, %s);
#     """
#     cur.execute(query, (
#         presenza_id,
#         giustificativo["codice"],
#         giustificativo["ore"],
#         giustificativo["minuti"],
#         #giustificativo["descrizione"]
#     ))

# non la usiamo
# def inserisci_timbratura(cur, presenza_id, timbratura):
#     query = """
#     INSERT INTO Timbrature (presenza_id, entrata, uscita)
#     VALUES (%s, %s, %s);
#     """
#     cur.execute(query, (
#         presenza_id,
#         timbratura["entrata"],
#         timbratura["uscita"]
#     ))


def inserisci_voce(cur, cedolino_id, voce):
    """
    Inserisce una voce retributiva nella tabella VociRetributive.
    voce: dict con chiavi 'codice', 'descrizione', 'importo_base', 'riferimento', 'trattenute', 'competenze'
    """
    query = """
    INSERT INTO VociRetributive (
        cedolino_id, codice, descrizione, importo_base, riferimento, trattenute, competenze
    ) VALUES (%s, %s, %s, %s, %s, %s, %s);
    """
    cur.execute(query, (
        cedolino_id,
        voce.get("codice"),
        voce.get("descrizione"),
        voce.get("importo_base"),
        voce.get("riferimento"),
        voce.get("trattenute"),
        voce.get("competenze")
    ))

def inserisci_rateo(cur, cedolino_id, rateo):
    """
    Inserisce un rateo nella tabella Ratei.
    rateo: dict con chiavi 'tipo_rateo', 'residuo_ap', 'maturato', 'goduto', 'saldo'
    """
    query = """
    INSERT INTO Ratei (
        cedolino_id, tipo_rateo, residuo_ap, maturato, goduto, saldo
    ) VALUES (%s, %s, %s, %s, %s, %s);
    """
    cur.execute(query, (
        cedolino_id,
        rateo.get("tipo_rateo"),
        rateo.get("residuo_ap"),
        rateo.get("maturato"),
        rateo.get("goduto"),
        rateo.get("saldo")
    ))

# funzione per inserire dati in lista per corretto salvattogio in DB
def estrai_ratei_da_json(ratei_json):
    tipi = set()
    for k in ratei_json:
        tipo = k.split('.')[0]
        tipi.add(tipo)
    lista_ratei = []
    for tipo in tipi:
        rateo = {
            "tipo_rateo": tipo,
            "residuo_ap": ratei_json.get(f"{tipo}.residuo_AP"),
            "maturato": ratei_json.get(f"{tipo}.Maturato"),
            "goduto": ratei_json.get(f"{tipo}.Goduto"),  # potrebbe essere sempre None
            "saldo": ratei_json.get(f"{tipo}.Saldo"),
        }
        lista_ratei.append(rateo)
    return lista_ratei

# with conn:
#     with conn.cursor() as cur:
#         # 1. Inserisco il cedolino
#         cedolino_id = inserisci_cedolino(cur, dati_cedolino)

#         # 2. Inserisco presenze, giustificativi e timbrature
#         for presenza in lista_presenze:
#             presenza_id = inserisci_presenza(cur, cedolino_id, presenza)
#             for g in presenza["giustificativi"]:
#                 inserisci_giustificativo(cur, presenza_id, g)
#             for t in presenza["timbrature"]:
#                 inserisci_timbratura(cur, presenza_id, t)

#         # 3. Inserisco voci retributive
#         for voce in lista_voci:
#             inserisci_voce(cur, cedolino_id, voce)

#         # 4. Inserisco ratei
#         for rateo in lista_ratei:
#             inserisci_rateo(cur, cedolino_id, rateo)

# conn.commit()
