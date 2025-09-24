"""contiene le funzioni che fanno l'estrazione con pdf plumber
tutte le voci dall'inizio (azienda) fino  alle voci variabili.
estrae i dati nella prima pagina, seconda pagina e nell'ultima pagina solo la sezzione netto al mese.
dalla terza pagina in poi, l'estrazione si fara solo su una porzione del documento corrispondente all'estenzione delle voci variabili,
prendo come riferimento la struttura della  busta paga numero 6 che ha piu di 2 pagine .

ho deciso di suddividere la busta paghe nelle sezioni seguente:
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
    "info aggiuntive": (29, 120, 580, 270), #pagina 1
    "periodo riferimento": (29, 270, 580, 300), #pagina 1

    "______________sezione giorni lavorati_____________________"
    "giorni lavorati": (28, 295, 580, 720), #pagina 1

    
    "ore totali": (28, 728, 580, 825),  #pagina 1
    #=================pagina 2=================================
    "codice azienda":(24, 23, 430, 45), #pagina 2
    "indirizzo": (24, 47, 430, 72), #pagina 2
    "cod_fiscale": (24, 73, 270, 92),  #pagina 2
    "filliale/dipendenza":(252, 73, 430, 92), #pagina 2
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

    "__________________sezione netto al mese_______________________"
    "netto_al_mese": (420, 697, 580, 755), # ultima pagina del documento

    "__________________sezione inps________________________________"
    "inps": (24, 181, 103, 200)  , #pagina 2, tutta la sezione inps
    "inps_settimane": (24, 181, 52, 200), #pagina 2
    "inps_giorni": (51, 181, 77, 200), #pagina 2
    "inps_ore":(76, 181, 103, 200), #pagina 2

    "_________________sezione minimale____________________________ "
    "minimale": (102, 181, 136, 200), #pagina 2 , tutta la sezione 
    "minimale_giorni": (101, 181, 121, 200), #pagina 2
    "minimale_ore": (120, 181, 135, 200), #pagina 2

    "________________sezione lavorato_____________________________"
    "lavorato": (133, 181, 265, 200), #pagna 2 , tutta la sezione
    "lavorato_giorni": (134, 181, 167, 200), #pagina 2
    "lavorato_ore_ordinarie": (166, 181, 219, 200), #pagina 2
    "lavorato_ore_straordinarie": (218, 181, 264, 200), #pagina 2

    "conguaglio": (26, 610, 580, 645), #pagina 2 , fatto con pymupdf
    "progressivi": (26, 647, 580, 670), #pagina 2 ,fatto con pymupdf
    "tfr": (26, 671, 580, 695) , #pagina 2 , fatto con pymupdf
    "ratei": (26, 697, 420, 755), #pagina 2, fatto con pymupdf

    "________________ sezione elementi della retribuzione_______________"
    "elementi_retributivi": (72, 202, 580, 275), #pagina 2
    "elementi_retributivi_colonna_1": (72, 202, 155, 275), #pagina 2
    "elementi_retributivi_colonna_2":(153, 202, 239, 275), #pagina 2
    "elementi_retributivi_colonna_3":(237, 202, 323, 275), #pagina 2
    "elementi_retributivi_colonna_4":(322, 202, 405, 275), #pagina 2
    "elementi_retributivi_colonna_5":(406, 202, 492, 275), #pagina 2
    "elementi_retributivi_colonna_6":(490, 202, 575, 275), #pagina 2

    "__________________ sezione voci variabili ______________________________"
    "voci_variabile": (30, 272, 590, 600), #pagina 2
}

