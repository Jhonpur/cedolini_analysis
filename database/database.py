import json
import psycopg2
from database.inserimento import inserisci_cedolino, inserisci_presenza, inserisci_voce, inserisci_rateo

with open("dati.json", encoding="utf-8") as f:
    dati = json.load(f)

conn = psycopg2.connect(
    dbname="cedolini",
    user="admin",
    password="admin",
    host="localhost",  # usa "db" se sei nel container
    port="5432"
)
cur = conn.cursor()

# Inserisci Dipendente e Azienda se necessario
cur.execute(
    "INSERT INTO Dipendenti (codice_dipendente) VALUES (%s) ON CONFLICT DO NOTHING;",
    (dati.get("info_dipendente", {}).get("codice_dipendente"),)
)
cur.execute(
    "INSERT INTO Aziende (codice_azienda) VALUES (%s) ON CONFLICT DO NOTHING;",
    (dati.get("info_azienda", {}).get("codice_azienda"),)
)

# Prepara i dati per Cedolini usando .get()
dati_cedolino = {
    "data_riferimento": dati.get("periodo_riferimento"),
    "data_retribuzione": dati.get("periodo_di_retribuzione"),
    "codice_dipendente": dati.get("info_dipendente", {}).get("codice_dipendente"),
    "codice_azienda": dati.get("info_azienda", {}).get("codice_azienda"),
    "centro_costo": dati.get("centro_di_costo"),
    "tipo_costo": dati.get("tipo_costo"),
    "ragg_app": dati.get("ragg.app"),
    "settimane_inps": dati.get("inps", {}).get("inps_settimane"),
    "giorni_inps": dati.get("inps", {}).get("inps_giorni"),
    "ore_inps": dati.get("inps", {}).get("inps_ore"),
    "minimale_ore": dati.get("minimale", {}).get("minimale_ore"),
    "giorni_lavorato": dati.get("lavorato", {}).get("lavorato_giorni"),
    "totale_ore_ordinarie": dati.get("ore_ordinarie"),
    "ore_straordinarie": dati.get("lavorato", {}).get("lavorato_ore_straordinarie"),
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

cedolino_id = inserisci_cedolino(cur, dati_cedolino)

# Inserisci voci variabili (se presenti)
for voce in dati.get("voci_variabili", []):
    inserisci_voce(cur, cedolino_id, voce)

# Inserisci presenze (se presenti)
for presenza in dati.get("lista_gorni_ore_lavorate", []):
    inserisci_presenza(cur, cedolino_id, presenza)

# Inserisci ratei (se presenti)
for key, value in dati.get("ratei", {}).items():
    inserisci_rateo(cur, cedolino_id, {key: value})

conn.commit()
cur.close()
conn.close()