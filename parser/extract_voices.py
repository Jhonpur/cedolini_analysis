import pdfplumber
import re
import pandas as pd


#versione che lavora solo su una pagina
"""def extract_pdf(path_cedolino=r"dataset/cedolini/cleaned/Azienda 200 dip 22 - mese 01.2025_clean.pdf", bbox=(36, 270, 590, 600)):
    
    with pdfplumber.open(path_cedolino) as pdf:
        num_pagine = len(pdf.pages)
        
        page = pdf.pages[1]
        crop = page.crop(bbox=bbox) #solo la parte voce variabili
        text = crop.extract_text(layout=True, keep_blank_chars=True, x_tolerance=1)
        lista_info = []
        for line in text.split('\n'):
                lista_info.append(line)


        lista_info = [riga for riga in lista_info if riga.strip() != ""]

        del lista_info[0]   # elimino la prima riga che non serve

        lista_info_campi = lista_info.copy()

        del lista_info[0]   # elimino la riga dei campi che in questa lista non serve

        lista_info = clean_list(lista_info)
        lista_info_campi = clean_list(lista_info_campi, campi=True)

        # vengono passate due liste con la stessa lunghezza, vengono ritornati dei dataframe con i campi
        codes_descriptions = extract_code_descriptions(lista_info)
        attributes = extract_values(lista_info_campi)

        result = pd.concat([codes_descriptions, attributes], axis=1)

    return result """


#versione che lavora su tutte le pagine dalla seconda fino all'ultima 
def extract_pdf(path_cedolino=r"dataset/cedolini/cleaned/Azienda 200 dip 22 - mese 01.2025_clean.pdf", bbox=(36, 270, 590, 600)):
    
    all_results = [] # lista per accumulare DataFrame delle varie pagine

    with pdfplumber.open(path_cedolino) as pdf:
        num_pagine = len(pdf.pages)
        
        #ciclo dalla seconda pagina( indice 1) fino all'ultima
        for i in range(1,num_pagine):
            page = pdf.pages[i]
            crop = page.crop(bbox=bbox) #solo la parte voce variabili
            text = crop.extract_text(layout=True, keep_blank_chars=True, x_tolerance=1)
            lista_info = []
            for line in text.split('\n'):
                    lista_info.append(line)


            lista_info = [riga for riga in lista_info if riga.strip() != ""]

            if len(lista_info) < 2:
                continue  # se la pagina è vuota o strana, salta

            del lista_info[0]   # elimino la prima riga che non serve

            lista_info_campi = lista_info.copy()

            del lista_info[0]   # elimino la riga dei campi che in questa lista non serve

            lista_info = clean_list(lista_info)
            lista_info_campi = clean_list(lista_info_campi, campi=True)

            # vengono passate due liste con la stessa lunghezza, vengono ritornati dei dataframe con i campi
            codes_descriptions = extract_code_descriptions(lista_info)
            attributes = extract_values(lista_info_campi)

            result = pd.concat([codes_descriptions, attributes], axis=1)
            
            all_results.append(result)

        if all_results:
            final_df = pd.concat(all_results, ignore_index = True)    
        else:
            final_df = pd.DataFrame()    

    return final_df


# def to_float(val):
#     if val is None:
#         return None
#     s = str(val).strip()
#     if re.search(r"[a-zA-Z]", s):
#         return s
#     # più di un punto e nessuna virgola
#     if s.count(".") > 1 and "," not in s:
#         parts = s.split(".")
#         s = "".join(parts[:-1]) + "." + parts[-1]
#     try:
#         return float(s.replace(",", "."))
#     except ValueError:
#         return s

def to_float(val):
    if val is None:
        return None
    # controllo per lettere, se ci sono lasciamo stringa
    s = str(val).strip()
    if re.search(r"[a-zA-Z]", s):
        return s
    # controllo se c'è più di un punto
    if s.count(".") > 1 and "," not in s:
        # si lascia solo l'ultimo . (che è per il decimale)
        parts = s.split(".")
        s = "".join(parts[:-1]) + "." + parts[-1]
    # conversione
    try:
        return float(s)
    except ValueError:
        # converte la versione italiana (punto migliaia, virgola decimale)
        s2 = s.replace(".", "").replace(",", ".")
        try:
            return float(s2)
        except ValueError:
            return s

