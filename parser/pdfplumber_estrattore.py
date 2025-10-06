import pdfplumber
import re

"""contiene le funzioni che fanno l'estrazione con pdf plumber
tutte le voci dall'inizio (azienda) fino  alle voci variabili.
estrae i dati nella prima pagina, seconda pagina e nell'ultima pagina solo la sezzione netto al mese.
dalla terza pagina in poi, l'estrazione si fara solo su una porzione del documento corrispondente all'estenzione delle voci variabili,
prendo come riferimento la struttura della  busta paga numero 6 che ha piu di 2 pagine .

ho deciso di suddividere la busta paghe nelle sezioni seguente:
-> azienda
-> dipendente
-> elementi della retribuzione
->inps
->minimale
->lavorato
->voci variabili
->giorni e ore lavorate
tutte le sezioni sopra elencate avranno come valore una lista di argomenti

il resto dei dati della busta paga verranno registrate come classici dato di un dizionario , ovvero: "chiave ": "valore"
"""

#zone del pdf dove andremmo a estrare infomazioni. ogni bbox corrisponde ad una zona del pdf tagliata per rendere l'estrazione piu precisa
BBOXES = {
    #==================pagina 1================================
    "azienda": (29, 20, 420, 115), #pagina 1
    "informazioni_aggiuntive": (29, 120, 580, 270), #pagina 1
    "periodo_di_riferimento": (29, 270, 580, 300), #pagina 1

    #______________sezione giorni lavorati_____________________
    "giorni_lavorati": (28, 295, 580, 720), #pagina 1

    
    "ore_totali": (28, 728, 580, 825),  #pagina 1
    #=================pagina 2=================================
    "codice_azienda":(24, 23, 430, 45), #pagina 2
    "indirizzo": (24, 47, 430, 72), #pagina 2
    "cod_fiscale": (24, 73, 270, 92),  #pagina 2
    "filiale/dipendenza":(252, 73, 430, 92), #pagina 2
    "centro_di_costo":(24, 97, 430, 130), #pagina 2
    "periodo_di_retribuzione":(410, 93, 580, 130), #pagina 2
    "codice_dipendente": (24, 131, 80, 155), #pagina 2
    "cognome_e_nome": (90, 131, 445, 155), #pagina 2
    "codice_fiscale" : (445, 131, 550, 155), #pagina 2
    "matricola": (547, 131, 590, 155), #pagina 2
    #"info_contratto":(24, 156, 580, 180), #pagina 2
    "data_di_nascita":(24, 156, 75, 180), #pagina 2
    "data_assunzione": (70, 156, 120, 180), #pagina 2
    "data_cessazione": (118, 156, 165, 180), #pagina 2
    "ope/imp": (165, 156, 350, 180), #pagina 2
    "qta_partime": (348, 156, 445, 180), #pagina 2
    "giorni_detrazioni": (260, 181, 290, 200), #pagina 2 
    "prossimo_scatto": (38, 254, 75, 270), #pagina 2

    #__________________sezione netto al mese_______________________
    "netto_al_mese": (420, 697, 580, 755), # ultima pagina del documento

    #__________________sezione inps________________________________
    "inps": (24, 181, 103, 200)  , #pagina 2, tutta la sezione inps
    "inps_settimane": (24, 181, 52, 200), #pagina 2
    "inps_giorni": (51, 181, 77, 200), #pagina 2
    "inps_ore":(76, 181, 103, 200), #pagina 2

    #_________________sezione minimale____________________________ 
    "minimale": (102, 181, 136, 200), #pagina 2 , tutta la sezione 
    "minimale_giorni": (101, 181, 121, 200), #pagina 2
    "minimale_ore": (120, 181, 135, 200), #pagina 2

    #________________sezione lavorato_____________________________
    "lavorato": (133, 181, 265, 200), #pagna 2 , tutta la sezione
    "lavorato_giorni": (134, 181, 167, 200), #pagina 2
    "lavorato_ore_ordinarie": (166, 181, 219, 200), #pagina 2
    "lavorato_ore_straordinarie": (218, 181, 264, 200), #pagina 2

    "conguaglio": (26, 610, 580, 645), #pagina 2 , fatto con pymupdf
    "progressivi": (26, 647, 580, 670), #pagina 2 ,fatto con pymupdf
    "tfr": (26, 671, 580, 695) , #pagina 2 , fatto con pymupdf
    "ratei": (26, 697, 420, 755), #pagina 2, fatto con pymupdf

    #________________ sezione elementi della retribuzione_______________
    "elementi_retributivi": (72, 202, 580, 275), #pagina 2
    "elementi_retributivi_colonna_1": (72, 202, 155, 275), #pagina 2
    "elementi_retributivi_colonna_2":(153, 202, 239, 275), #pagina 2
    "elementi_retributivi_colonna_3":(237, 202, 323, 275), #pagina 2
    "elementi_retributivi_colonna_4":(322, 202, 405, 275), #pagina 2
    "elementi_retributivi_colonna_5":(406, 202, 492, 275), #pagina 2
    "elementi_retributivi_colonna_6":(490, 202, 575, 275), #pagina 2

    #__________________ sezione voci variabili ______________________________
    "voci_variabile": (30, 272, 590, 600), #pagina 2 fino all'ultima pagina
}


