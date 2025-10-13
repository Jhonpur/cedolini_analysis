# import json
# import psycopg2
# from funzioni_inserimento import inserisci_cedolino, inserisci_presenza, inserisci_voce, inserisci_rateo

# def main():
#     # Caricamento dei dati nel json
#     with open("dataset/payrolls_json/payroll_22.json", 'r', encoding="utf-8") as f:
#         dati = json.load(f)

#     DB_DIR = "/var/lib/postgresql/17/main
#     # Context manager
#     with psycopg2.connect(
#         dbname="cedolini-db",
#         user="root",
#         password="Smantellato2_", 
#         host="localhost",  # "db" se nel container
#         port="5432"
#     ) as conn:
#         with conn.cursor() as cur:

#             # Inserisci Dipendente e Azienda
#             cur.execute(
#                 "INSERT INTO Dipendenti (codice_dipendente) VALUES (%s) ON CONFLICT DO NOTHING;",
#                 (dati.get("informazioni_dipendente", {}).get("codice_dipendente"),)
#             )
#             cur.execute(
#                 "INSERT INTO Aziende (codice_azienda) VALUES (%s) ON CONFLICT DO NOTHING;",
#                 (dati.get("informazioni_azienda", {}).get("codice_azienda"),)
#             )

#             # Prepariamo i dati per Cedolini usando .get()
#             dati_cedolino = {
#                 "data_riferimento": dati.get("periodo_riferimento"),
#                 "data_retribuzione": dati.get("periodo_di_retribuzione"),
#                 "codice_dipendente": dati.get("informazioni_dipendente", {}).get("codice_dipendente"),
#                 "codice_azienda": dati.get("informazioni_azienda", {}).get("codice_azienda"),
#                 "centro_costo": dati.get("centro_di_costo"),
#                 "tipo_costo": dati.get("tipo_costo"),
#                 "ragg_app": dati.get("ragg.app"),
#                 "settimane_inps": dati.get("inps", {}).get("inps_settimane"),
#                 "giorni_inps": dati.get("inps", {}).get("inps_giorni"),
#                 "ore_inps": dati.get("inps", {}).get("inps_ore"),
#                 "minimale_ore": dati.get("minimale", {}).get("minimale_ore"),
#                 "giorni_lavorato": dati.get("lavorato", {}).get("lavorato_giorni"),
#                 "totale_ore_ordinarie": dati.get("ore_ordinarie"),
#                 "ore_straordinarie": dati.get("lavorato", {}).get("lavorato_ore_straordinarie"),
#                 "giorni_detrazione": dati.get("giorni_detrazioni"),
#                 "imponibile_inps": dati.get("progressivi", {}).get("imp._inps"),
#                 "imponibile_inail": dati.get("progressivi", {}).get("imp._inail"),
#                 "imponibile_irpef": dati.get("progressivi", {}).get("imp._irpef"),
#                 "irpef_pagata": dati.get("progressivi", {}).get("irpef_pagata"),
#                 "fondo_31_12": dati.get("tfr", {}).get("f.do_31/12"),
#                 "rivalutazione": dati.get("tfr", {}).get("rivalutaz."),
#                 "importo_rivalutato": dati.get("tfr", {}).get("imp.rival."),
#                 "quota_anno": dati.get("tfr", {}).get("quota_anno"),
#                 "tfr_a_fondi": dati.get("tfr", {}).get("tfr_a_fondi"),
#                 "anticipi": dati.get("tfr", {}).get("anticipi"),
#                 "totale_competenze": dati.get("totale_competenze"),
#                 "totale_trattenute": dati.get("totale_trattenute"),
#                 "arrotondamento": dati.get("arrotondamento"),
#                 "netto_mese": dati.get("netto_al_mese"),
#             }

#             cedolino_id = inserisci_cedolino(cur, dati_cedolino)

#             # Inserimento voci variabili
#             for voce in dati.get("voci_variabili", []):
#                 # Inseriamo le competenze (se presenti)
#                 if voce.get("competenze") is not None:
#                     voce_competenza = {
#                         "codice_voce": voce.get("codice"),
#                         "descrizione": voce.get("descrizione"),
#                         "importo": voce.get("competenze"),
#                         "tipo_voce": "competenza"
#                     }
#                     inserisci_voce(cur, cedolino_id, voce_competenza)
                
#                 # Inseriamo le trattenute (se presenti)
#                 if voce.get("trattenute") is not None:
#                     voce_trattenuta = {
#                         "codice_voce": voce.get("codice"),
#                         "descrizione": voce.get("descrizione"),
#                         "importo": voce.get("trattenute"),
#                         "tipo_voce": "trattenuta"
#                     }
#                     inserisci_voce(cur, cedolino_id, voce_trattenuta)