#funzione per estrazione delle voci variabili 
def extract_voci_variabili(path, busta_dict):
    df = extract_pdf(path)   # ottengo il dataframe delle voci variabili del cedolino.
    busta_dict["voci_variabili"] = []

    for row in df.itertuples():
        dict = {}
        dict["codice"] = row.CODICE
        dict["descrizione"] = row.DESCRIZIONE
        dict["importo_base"] = to_float(row.IMPORTOsBASE) # qui converto in float
        dict["riferimento"] = to_float(row.RIFERIMENTO)
        dict["trattenute"] = to_float(row.TRATTENUTE)
        dict["competenze"] = to_float(row.COMPETENZE)
        busta_dict["voci_variabili"].append(dict)




def clean_string(s: str, campo=False) -> str:

    #s = s.replace("(", " ").replace(")", " ")           # 1. Sostituire parentesi tonde con spazi
    s = re.sub(r'(\d,\d+)\s+(ORE|GG)', r'\1_\2', s)     # 2. Attaccare "ORE" e "GG" al numero precedente con "_"
    s = re.sub(r'(\d,\d+)\s+%', r'\1_%', s)             # 3. Attaccare "%" al numero precedente con "_"

    if not campo:               # Questo codice è per allineare le linee senza codice a quelle con codice
        spazi_iniziali = len(re.match(r'^\s*', s).group())
        spazi_finali = len(re.search(r'\s*$', s).group())
        diff = max(0, 8 - spazi_iniziali)                       # Calcola differenza con 8 spazi    
        pattern_codice = re.compile(r"^([A-Za-z0-9]{6})\s")

        match = pattern_codice.match(s)
        if not match:
            if diff > 0 and spazi_finali >= diff:               # Se ci sono abbastanza spazi finali, rimuovi 'diff' da destra
                s = s[:-diff]

        # ATTENZIONE: questo passo è importante per la soluzione 2, va rimosso se viene usata quella
        s = re.sub(r'^\s+(?=[A-Za-z])', '', s)              # .4 Rimuovere spazi iniziali se la riga inizia con lettere

    return s

def clean_list(lista, campi=False):
    lista_pulita = []
    for i in lista:
        riga = clean_string(i, campi)
        lista_pulita.append(riga)
    return lista_pulita

def extract_code_descriptions(lista):
    """
    Estrae CODICE (6 caratteri alfanumerici) e DESCRIZIONE dalle righe di testo.
    Ritorna un DataFrame con due colonne: CODICE, DESCRIZIONE.
    """
    pattern_codice = re.compile(r"^([A-Za-z0-9]{6})\s")
    pattern_descrizione = re.compile(r"^(.*?)(?=\s\d[\d]*[.,_])")

    records = []

    for riga in lista:
        codice = None
        descrizione = None

        # --- 1. Estrazione codice ---
        match = pattern_codice.match(riga)
        if match:
            codice = match.group(1)
            stringa_rimanente = riga[match.end():]
        else:
            stringa_rimanente = riga

        # --- 2. Estrazione descrizione ---
        match_descr = pattern_descrizione.match(stringa_rimanente)
        if match_descr:
            descrizione_raw = match_descr.group(1).rstrip()
        else:
            descrizione_raw = stringa_rimanente.strip()

        # Pulizia spazi multipli
        descrizione = re.sub(r"\s+", " ", descrizione_raw).strip() or None

        records.append({
            "CODICE": codice,
            "DESCRIZIONE": descrizione
        })

    return pd.DataFrame(records)

