import re, hashlib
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

#parsed_dict = {'info_azienda:\n': [('nome_azienda', 'G. MARIANI SRL'), ('indirizzo_azienda', 'VIA VITTORIO EMANUELE 6, 20900 MONZA (MB)'), ('codice_azienda', '000200'), ('ragione_sociale', 'G. MARIANI SRL'), ('codice_fiscale_azienda', '03672240151'), ('posizione_inps', '4932021881/01'), ('p.a.t. inail', '025038632/58'), ('filliale', '0000000001 , monza')],
                # 'info_dipendente:\n': [('nome_e_cognome_dip', 'COLOMBI ELISA'), ('indirizzo_dipendente', 'VIA DON ETTORE CAZZANIGA 13, 20845 SOVICO (MB)'), ('codice_dipendente', '0000003'), ('codice_fiscale_dipendente', 'CLMLSE69D46I690O'), ('matricola', '000015'), ('data_di_nascita', '06-04-1969')],
                # 'elementi_della_retribuzione:\n': [('paga_base', '1.613,11000'), ('scatti_n.9,00', '205,47000'), ('conting.', '532,54000'), ("3'elemen.", '11,36000'), ('s.minimo_s', '171,64000'), ('sup.ass.', '514,56000'), ('totale', '3.048,68000')],
                # 'inps:\n': [('inps_settimane', '4'), ('inps_giorni', '26'), ('inps_ore', '139')],
                # 'minimale:\n': [('minimale_giorni', '1'), ('minimale_ore', '139')],
                # 'lavorato:\n': [('lavorato_giorni', '19'), ('lavorato_ore_ordinarie', '113,50'), ('lavorato_ore_straordinarie', None)],
                # 'lista_gorni_ore_lavorate:n': [('DO 1', 0), ('LU 2', 0), ('MA 3', '6,30'), ('ME 4', '6,30'), ('GI 5', '6,30'), ('VE 6', '6,30'), ('SA 7', '4,00'), ('DO 8', 0), ('LU 9', 0), ('MA 10', '6,30'), ('ME 11', '6,30'), ('GI 12', '6,30'), ('VE 13', '6,30'), ('SA 14', '4,00'), ('DO 15', 0), ('LU 16', 0), ('MA 17', '6,30'), ('ME 18', '6,30'), ('GI 19', '6,30'), ('VE 20', '6,30'), ('SA 21', '4,00'), ('DO 22', 0), ('LU 23', 0), ('MA 24', '6,30'), ('ME 25', 0), ('GI 26', 0), ('VE 27', '6,30'), ('SA 28', '4,00'), ('DO 29', 0), ('LU 30', 0), ('MA 31', '6,30')],
                # 'ore_ordinarie:\n': '113,30',
                # 'periodo_riferimento:\n': 'Dicembre 2024',
                # 'tipo_lavoro:\n': 'Lavoro dipendente',
                # 'periodo_di_retribuzione:\n': 'Gennaio 2025',
                # 'variabi_di:\n': '12/2024',
                # 'data_di_assunzione:\n': '02-01-1991',
                # 'data_cessazione:\n': 'None',
                # 'OPE:\n': 'None',
                # 'tipo_livello:\n': 'Livello 2',
                # 'qta_part_time:\n': '75.00%',
                # 'giorni_detrazioni:\n': '31',
                # 'prossimo_scatto:\n': '7-2027',
                # 'netto_al_mese:\n': '1.679,00€',
                # 'totale_competenze:\n': '4.660,96',
                # 'totale_trattenute\n:': '2.981,96',
                # 'arrotondamento:\n': 'None',
                # 'centro_di_costo:\n': 'LABORATORIO 2',
                # 'tipo_costo:\n': 'None',
                # 'ragg.app:\n': 'None',
                # 'progressivi:\n': [('imp._inps', '2.287,00'), ('imp._inail', '1.562,00'), ('imp._irpef', '1.908,23'), ('irpef_pagata', '176,23')],
                # 'tfr:\n': [('f.do_31/12', '22.090,07'), ('rivalutaz.', '124,10'), ('imp.rival.', '21,10'), ('quota_anno', '164,45'), ('tfr_a_fondi', None), ('anticipi', None)],
                # 'ratei:\n': [('ferie.residuo_AP', '-572,11382'), ('ferie.Maturato', '10,50000'), ('ferie.Saldo', '-561,61382'), ('perm.ex-fs.residuo_AP', '-9,42004'), ('perm.ex-fs.Maturato', '2,00000'), ('perm.ex-fs.Saldo', '-7,42004'), ('permessi.residuo_AP', '-23,86085'), ('permessi.Maturato', '3,50000'), ('permessi.Saldo', '-20,36085')]}

# anonymize = anonymize_dict()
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