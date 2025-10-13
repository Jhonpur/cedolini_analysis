import re, hashlib
from datetime import datetime
'''
def hash_value(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def anonymize_text(text: str) -> str:
    if not text:
        return text

    original = text  # per eventuale hash intera riga

    # Codice fiscale (16 caratteri alfanumerici)
    text = re.sub(
        r'\b([A-Za-z]{6}[0-9]{2}[A-Za-z][0-9]{2}[A-Za-z][0-9]{3}[A-Za-z])\b',
        lambda m: hash_value(m.group(1).upper()), text
    )

    # PAT INAIL (8-9 cifre + "/" + 2 cifre)
    text = re.sub(
        r'\b(\d{8,9}/\d{2})\b',
        lambda m: hash_value(m.group(1)), text
    )

    # Posizione INPS (10-12 cifre di fila)
    text = re.sub(
        r'\b(\d{10,12})\b',
        lambda m: hash_value(m.group(1)), text
    )

    # Data di nascita (gg-mm-aaaa o gg/mm/aaaa)
    text = re.sub(
        r'\b(\d{2}[-/]\d{2}[-/]\d{4})\b',
        lambda m: hash_value(m.group(1)), text
    )

    # Ragione sociale (SRL, SPA, SAS, ecc.) → hash intera riga
    if re.search(r'\b(srl|spa|snc|sas|sapa)\b', original, re.IGNORECASE):
        return hash_value(original)

    # Indirizzi (via, viale, piazza, corso, strada) → hash intera riga
    if re.search(r'\b(via|viale|piazza|corso|strada)\b', original, re.IGNORECASE):
        return hash_value(original)

    return text
'''

def hash_value(s: str) -> str:
    """Calcola l'hash SHA256 di una stringa e restituisce l'esadecimale."""
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