def extract_values(lista_info_campi):
    # Trova posizione di "IMPORTOsBASE" nella prima riga
    start = lista_info_campi[0].find("IMPORTOsBASE")
    if start == -1:
        raise ValueError("La stringa 'IMPORTOsBASE' non è stata trovata nell'intestazione.")

    # Intestazione (tagliata dalla colonna di interesse)
    header = lista_info_campi[0][start:]

    # Estrazione colonne dall’intestazione
    colonne = [(m.group(0), m.start(), m.end()) for m in re.finditer(r"\S+", header)]
    colonne[-1] = (colonne[-1][0], colonne[-1][1], len(header))  # estendi ultima colonna

    # val_re = re.compile(r"[0-9\._A-Za-z]+,[0-9\._A-Za-z]+")

    #val_re = re.compile(r"[\w\.%]+,[\w\.%]+")    ORIGINALE
    val_re = re.compile(r"\(?[\w\.%\-]+,[\w\.%\-]+\)?")


    tabella = []
    for riga in lista_info_campi[1:]:

        # Caso: contiene "Residuo" o "Voce Tariffa"
        if "Residuo" in riga or "Voce Tariffa" in riga:
            row = gestisci_riga_speciale(riga)
            tabella.append(row)
            continue

        # Caso normale → si lavora sul taglio
        riga_tagliata = riga[start:]

        nuova = "".join(
            testo if "," in testo else " " * len(testo)
            for testo in re.findall(r"\S+|\s+", riga_tagliata)
        )

        row = {nome: None for nome, _, _ in colonne}
        for m in val_re.finditer(nuova):
            v_start, v_end = m.start(), m.end()
            value = m.group(0)

            # Trova colonna con maggiore overlap
            best_col, best_overlap = None, 0
            for nome, c_start, c_end in colonne:
                overlap = max(0, min(v_end, c_end) - max(v_start, c_start))
                if overlap > best_overlap:
                    best_overlap, best_col = overlap, nome

            if best_col:
                row[best_col] = value

        tabella.append(row)

    return pd.DataFrame(tabella)


def gestisci_riga_speciale(riga: str):
    """
    Elabora una riga speciale ("Residuo" o "Voce Tariffa")
    e ritorna un dizionario compatibile con extract_values,
    con le colonne valorizzate.
    """
    row = {
        "IMPORTOsBASE": None,
        "RIFERIMENTO": None,
        "TRATTENUTE": None,
        "COMPETENZE": None,
    }

    #num_pattern = re.compile(r"\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?")   ORIGINALE
    num_pattern = re.compile(r"\(?\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?\)?")

    # --- Caso 1: Residuo ---
    if "Residuo" in riga:
        # prendi solo la parte di riga successiva a "Residuo"
        idx = riga.find("Residuo") + len("Residuo")
        parte = riga[idx:]  # parte della riga dopo "Residuo"

        matches = num_pattern.findall(parte)
        norm = [m.replace("_", "").replace(",", ".") for m in matches]

        if len(norm) > 0:
            row["RIFERIMENTO"] = norm[0]
        if len(norm) > 1:
            row["TRATTENUTE"] = norm[1]

    # --- Caso 2: Voce Tariffa ---
    elif "Voce Tariffa" in riga:

        before, after = riga.split("Voce Tariffa", 1)
        before = before.strip()
        after = after.strip()

        # Valore prima di "Voce Tariffa"
        matches_before = num_pattern.findall(before)
        if matches_before:
            row["IMPORTOsBASE"] = matches_before[-1].replace("_", "").replace(",", ".")

        # Riferimento
        ref_match = re.match(r"(\d+)\s*(.*)", after)
        if ref_match:
            codice_num = ref_match.group(1)
            after = ref_match.group(2).strip()
            row["RIFERIMENTO"] = f"Voce Tariffa {codice_num}"
        else:
            row["RIFERIMENTO"] = "Voce Tariffa"

        # Valori numerici dopo "Voce Tariffa"
        matches_after = num_pattern.findall(after)
        norm_after = [m.replace("_", "").replace(",", ".") for m in matches_after]

        if len(norm_after) > 0:
            row["TRATTENUTE"] = norm_after[0]
        if len(norm_after) > 1:
            row["COMPETENZE"] = norm_after[1]

    return row