def convert_to_number(value: str) -> float:
    """funzione che converte un stringa nel suo corrispondente valore numerico.
    esempio: "1.679,00€" ==> "1679.00
    """
    # Rimuove spazi e simboli di valuta
    clean_value = value.replace("€", "").strip()
    
    # Rimuove il separatore delle migliaia
    clean_value = clean_value.replace(".", "")
    
    # Sostituisce la virgola con il punto (per Python i decimali si scrivono con il ".")
    clean_value = clean_value.replace(",", ".")
    
    # Converte in float
    return float(clean_value)

    """Esempio
    valore = "1.679,00€"
    numero = convert_to_number(valore)
    print(numero)   # 👉 1679.0 """



#funzione che estrae i dati nella sezione azienda
def funzione_est_dati_azienda(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {}
    page = pdf.pages[0]   # si va nella prima pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'):
        lista_info.append(line)  # la lista avra questa struttura: [nome_sezione,nome_azienda, via_dell_azienda ,cap_e_regione]
    #visto che conosciamo il contenuto della lista, aggiungiamo le informazioni
    dati["nome_azienda"] = lista_info[1]
    dati["indirizzo_azienda"] = lista_info[2]+", "+lista_info[3]
    return dati


#funzione che estrae dati nella sezione info aggiungive
def funzione_est_info_agg(bbox,pdf) -> dict: 
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {}   
    page = pdf.pages[0]   # si va nella prima pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'):
        lista_info.append(line) # la lista avra questa struttura: [titoli,codice,nome+cognome,via_indirizzo,cap_e_regione]
    dati["nome_e_cognome_dipendente"]   = lista_info[2]
    dati["indirizzo_dipendente"] = lista_info[3]+", "+lista_info[4]
    return dati


#funzione che estrae dati nella sezione periodo di riferimento
def funzione_est_periodo_rif(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {}
    page = pdf.pages[0]   # si va nella prima pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  # la lista avra questa struttura: [titoli,periodo+codice fisc +pat inail +tipo lavoro]

    pattern = re.compile(r"^([A-Za-z]+ \d{4})\s+([A-Z0-9]{16})\s+(\d+/\d+)\s+(.+)$") #pattern per l'estrazione dei dati secondo l formato 
    match = pattern.match(lista_info[1].strip())
    dati["periodo_riferimento"] = match.group(1) or None
    #dati["codice_fiscale"]= match.group(2) or None
    #dati["pat_inail"]= match.group(3) or None
    dati["tipo_lavoro"]= match.group(4) or None 
    return dati


#funzione che estrae dati nella sezione ore lavorate
def funzione_giorni_ore_lavorate(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    
    giorni_settimana = {
        "DO":"domenica",
        "LU":"lunedi",
        "MA":"martedi",
        "ME":"mercoledi",
        "GI":"giovedi",
        "VE":"venerdi",
        "SA":"sabato"
    }

    dati = {}
    page = pdf.pages[0]   # si va nella prima pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line) # la lista avra questa struttura : [titoli1,titoli2,giorno1,giorno2,.....]
    #pulisco la lista per ottenere solo giorni e ore lavorate
    lista_info = lista_info[2:]  # si prende dall'indice 3 in poi 

    #pattern dei giorni e ore lavorate es: MA 3 6,30 ==>martedi 3 lavorato 6 ore e 30
    pattern = r"([A-Z]{2})\s+(\d{1,2})\s+(\d+,\d{2})" 
    lista_ore_lavorate = []  # conterra delle tuple (giorno,ore_lavorate)
    for i in lista_info:
        match = re.search(pattern, i) # per ogni elemento della lista , vedo se a la stessa struttura MA 3 6,30
        if match:  #se corrisponde ritrovo il giorno e le ore e lo aggiungo alla lista
            giorno = match.group(1)
            data = match.group(2)
            ore = match.group(3)
            ore = convert_to_number(value = ore)
            giorno = giorni_settimana[giorno]+" "+data
            lista_ore_lavorate.append((giorno,ore))
        else:  #se non corrisponde , allora significa che c'è solo il senza ore(non si è lavorato quel giorno)
           match = re.match(r"^([A-Za-z]{2})\s*(\d+)", i)
           lettere = match.group(1)  # "DO"
           numero = match.group(2)   # "1"
           lista_ore_lavorate.append(((giorni_settimana[lettere]+" "+numero),0))    
    dati["lista_gorni_ore_lavorate"] =  lista_ore_lavorate  
    return dati   

    
def funzione_ore_ordinarie(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[0]   # si va nella prima pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  # la lista avra questa struttura : [titoli,ore_ordinarie ###,##hm]
    
    #pattern per catturare solo il numero di ore
    pattern = r"(\d+,\d+)(?=hm)"    
    match = re.search(pattern, lista_info[1])
    if match:
        dati["ore_ordinarie"] =  convert_to_number(value = match.group(1)) #match.group(1) 
    else:
       dati["ore_ordinarie"] = None     
    return dati

#funzione per estrare info nella sezione  codice azienda . nella pagina 2
def funzione_est_cod_azienda(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line) #la lista avra questa struttura:["titolo1 titolo2","codice_az ragione_soc"]
    lista_info = lista_info[1].split(" ")   #la lista avra questa struttura:  ['codice_az', 'G.', 'MARIANI', 'SRL']
    dati["codice_azienda"]= lista_info[0]
    dati["ragione_sociale"] = lista_info[1]+" "+lista_info[2]+" "+lista_info[3]
    return  dati

#funzione per estrare le info nella sezione indirizzo , nella pagina 2 del documento
def funzione_est_indirizzo(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line) # struttura lista : ['Indirizzo', 'VIA xxx xxx x', 'cap+ provincia ']
    dati["indirizzo"] = lista_info[1]+" , "+lista_info[2]
    return dati



#funzione per estrare le info nella sezione  codice fiscale , nella pagina 2
def funzione_est_cod_fisc_azienda(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line) #struttura lista : ['CodicesFiscale PosizionesInps P.A.T.sInail', 'num_cod_fis num_pos_insp num_pat_inail']
    lista_info = lista_info[1].split(" ")   
    dati["codice_fiscale_azienda"] = lista_info[0]
    dati["posizione_inps"] = lista_info[1]
    dati["p.a.t. inail"] = lista_info[2] 
    return dati

#funzione per estrare le info relative a filliale/dipendenza ,nella pagina 2 
def funzione_est_filiale_dipendenza(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  # struttura lista: ['Filiale/Dipendenza#codice', 'città']
    pattern = re.compile(r"(\d+)$") #pattern per ottenere il codice filliale
    match = pattern.search(lista_info[0])
    if match:
        dati["filiale"] = match.group(1) +" , "+lista_info[1]
    else:
       dati["filiale"] = None
    return dati   


#funzione per estrare le info relative a centro di costo, nella pagina 2 
def funzione_est_centro_costo(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {}
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line) # struttura lista: ['Centro di costo : valore ', 'TipoCosto : valore', 'Ragg. APP : valore']
    pattern = re.compile(r":\s*(.+)$") #pattern per estrare il testo dopo i due punti
    
    match_1 = pattern.search(lista_info[0])
    match_2 = pattern.search(lista_info[1])
    match_3 = pattern.search(lista_info[2])
    dati["centro_di_costo"] = match_1.group(1) if match_1 else None
    dati["tipo_costo"] = match_2.group(1) if match_2 else None
    dati["ragg.app"] = match_3.group(1) if match_3 else None
    return dati
    

#funzione per estrare le info relative al periodo di retribuzione, nella seconda pagina 
def funzione_est_periodo_retrib(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line) #struttura lista: ['PERIODOsDIsRETRIBUZIONE', 'data ', 'Variabili di data']
    dati["periodo_di_retribuzione"] = lista_info[1]
    pattern = re.compile(r"(\d{2}/\d{4})") # pattern per ottenere la data dopo variabili
    match = pattern.search(lista_info[2])
    dati["variabi_di"] = match.group(1) if match else None
    return dati

#funzione per estrare le info relative al codice dipendente, nella seconda pagina 
def funzione_est_codice_dip(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line) #struttura lista : [' Codicesdipendente', ' ######']
    dati["codice_dipendente"] = lista_info[1]  
    return dati 

#funzione per estrare le info relative al nome e cognome, nella seconda pagina 
def funzione_est_cognome_nome(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  #struttura lista : ['COGNOMEsEsNOME', 'xxxxx xxxx']
    #print(lista_info)     
    dati["cognome_e_nome_2"] = lista_info[1] 
    return dati


#funzione per estrare le info relative al codice fiscale, nella seconda pagina 
def funzione_est_codice_fiscale(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  #struttura lista : ['CodicesFiscale s', 'xxxxxxxxxx']
    #print(lista_info)     
    dati["codice_fiscale_dipendente"] = lista_info[1] 
    return dati



#funzione per estrare le info relative alla matricola, nella seconda pagina 
def funzione_estr_matricola(bbox,pdf) -> dict: 
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {}  
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  #struttura lista : ['sMatricola', 'xxxxxxxxxx'] oppure ['sMatricola'] , se non c'è il dato
    #print(lista_info) 
    if len(lista_info) ==2:    
        dati["matricola"] = lista_info[1]
    else:   # dato non presente
        dati["matricola"] = None   
    return dati     


#funzione per estrare le info relative alla data di nascita, nella seconda pagina 
def funzione_est_data_nascita(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {}
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  #struttura lista : ['DatasdisNascita', 'xxxxxxxxxx']
    #print(lista_info)
    if len(lista_info) ==2:    
        dati["data_di_nascita"] = lista_info[1]
    else:   # dato non presente
        dati["data_di_nascita"] = None 
    return dati    

#funzione per estrare le info relative alla data di assunzione, nella seconda pagina
def funzione_data_assunzione(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  #struttura lista : ['DatasAssunzione', 'xxxxxxxxxx']
    #print(lista_info)
    if len(lista_info) ==2:    
        dati["data_di_assunzione"] = lista_info[1]
    else:   # dato  non presente
        dati["data_di_assunzione"] = None
    return dati    

#funzione per estrare le info relative alla data di cessazione, nella seconda pagina
def funzione_estr_data_cessazione(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  #struttura lista : ['DatasAssunzione', 'xxxxxxxxxx']
    #print(lista_info)
    if len(lista_info) ==2:    
        dati["data_cessazione"] = lista_info[1]
    else:   # dato  non presente
        dati["data_cessazione"] = None
    return dati    

#funzione per estrare le info relative a ope/imp e livello , nella seconda pagina
def funzione_estr_ope_o_imp(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  #struttura lista : ['OPE xxx(ore) livello xx'] oppure ['imp xxx(valore) livello xx']
    #print(lista_info)
    pattern = pattern = re.compile(r"^([A-Za-z]+)\s*(\d*)\s+(.+)$")  # pattern per catturare le parti della stringa 
    match = pattern.search(lista_info[0])
    if match:
      tipo = match.group(1)   # OPE / IMP / ...
      valore = match.group(2)  # valore OPE / IMP /...
      livello = match.group(3) # Livello 2 / .....
      dati[f"{tipo}"] = valore  or None 
      dati["tipo_livello"] = livello 
    return dati  


#funzione per estrare le info relative a ope/imp e livello , nella seconda pagina
def funzione_estr_qta_partime(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)  #struttura lista : ['Part Time xx.xx%']
    #print(lista_info)
    if len(lista_info) == 1:  
        pattern = re.compile(r"^(.+?)\s+([\d.,]+%)$")  
        match = pattern.match(lista_info[0])
        dati["percentuale_part_time"] =  float(match.group(2).replace("%",""))

    else:   # dato  non presente
        dati["percentuale_part_time"] = None
    return dati    


#funzione per estrare le info relative a inps  , nella seconda pagina
def funzione_estr_giorni_detrazioni(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    # print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   # struttura lista : ['Giorni', 'Detrazioni', '31'] o ['Giorni', 'Detrazioni'] se non c'è l'ultimo valore
    if len(lista_info) == 3:
        dati["giorni_detrazioni"] = convert_to_number(value = lista_info[2])#lista_info[2]
    else:
        dati["giorni_detrazioni"] = None
    return dati  

#funzione per estrare le info relative al prossimo scatto  , nella seconda pagina     
def funzione_estr_prossimo_scatto(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   # struttura lista : ['PROSSIMOSCATTO', '7-2027'] oppure ['PROSSIMOSCATTO'] se il valore non c'è
    #print(lista_info)    
    if len(lista_info) == 2:
        dati["prossimo_scatto"] = lista_info[1]
    else:
        dati["prossimo_scatto"] = None   
    return dati    


#funzione per estrare le info relative al netto al mese   , nell'ultima pagina    
def funzione_estr_netto_mese(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    num_pagine = len(pdf.pages)
    page = pdf.pages[num_pagine - 1]   # si va nell'ultima pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line) #struttura lista : ['TOTALEsCOMPETENZE xxx', 'TOTALEsTRATTENUTE xxx', 'ARROTONDAMENTO xxx', 'NETTOsDELsMESE', 'xxx'] oppure ['TOTALEsCOMPETENZE xxx', 'TOTALEsTRATTENUTE xxx', 'ARROTONDAMENTO xxx', 'NETTOsDELsMESE']
    #print(lista_info)
    if len(lista_info) == 5:
        dati["netto_al_mese"] = convert_to_number(value = lista_info[4])#lista_info[4]
    else:
       dati["netto_al_mese"] = None

    pattern = re.compile(r"^(.+?)\s*([\d.,]+)?$")
    match_0 = pattern.search(lista_info[0])
    match_1 = pattern.search(lista_info[1])
    match_2 = pattern.search(lista_info[2])
    dati["totale_competenze"] = convert_to_number(value =match_0.group(2)) if match_0 else None
    dati["totale_trattenute"] = convert_to_number(value = match_1.group(2)) if match_1 else None
    dati["arrotondamento"] = match_2.group(2) if match_2 else None
    if dati["arrotondamento"] != None:
        dati["arrotondamento"] = float(dati["arrotondamento"].replace(",","."))

    return dati


#funzione per estrare le info relative all'inps, settimane , nella seconda pagina 
def funzione_estr_dati_inps_settimane(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['Settimane', '#'] oppure ['Settimane'] se il dato non c'è
    #print(lista_info)
    if len(lista_info) == 2:
        dati["inps_settimane"] =  convert_to_number(value = lista_info[1]) #lista_info[1]
    else:
        dati["inps_settimane"] = None   
    return dati    


#funzione per estrare le info relative all'inps,giorni , nella seconda pagina 
def funzione_estr_dati_inps_giorni(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['INPS', 'Giorni', '##'] oppure ['INPS', 'Giorni'] se il dato non c'è
    #print(lista_info)
    if len(lista_info) == 3:
        dati["inps_giorni"] = convert_to_number(value = lista_info[2])#lista_info[2]
    else:
        dati["inps_giorni"] = None        
    return dati    


#funzione per estrare le info relative all'inps,ore , nella seconda pagina 
def funzione_estr_dati_inps_ore(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['Ore', '#'] oppure ['Ore']se il dato non c'è
    #print(lista_info)
    if len(lista_info) == 2:
        dati["inps_ore"] = convert_to_number(value = lista_info[1])#lista_info[1]
    else:
        dati["inps_ore"] = None         
    return dati    

#funzione per estrare le info relative al minimale, giorni , nella seconda pagina 
def funzione_estr_dati_minimale_giorni(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['MINIM', 'Giorni', '#'] oppure ['MINIM', 'Giorni']se il dato non c'è
    #print(lista_info)
    if len(lista_info) == 3:
        dati["minimale_giorni"] = convert_to_number(value = lista_info[2])#lista_info[2]
    else:
        dati["minimale_giorni"] = None     
    return dati   


#funzione per estrare le info relative al minimale, ore , nella seconda pagina 
def funzione_estr_dati_minimale_ore(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['MALE', 'Ore', '#'] oppure ['MALE', 'Ore']se il dato non c'è
    #print(lista_info)
    if len(lista_info) == 3:
        dati["minimale_ore"] = convert_to_number(value = lista_info[2])#lista_info[2]
    else:
        dati["minimale_ore"] = None    
    return dati            


#funzione per estrare le info relative a lavorato, giorni , nella seconda pagina 
def funzione_estr_dati_lavorato_giorni(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['Giorni', '#'] oppure ['Giorni'] se il dato non c'è
    #print(lista_info)
    if len(lista_info) == 2:
        dati["lavorato_giorni"] = convert_to_number(value = lista_info[1])#lista_info[1]
    else:
        dati["lavorato_giorni"] = None        
    return dati     


#funzione per estrare le info relative a lavorato, ore ordinarie , nella seconda pagina 
def funzione_estr_dati_lavorato_ore_ordinarie(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['LAVORATO', 'Oreordinarie', '###'] oppure ['LAVORATO', 'Oreordinarie'] se il dato non c'è
    #print(lista_info)
    if len(lista_info) == 3:
        dati["lavorato_ore_ordinarie"] = convert_to_number(value = lista_info[2])#lista_info[2]
    else:
        dati["lavorato_ore_ordinarie"] = None        
    return dati    


#funzione per estrare le info relative a lavorato, ore straordinarie , nella seconda pagina 
def funzione_estr_dati_lavorato_ore_straordinarie(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['Orestraordinarie', '##'] oppure ['Orestraordinarie'] se il dato non c'è
    #print(lista_info)
    if len(lista_info) == 2:
        dati["lavorato_ore_straordinarie"] = convert_to_number(value = lista_info[1])#lista_info[1]
    else:
        dati["lavorato_ore_straordinarie"] = None       
    return dati      


#funzione che estrae info relative ad ogni colonnna della sezione elementi retributivi, nella seconda pagina
def funzione_estr_elementi_retributivi_per_colonna(bbox,pdf) -> dict:
    """riceve come parametri: le coordinate della zona dove andare a fare l'estrazione(bbox), il pdf aperto con pdfplumber(pdf)"""
    dati = {} 
    page = pdf.pages[1]   # si va nella seconda  pagina del documento
    crop = page.crop(bbox) #si taglia la pagina e si conserva solo la sezione che ci interessa
    text = crop.extract_text(layout=False, keep_blank_chars=False)  # si estrae il testo
    #print(text)
    # si mette le righe estratte in una lista
    lista_info = []
    for line in text.split('\n'): 
        lista_info.append(line)   #struttur lista : ['nome_voce', '#####','nome_voce','#####',....]. dopo il nome della voce, l eleemnto successivo 
                                 #è il suo valore corrispondente .
    #print(lista_info)
    if lista_info:
        for i in range(0, len(lista_info) - 1, 2):
            chiave = lista_info[i].lower().replace(" ","_")
            #dati[f"{lista_info[i].lower().replace(" ","_")}"] = lista_info[i+1]
            dati[chiave] = convert_to_number(value = lista_info[i+1])#lista_info[i+1]
    return dati    


#funzione princilae per l'estrazione
def estrattore_pdfplumber(path, busta_dict: dict) -> dict:
    """
   questa funziona rappresenta l'estrattore con pdfplumber.
   riceve come parametro il path del pdf (busta paga), nonchè il dizionario che rappresenta la nostra busta paga estratta.
   l'estrazione si fa con raggrupando i dat per sezione come definito prima.

    """
    with pdfplumber.open(path) as pdf:

          "______________sezione azienda ________________________________________"
          busta_dict["informazioni_azienda"] = {}
        
          busta_dict["informazioni_azienda"].update(funzione_est_dati_azienda(BBOXES["azienda"], pdf))
          busta_dict["informazioni_azienda"].update(funzione_est_cod_azienda(BBOXES["codice_azienda"], pdf))
          # busta_dict["informazioni_azienda"].update(funzione_est_indirizzo(BBOXES["indirizzo"], pdf))  #per non ripeter il nome dell'azienda
          busta_dict["informazioni_azienda"].update(funzione_est_cod_fisc_azienda(BBOXES["cod_fiscale"], pdf))
          busta_dict["informazioni_azienda"].update(funzione_est_filiale_dipendenza(BBOXES["filiale/dipendenza"], pdf))
        

          "__________________sezione info aggiuntive/personale____________________"
          busta_dict["informazioni_dipendente"] = {}
          busta_dict["informazioni_dipendente"].update(funzione_est_info_agg(BBOXES["informazioni_aggiuntive"], pdf))
          busta_dict["informazioni_dipendente"].update(funzione_est_codice_dip(BBOXES["codice_dipendente"], pdf))
            # busta_dict["informazioni_dipendente"].update(funzione_est_cognome_nome(BBOXES["cognome_e_nome"], pdf))# per non ripetere le info del dipendente
          busta_dict["informazioni_dipendente"].update(funzione_est_codice_fiscale(BBOXES["codice_fiscale"], pdf))
          busta_dict["informazioni_dipendente"].update(funzione_estr_matricola(BBOXES["matricola"], pdf))
          busta_dict["informazioni_dipendente"].update(funzione_est_data_nascita(BBOXES["data_di_nascita"], pdf))


          "_________________sezione elementi della retribuzione____________________"
          busta_dict["elementi_della_retribuzione"] = {}
          busta_dict["elementi_della_retribuzione"].update(funzione_estr_elementi_retributivi_per_colonna(BBOXES["elementi_retributivi_colonna_1"], pdf))
          busta_dict["elementi_della_retribuzione"].update(funzione_estr_elementi_retributivi_per_colonna(BBOXES["elementi_retributivi_colonna_2"], pdf))
          busta_dict["elementi_della_retribuzione"].update(funzione_estr_elementi_retributivi_per_colonna(BBOXES["elementi_retributivi_colonna_3"], pdf))
          busta_dict["elementi_della_retribuzione"].update(funzione_estr_elementi_retributivi_per_colonna(BBOXES["elementi_retributivi_colonna_4"], pdf))
          busta_dict["elementi_della_retribuzione"].update(funzione_estr_elementi_retributivi_per_colonna(BBOXES["elementi_retributivi_colonna_5"], pdf))
          busta_dict["elementi_della_retribuzione"].update(funzione_estr_elementi_retributivi_per_colonna(BBOXES["elementi_retributivi_colonna_6"], pdf))


          "___________________sezione inps ______________________________________________________________"
          busta_dict["inps"] = {}
          busta_dict["inps"].update(funzione_estr_dati_inps_settimane(BBOXES["inps_settimane"], pdf))
          busta_dict["inps"].update(funzione_estr_dati_inps_giorni(BBOXES["inps_giorni"], pdf))
          busta_dict["inps"].update(funzione_estr_dati_inps_ore(BBOXES["inps_ore"], pdf))


          "____________________sezione minimale___________________________________________________________"
          busta_dict["minimale"] = {}
          busta_dict["minimale"].update(funzione_estr_dati_minimale_giorni(BBOXES["minimale_giorni"], pdf))
          busta_dict["minimale"].update(funzione_estr_dati_minimale_ore(BBOXES["minimale_ore"], pdf))


          "_____________________sezione lavorato___________________________________________________________"
          busta_dict["lavorato"] = {}
          busta_dict["lavorato"].update(funzione_estr_dati_lavorato_giorni(BBOXES["lavorato_giorni"], pdf))
          busta_dict["lavorato"].update(funzione_estr_dati_lavorato_ore_ordinarie(BBOXES["lavorato_ore_ordinarie"], pdf))
          busta_dict["lavorato"].update(funzione_estr_dati_lavorato_ore_straordinarie(BBOXES["lavorato_ore_straordinarie"], pdf))

          "_____________________ sezione giorni e ore lavorato______________________________________________"
            #busta_dict["giorni_ore_lavorate"] = funzione_giorni_ore_lavorate(BBOXES["giorni_lavorati"],pdf)
          
          busta_dict.update(funzione_giorni_ore_lavorate(BBOXES["giorni_lavorati"],pdf)) # si aggiorna busta_dict con i valori del dizionario ottenuto

            
          "______________________altri dati__________________________________________________________________"
            #con update, aggiorno il dizionario busta_dict con i valori del dizionario ritornato dalla funzione.
          busta_dict.update(funzione_ore_ordinarie(BBOXES["ore_totali"],pdf))
          busta_dict.update(funzione_est_periodo_rif(BBOXES["periodo_di_riferimento"],pdf))
          busta_dict.update(funzione_est_periodo_retrib(BBOXES["periodo_di_retribuzione"],pdf))
          busta_dict.update(funzione_data_assunzione(BBOXES["data_assunzione"],pdf))
          busta_dict.update(funzione_estr_data_cessazione(BBOXES["data_cessazione"],pdf))
          busta_dict.update(funzione_estr_ope_o_imp(BBOXES["ope/imp"],pdf))
          busta_dict.update(funzione_estr_qta_partime(BBOXES["qta_partime"],pdf))
          busta_dict.update(funzione_estr_giorni_detrazioni(BBOXES["giorni_detrazioni"],pdf))
          busta_dict.update(funzione_estr_prossimo_scatto(BBOXES["prossimo_scatto"],pdf))
          busta_dict.update(funzione_estr_netto_mese(BBOXES["netto_al_mese"],pdf))
          busta_dict.update(funzione_est_centro_costo(BBOXES["centro_di_costo"],pdf))
        