# elenco delle chiavi del dict da anonimizzare con hashing
SENSITIVE_KEYS = {
    "nome_azienda",
    "indirizzo_azienda",
    "nome_e_cognome_dipendente",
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
    Ritorna un nuovo dict anonimizzato.
    """
    anon_data = {}
    for key, value in data.items():
        if key in SENSITIVE_KEYS and value:
            anon_data[key] = hash_value(str(value))
        elif isinstance(value, dict):  # se ci sono tuple annidati, anonimizziamo ricorsivamente 
            anon_data[key] = anonymize_dict(value)
        elif isinstance(value, list):
            # MODIFICA QUI: gestisci le liste di tuple
            anon_list = []
            for v in value:
                if isinstance(v, tuple) and len(v) == 2:  # È una tupla (chiave, valore)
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

def formatta_date(dati):
    """
    Controlla e formatta le date presenti nel dizionario 'dati'
    in stringhe 'YYYY-MM-DD' compatibili con PostgreSQL.

    Gestisce formati tipo:
    - '23-05-2023' → '2023-05-23'
    - 'Dicembre 2024' → '2024-12-01'
    - 'Gennaio 2025' → '2025-01-01'
    """

    mesi = {
        "gennaio": 1, "febbraio": 2, "marzo": 3, "aprile": 4, "maggio": 5, "giugno": 6,
        "luglio": 7, "agosto": 8, "settembre": 9, "ottobre": 10, "novembre": 11, "dicembre": 12
    }

    def parse_data(valore):
        if not valore or not isinstance(valore, str):
            return None

        valore = valore.strip().lower()

        # Caso 1: formato tipo "23-05-2023"
        try:
            data = datetime.strptime(valore, "%d-%m-%Y")
            return data.strftime("%Y-%m-%d")
        except ValueError:
            pass

        # Caso 2: formato tipo "Dicembre 2024"
        parti = valore.split()
        if len(parti) == 2:
            mese_nome, anno = parti
            mese_num = mesi.get(mese_nome)
            if mese_num:
                return f"{anno}-{mese_num:02d}-01"

        return None  # se non riconosciuto

    # Applica la conversione ai campi di interesse
    for chiave in ["periodo_riferimento", "periodo_di_retribuzione", "data_di_assunzione"]:
        if chiave in dati:
            dati[chiave] = parse_data(dati[chiave])

    return dati



# parsed_dict = {'info_azienda': {'nome_azienda': 'G. MARIANI SRL', 'indirizzo_azienda': 'VIA VITTORIO EMANUELE 6, 20900 MONZA (MB)', 'codice_azienda': '000200', 'ragione_sociale': 'G. MARIANI SRL', 'codice_fiscale_azienda': '03672240151', 'posizione_inps': '4932021881/01', 'p.a.t. inail': '025054178/60', 'filliale': '0000000001 , monza'},
#                 'info_dipendente': {'nome_e_cognome_dip': 'MODICA ELISA', 'indirizzo_dipendente': 'via Piermarini Giuseppe 52, 20853 BIASSONO (MB)', 'codice_dipendente': '0000022', 'codice_fiscale_dipendente': 'MDCLSE74R68F704I', 'matricola': None, 'data_di_nascita': '28-10-1974'},
#                 'elementi_della_retribuzione': {'paga_base': 1192.46, 'conting.': 524.22, "3'elemen.": 11.36, 'sup.ass.': 1845.29, 'totale': 3573.33},
#                 'inps': {'inps_settimane': 4.0, 'inps_giorni': 26.0, 'inps_ore': 95.0},
#                 'minimale': {'minimale_giorni': None, 'minimale_ore': 95.0},
#                 'lavorato': {'lavorato_giorni': 15.0, 'lavorato_ore_ordinarie': 75.0, 'lavorato_ore_straordinarie': None},
#                 'lista_gorni_ore_lavorate': [('domenica 1', 0), ('lunedi 2', 0), ('martedi 3', 5.0), ('mercoledi 4', 5.0), ('giovedi 5', 5.0), ('venerdi 6', 5.0), ('sabato 7', 0), ('domenica 8', 0), ('lunedi 9', 0), ('martedi 10', 5.0), ('mercoledi 11', 5.0), ('giovedi 12', 5.0), ('venerdi 13', 5.0), ('sabato 14', 0), ('domenica 15', 0), ('lunedi 16', 0), ('martedi 17', 5.0), ('mercoledi 18', 5.0), ('giovedi 19', 5.0), ('venerdi 20', 5.0), ('sabato 21', 0), ('domenica 22', 0), ('lunedi 23', 0), ('martedi 24', 5.0), ('mercoledi 25', 0), ('giovedi 26', 0), ('venerdi 27', 5.0), ('sabato 28', 0), ('domenica 29', 0), ('lunedi 30', 0), ('martedi 31', 5.0)],
#                 'ore_ordinarie': '75.0',
#                 'periodo_riferimento': 'Dicembre 2024',
#                 'tipo_lavoro': 'Lavoro dipendente',
#                 'periodo_di_retribuzione': 'Gennaio 2025',
#                 'variabi_di': '12/2024',
#                 'data_di_assunzione': '23-05-2023',
#                 'data_cessazione': 'None',
#                 'IMP': 'None',
#                 'tipo_livello': 'Livello 4',
#                 'percentuale_part_time': '50.0',
#                 'giorni_detrazioni': '31.0',
#                 'prossimo_scatto': '6-2026',
#                 'netto_al_mese': '1000.0',
#                 'totale_competenze': '3698.62',
#                 'totale_trattenute': '2699.58',
#                 'arrotondamento': '0.96',
#                 'centro_di_costo': 'None',
#                 'tipo_costo': 'None',
#                 'ragg.app': 'None',
#                 'progressivi': {'imp._inps': 1787.0, 'imp._inail': 810.0, 'imp._irpef': 1067.66, 'irpef_pagata': 579.52},
#                 'tfr': {'f.do_31/12': None, 'rivalutaz.': None, 'imp.rival.': None, 'quota_anno': 128.5, 'tfr_a_fondi': 128.5, 'anticipi': None},
#                 'ratei': {'ferie.residuo_AP': -49.3, 'ferie.Maturato': 7.0, 'ferie.Saldo': -42.3, 'perm.ex-fs.residuo_AP': -0.61667, 'perm.ex-fs.Maturato': 1.33333, 'perm.ex-fs.Saldo': 0.71666, 'permessi.residuo_AP': None, 'permessi.Maturato': None, 'permessi.Saldo': None},
#                 'voci_variabili': [{'codice': 'Z00010', 'descrizione': 'Anticipo Retribuzione', 'importo_base': '21,26982', 'riferimento': '84,00000_ORE', 'trattenute': None, 'competenze': '1.786,66'}, {'codice': 'Z00015', 'descrizione': 'Recupero Anticipo MP', 'importo_base': None, 'riferimento': None, 'trattenute': '1.786,66', 'competenze': None}, {'codice': 'Z00016', 'descrizione': 'Recupero Anticipo Fest. MP', 'importo_base': None, 'riferimento': None, 'trattenute': '68,72', 'competenze': None}, {'codice': 'Z00020', 'descrizione': 'Retribuzione Ordinaria MP', 'importo_base': '21,26982', 'riferimento': '84,00000_ORE', 'trattenute': None, 'competenze': '1.786,66'}, {'codice': 'Z01139', 'descrizione': "Festivita' non godute MP", 'importo_base': '68,71788', 'riferimento': '1,00000_GG', 'trattenute': None, 'competenze': '68,72'}, {'codice': 'ZP0101', 'descrizione': "Festivita'goduta MP", 'importo_base': None, 'riferimento': '10,00000_ORE', 'trattenute': None, 'competenze': None}, {'codice': 'ZP9960', 'descrizione': 'Arrotond. mese pr.', 'importo_base': None, 'riferimento': None, 'trattenute': '0,07', 'competenze': None}, {'codice': '005061', 'descrizione': 'TFR a fondo Allianz', 'importo_base': '128,50', 'riferimento': '100,00000_%', 'trattenute': '128,50', 'competenze': None}, {'codice': 'Z31000', 'descrizione': 'Contributo Fondo EST', 'importo_base': None, 'riferimento': None, 'trattenute': '2,00', 'competenze': None}, {'codice': 'Z00000', 'descrizione': 'Contributo IVS', 'importo_base': '1.787,00', 'riferimento': '9,19000_%', 'trattenute': '164,23', 'competenze': None}, {'codice': 'Z00054', 'descrizione': 'FIS D.Lgs.148/2015 fino 15 dip', 'importo_base': '1.787,00', 'riferimento': '0,26667_%', 'trattenute': '4,77', 'competenze': None}, {'codice': '003041', 'descrizione': 'Ente Bilaterale Commercio', 'importo_base': '858,34', 'riferimento': '0,05000_%', 'trattenute': '0,43', 'competenze': None}, {'codice': 'Z20100', 'descrizione': 'Contr. base FONDO MARIO NEGRI', 'importo_base': None, 'riferimento': None, 'trattenute': '48,00', 'competenze': None}, {'codice': 'F02000', 'descrizione': 'Imponibile IRPEF', 'importo_base': '1.067,66', 'riferimento': None, 'trattenute': None, 'competenze': None}, {'codice': 'F02010', 'descrizione': 'IRPEF lorda', 'importo_base': '745,56', 'riferimento': None, 'trattenute': None, 'competenze': None}, {'codice': 'F02500', 'descrizione': 'Detrazioni lav.dip.', 'importo_base': '166,04', 'riferimento': None, 'trattenute': None, 'competenze': None}, {'codice': 'F02703', 'descrizione': 'Indennità L.207/24', 'importo_base': None, 'riferimento': None, 'trattenute': None, 'competenze': '56,58'}, {'codice': 'F03020', 'descrizione': 'Ritenute IRPEF', 'importo_base': None, 'riferimento': None, 'trattenute': '579,52', 'competenze': None}, {'codice': 'F09110', 'descrizione': 'Addizionale regionale 2024 LOMBARDIA Residuo', 'importo_base': None, 'riferimento': '310.90', 'trattenute': '31.09', 'competenze': None}, {'codice': 'F09130', 'descrizione': 'Addizionale comunale 2024 BIASSONO Residuo', 'importo_base': None, 'riferimento': '140.89', 'trattenute': '14.09', 'competenze': None}, {'codice': None, 'descrizione': 'Retribuzione utile T.F.R.', 'importo_base': '1.855,38', 'riferimento': None, 'trattenute': None, 'competenze': None}, {'codice': None, 'descrizione': 'Quota T.F.R.', 'importo_base': '128,50', 'riferimento': None, 'trattenute': None, 'competenze': None}, {'codice': None, 'descrizione': 'Imp. INAIL', 'importo_base': '810.00', 'riferimento': 'Voce Tariffa 0722', 'trattenute': '3.11', 'competenze': None}]}
# anonymize = anonymize_dict(parsed_dict)
# print(anonymize)

# def anonymize_value(value):
#     """Anonimizza ricorsivamente qualsiasi tipo di valore"""
#     if isinstance(value, dict):
#         # È un dizionario - anonimizza le chiavi sensibili
#         anon_dict = {}
#         for k, v in value.items():
#             if k in SENSITIVE_KEYS and v:
#                 anon_dict[k] = hash_value(str(v))
#             else:
#                 anon_dict[k] = anonymize_value(v)  # per valori annidati
#         return anon_dict
    
#     elif isinstance(value, list):
#         # È una lista - controlla se sono tuple (chiave, valore)
#         if value and isinstance(value[0], tuple) and len(value[0]) == 2:
#             # Lista di tuple (chiave, valore) - anonimizza i valori sensibili
#             anon_list = []
#             for key, val in value:
#                 if key in SENSITIVE_KEYS and val:
#                     anon_list.append((key, hash_value(str(val))))
#                 else:
#                     anon_list.append((key, anonymize_value(val)))
#             return anon_list
#         else:
#             # Lista normale - anonimizza ogni elemento
#             return [anonymize_value(item) for item in value]
    
#     else:
#         # È un valore semplice (stringa, numero, etc.)
#         return value

# #Anonimizza tutto il dizionario, incluse liste di tuple e dizionari    
# def anonymize_dict(data: dict) -> dict:
#     anon_data = {}
#     for key, value in data.items():
#         anon_data[key] = anonymize_value(value)
#     return anon_data