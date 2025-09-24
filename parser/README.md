# Parser Structure
il parser usa due estrattori diversi: pymupdf e pdfplumber.
pymupdf viene usato per estrare in  maniera semplice e pulitita la parte della busta paga relativa ai progressi,T.F.R e ratei
mentre pdfplumber viene usato per estrare tutto il resto.

la strategia usata per l'estrazione è la seguente: 
con pymupdf , facciamo l'estrazione della pagina dove si trova le informazioni che ci servono (ultima pagina ).

con pdfplumber , la strategia è diversa: usiamo una funzionalita avanza di questa libreria che ci permette di suddividere il documento in blocchi (bbox) o zone specifiche per fare un'estrazione mirata.
per questo  usiamo delle coordinate(x0,top,x1,bottom) per delimitare porzioni del documento ,poi facciamo l'estrazione su questa porsione . abbiamo quindi suddiviso il documento in tanti porzioni quante ci servivano per il progetto.
viene riportato qui sotto le coordinate delle diversi zone(bbox) del documento:

BBOXES = {
    #==================pagina 1================================
    "azienda": (29, 20, 420, 115), #pagina 1
    "info aggiuntive": (29, 120, 580, 270), #pagina 1
    "periodo riferimento": (29, 270, 580, 300), #pagina 1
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
    "netto_al_mese": (420, 697, 580, 755), #pagina 2
    "inps": (24, 181, 103, 200)  , #pagina 2, tutta la sezione inps
    "inps_settimane": (24, 181, 52, 200), #pagina 2
    "inps_giorni": (51, 181, 77, 200), #pagina 2
    "inps_ore":(76, 181, 103, 200), #pagina 2
    "minimale": (102, 181, 136, 200), #pagina 2 , tutta la sezione 
    "minimale_giorni": (101, 181, 121, 200), #pagina 2
    "minimale_ore": (120, 181, 135, 200), #pagina 2
    "lavorato": (133, 181, 265, 200), #pagna 2 , tutta la sezione
    "lavorato_giorni": (134, 181, 167, 200), #pagina 2
    "lavorato_ore_ordinarie": (166, 181, 219, 200), #pagina 2
    "lavorato_ore_straordinarie": (218, 181, 264, 200), #pagina 2

    "conguaglio": (26, 610, 580, 645), #pagina 2 , fatto con pymupdf
    "progressivi": (26, 647, 580, 670), #pagina 2 ,fatto con pymupdf
    "tfr": (26, 671, 580, 695) , #pagina 2 , fatto con pymupdf
    "ratei": (26, 697, 420, 755), #pagina 2, fatto con pymupdf

    "elementi_retributivi": (72, 202, 580, 275), #pagina 2
    "elementi_retributivi_colonna_1": (72, 202, 155, 275), #pagina 2
    "elementi_retributivi_colonna_2":(153, 202, 239, 275), #pagina 2
    "elementi_retributivi_colonna_3":(237, 202, 323, 275), #pagina 2
    "elementi_retributivi_colonna_4":(322, 202, 405, 275), #pagina 2
    "elementi_retributivi_colonna_5":(406, 202, 492, 275), #pagina 2
    "elementi_retributivi_colonna_6":(490, 202, 575, 275), #pagina 2
    "voci_variabile": (30, 272, 590, 600), #pagina 2
    

}