#             # Inserimento presenze
#             for presenza in dati.get("lista_gorni_ore_lavorate", []):
#                 inserisci_presenza(cur, cedolino_id, presenza)

#             # Inserimento ratei
#             for key, value in dati.get("ratei", {}).items():
#                 rateo = {
#                             "tipo_rateo": key,  # es. "ferie", "permessi"
#                             "residuo_ap": value.get("residuo_ap"),
#                             "maturato": value.get("maturato"),
#                             "goduto": value.get("goduto"),
#                             "saldo": value.get("saldo"),
#                         }
#                 inserisci_rateo(cur, cedolino_id, rateo)
                
#                 # per testare inserimento
#                 try:
#                     # ... operazioni di inserimento ...
#                     cur.execute("SELECT * FROM Cedolini;")
#                     print(cur.fetchall())
#                 finally:
#                     conn.rollback()



# Gestito tramite context manager
# conn.commit()
# cur.close()
# conn.close()

# Dopo aver caricato il JSON (riga 9)
# print(" Chiavi principali del JSON:")
# print(list(dati.keys()))
# print("\n Info dipendente:")
# print(dati.get("info_dipendente", "CHIAVE NON TROVATA"))
# print("\n Info azienda:")
# print(dati.get("info_azienda", "CHIAVE NON TROVATA"))
# PATH DOVE VENGONO SLAVATI I DATI, POSIZIONE DEL DBimport json

import json
import psycopg2
from funzioni_inserimento import (
    inserisci_cedolino,
    inserisci_presenza,
    inserisci_voce,
    inserisci_rateo,
    inserisci_dipendente_e_azienda,
    estrai_ratei_da_json
)

def main():
    with open("dataset/payrolls_json/payroll_5.json", 'r', encoding="utf-8") as f:
        dati = json.load(f)

    try:
        conn = psycopg2.connect(
            dbname="cedolini_db",
            user="postgres",
            password="postgres", 
            host="localhost",
            port="5433"
        )

        cur = conn.cursor()

        # === Inserimento dati base ===
        inserisci_dipendente_e_azienda(cur, dati)
        print("Inseriti dipendente e azienda")

        # === Inserimento cedolino (facoltativo in test) ===
        cedolino_id = inserisci_cedolino(cur, dati)
        print(f"Cedolino inserito con ID {cedolino_id}")

        # Inserimento delle presenze (giorno e ore lavorate)
        for giorno_ore in dati.get("lista_gorni_ore_lavorate", []):
            # sicurezza: la lista deve avere almeno 2 elementi
            if len(giorno_ore) < 2:
                print(f"Dato di presenza non valido: {giorno_ore}")
                continue

            presenza = {
                "giorno": giorno_ore[0],
                "ore_ordinarie": giorno_ore[1],
                #"ore_straordinarie": None
            }
            inserisci_presenza(cur, cedolino_id, presenza)
        print("Inserite presenze")

        # Inserimento voci retributive
        for voce in dati.get("voci_variabili", []):
            inserisci_voce(cur, cedolino_id, voce)
        print("Inserite voci retributive")

        
        # Inserisci i ratei associati
        ratei_json = dati.get("ratei", {})
        for rateo in estrai_ratei_da_json(ratei_json):
            inserisci_rateo(cur, cedolino_id, rateo)
        # for rateo in dati.get("ratei", []):
        #     inserisci_rateo(cur, cedolino_id, rateo)
        print("Inseriti ratei")


        # === Controllo dati prima del rollback ===
        cur.execute("SELECT * FROM Aziende;")
        risultati = cur.fetchall()
        # cur.execute("SELECT * FROM Dipendenti;")
        # risultati = cur.fetchall()
        # cur.execute("SELECT * FROM Ratei;")
        # risultati = cur.fetchall()
        # cur.execute("SELECT * FROM PresenzeOre;")
        # risultati = cur.fetchall()
        # cur.execute("SELECT * FROM Cedolini;")
        # risultati = cur.fetchall()
        # cur.execute("SELECT * FROM vociretributive;")
        # risultati = cur.fetchall()
        print("\nCedolini inseriti (non ancora committati):")
        for r in risultati:
            print(r)

        # === Annulla tutto (rollback manuale) ===
        conn.rollback()
        print("\nRollback eseguito: nessuna modifica permanente nel DB.")

    except psycopg2.Error as e:
        print("Errore nel database:", e)

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
            print("Connessione chiusa.")

if __name__ == "__main__":
    main()