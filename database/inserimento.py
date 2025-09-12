import psycopg2

conn = psycopg2.connect(
    dbname="cedolini",
    user="admin",
    password="admin",
    host="localhost",
    port="5432"
)
cur = conn.cursor()


def inserisci_cedolino(cur, dati):
    query = """
    INSERT INTO Cedolini (
        data_riferimento, data_retribuzione, codice_dipendente, codice_azienda,
        centro_costo, tipo_costo, ragg_app,
        settimane_inps, giorni_inps, ore_inps, minimale_ore, giorni_lavorato,
        totale_ore_ordinarie, ore_straordinarie, giorni_detrazione,
        imponibile_inps, imponibile_inail, imponibile_irpef, irpef_pagata,
        fondo_31_12, rivalutazione, importo_rivalutato, quota_anno,
        tfr_a_fondi, anticipi,
        totale_competenze, totale_trattenute, arrotondamento, netto_mese
    ) VALUES (
        %(data_riferimento)s, %(data_retribuzione)s, %(codice_dipendente)s, %(codice_azienda)s,
        %(centro_costo)s, %(tipo_costo)s, %(ragg_app)s,
        %(settimane_inps)s, %(giorni_inps)s, %(ore_inps)s, %(minimale_ore)s, %(giorni_lavorato)s,
        %(totale_ore_ordinarie)s, %(ore_straordinarie)s, %(giorni_detrazione)s,
        %(imponibile_inps)s, %(imponibile_inail)s, %(imponibile_irpef)s, %(irpef_pagata)s,
        %(fondo_31_12)s, %(rivalutazione)s, %(importo_rivalutato)s, %(quota_anno)s,
        %(tfr_a_fondi)s, %(anticipi)s,
        %(totale_competenze)s, %(totale_trattenute)s, %(arrotondamento)s, %(netto_mese)s
    ) RETURNING cedolino_id;
    """
    cur.execute(query, dati)
    return cur.fetchone()[0]  # restituisce l'ID del cedolino


def inserisci_presenza(cur, cedolino_id, presenza):
    query = """
    INSERT INTO PresenzeOre (cedolino_id, giorno, ore_ordinarie, ore_straordinarie, ferie, permessi, malattia)
    VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING presenza_id;
    """
    cur.execute(query, (
        cedolino_id,
        presenza["giorno"],
        presenza.get("ore_ordinarie", 0),
        presenza.get("ore_straordinarie", 0),
        presenza.get("ferie", 0),
        presenza.get("permessi", 0),
        presenza.get("malattia", 0)
    ))
    return cur.fetchone()[0]

def inserisci_giustificativo(cur, presenza_id, giustificativo):
    query = """
    INSERT INTO Giustificativi (presenza_id, codice, ore, minuti, descrizione)
    VALUES (%s, %s, %s, %s, %s);
    """
    cur.execute(query, (
        presenza_id,
        giustificativo["codice"],
        giustificativo["ore"],
        giustificativo["minuti"],
        giustificativo["descrizione"]
    ))

def inserisci_timbratura(cur, presenza_id, timbratura):
    query = """
    INSERT INTO Timbrature (presenza_id, entrata, uscita)
    VALUES (%s, %s, %s);
    """
    cur.execute(query, (
        presenza_id,
        timbratura["entrata"],
        timbratura["uscita"]
    ))


def inserisci_voce(cur, cedolino_id, voce):
    query = """
    INSERT INTO VociRetributive (cedolino_id, codice_voce, descrizione, importo, tipo_voce)
    VALUES (%s, %s, %s, %s, %s);
    """
    cur.execute(query, (
        cedolino_id,
        voce["codice_voce"],
        voce["descrizione"],
        voce["importo"],
        voce["tipo_voce"]
    ))

def inserisci_rateo(cur, cedolino_id, rateo):
    query = """
    INSERT INTO Ratei (cedolino_id, tipo_rateo, residuo_ap, maturato, goduto, saldo)
    VALUES (%s, %s, %s, %s, %s, %s);
    """
    cur.execute(query, (
        cedolino_id,
        rateo["tipo_rateo"],
        rateo["residuo_ap"],
        rateo["maturato"],
        rateo["goduto"],
        rateo["saldo"]
    ))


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
