"""contiene le funzioni che fanno l'estrazione con pymupdf.
estrae le voci relativi a: PROGRESSIVI, T.F.R, RATEI. ,ogni voce va messa in una lista.
estrae tutte queste informazioni solo nell'ultima pagina della busta paga  """

import fitz  
import re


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



def regex_to_text(pattern: str) -> str:
    """
    Converte un pattern regex in una forma testuale letterale,
    rimuovendo ^ e $ e trasformando le escape sequence come \. → .
    """
    # 1. Rimuovi delimitatori di inizio/fine stringa
    text = re.sub(r'^\^', '', pattern)   # rimuove ^ all'inizio
    text = re.sub(r'\$$', '', text)      # rimuove $ alla fine

    # 2. Rimpiazza le sequenze escape comuni
    text = text.replace(r'\.', '.')
    text = text.replace(r'\-', '-')
    text = text.replace(r'\_', '_')
    text = text.replace(r'\\', '\\')

    return text


#funzione che verifica se un valore è un numero(intero o decimale, positivo o negativo)
def is_number(value):
    try:
        float(value)   # se si può convertire in float, è un numero
        return True
    except (ValueError, TypeError):
        return False



def estrazione_testo(path) -> list:
    """
    funzione che estrae tutto il testo contenuto nel documento e lo ritorna in una lista di stringhe .
    riceve come argomento il path del documento
    """
    doc = fitz.open(path)                         # si apre il file
    righe_estratte = []

    page = doc[doc.page_count-1]                  #si va nell'ultima pagina
    text = page.get_text("text")                  # "text" mode: restituisce il testo riga per riga
    for line in text.splitlines():
        if line.strip():                          # esclude righe vuote
          righe_estratte.append(line.strip() )

    doc.close()                                   # si chiude il documento
    return righe_estratte




def estrazione_dati_tfr_o_progressivi(righe_estratte: list, indice_lista:int) -> dict:
    """
    estrae i dati relativi ai alla voce tfr o progressivi. riceve come parametri la lista delle righe e un numero intero corrispondente alla 
    lista degli attributi della voce ( 0 per i progressi, e 1 per i tfr). ritorna una dizionario contenente per ogni attribut 
    della voce il suo valore, o None se non c'è.
    """

    lista_pattern = {"0": [r"^Imp\. INPS$",r"^Imp\. INAIL$",r"^Imp\. IRPEF$",r"^IRPEF pagata$"], #0 per i progressivi
                     "1": [r"^F\.do 31/12$",r"^Rivalutaz\.$",r"^Imp\.rival\.$",r"^Quota anno$",r"^TFR a fondi$"] #1 per i tfr
                     } 
    dati = {}  #dizionario per registrare le voci della sezione 

    #si itera sulle righe estratte
    for pattern in lista_pattern[f"{indice_lista}"]:
        flag = 0 #flag per sapere se c'è stato matching o no
        for i, riga in enumerate(righe_estratte):
            #per ogni riga si cerca a quale pattern corrisponde
            if re.match(pattern, riga.strip()):    # se c'è corrispondenza con uno patttern
                flag = 1        # flag attivato per dire che c'è stato un match con una riga
                valore = righe_estratte[i+1].strip()    # si guarda la riga successiva
                if re.match(r"^[\d.,]+$", valore):      # Se la riga successiva è un valore numerico
                    chiave = riga.strip().replace(" ", "_").lower()
                    dati[chiave] = convert_to_number(value = valore)
                else:                                   # se non è un valore numerico
                    chiave = riga.strip().replace(" ", "_").lower()
                    dati[chiave] = None
        
        if flag == 0 :    #se il pattern che cerchiamo non c'è nel documento(non c'è stato match con nessuna riga), cosa che può succedere
            chiave = regex_to_text(pattern).lower() # trasforma la reggex(pattern) in un formato testuale normale
            dati[chiave] = None

    #ricerca del valore per anticipi        
    if indice_lista == 1 :      #se si è chiesto la voce tfr , di cui fa parte anticipi
        lun = len(righe_estratte)
        if is_number(righe_estratte[lun - 3]) :
            dati["anticipi"] = righe_estratte[lun - 3]
        else:
            dati["anticipi"] = None 

    return dati  


def estrazione_dati_ratei(righe_estratte: list) -> dict:
    """
    estrae i dati relativi ai alla voce ratei . riceve come parametri la lista delle righe ritorna una dizionario contenente 
    per ogni attributo della voce il suo valore, o None se non c'è.
    """
    
    dati = {}  #dizionario per registrare le voci della sezione 

    #nella sezione ratei ogni riga ha tre attributi(residuo AP, Maturato e saldo). non ho preso goduto in considerazione non c'è in nessuno cedolino analizzato
    lista_pattern_ratei =[r"^Ferie$",r"^Perm\.Ex-Fs$",r"^Permessi$"]
    lista_attributi = ["residuo_AP", "Maturato" , "Saldo"]
     
    #si itera sulle righe estratte
    for pattern in lista_pattern_ratei:
        flag = 0   #flag per sapere se c'è stato matching o no
        for i, riga in enumerate(righe_estratte):
            #per ogni riga si cerca a quale pattern corrisponde
            if re.match(pattern, riga.strip()):         # se c'è corrispondenza con uno patttern
                flag = 1                                # flag attivato per dire che c'è stato un match con una riga
                valore_1 = righe_estratte[i+1].strip()    # si guarda la prima riga successiva
                valore_2 = righe_estratte[i+2].strip()    # si guarda la seconda riga successiva
                valore_3 = righe_estratte[i+3].strip()    # si guarda la terza riga successiva

                #per la prima riga successiva
                if re.match(r"^[+-]?\d+(?:[.,]\d+)?$", valore_1):      # Se la prima riga successiva è un valore numerico positivo o neg
                    chiave = riga.strip().replace(" ", "_").replace(".","_").lower()
                    dati[chiave+"."+lista_attributi[0]] = convert_to_number(value = valore_1)
                else:                                   # se non è un valore numerico
                    chiave = riga.strip().replace(" ", "_").replace(".","_").lower()
                    dati[chiave+"."+lista_attributi[0]] = None

                #per la seconda riga successiva
                if re.match(r"^[+-]?\d+(?:[.,]\d+)?$", valore_2):      # Se la prima riga successiva è un valore numerico positivo o neg
                    chiave = riga.strip().replace(" ", "_").replace(".","_").lower()
                    dati[chiave+"."+lista_attributi[1]] = convert_to_number(value = valore_2)
                else:                                   # se non è un valore numerico
                    chiave = riga.strip().replace(" ", "_").replace(".","_").lower()
                    dati[chiave+"."+lista_attributi[1]] = None  

                #per la terza  riga successiva
                if re.match(r"^[+-]?\d+(?:[.,]\d+)?$", valore_3):      # Se la prima riga successiva è un valore numerico positivo o neg
                    chiave = riga.strip().replace(" ", "_").replace(".","_").lower()
                    dati[chiave+"."+lista_attributi[2]] = convert_to_number(value = valore_3)
                else:                                   # se non è un valore numerico
                    chiave = riga.strip().replace(" ", "_").replace(".","_").lower()
                    dati[chiave+"."+lista_attributi[2]] = None  


        if flag == 0:    #se il pattern che cerchiamo non c'è nel documento, cosa che può succedere
            chiave = regex_to_text(pattern).lower() # trasforma la reggex(pattern) in un formato testuale normale
            dati[chiave+"."+lista_attributi[0]] = None
            dati[chiave+"."+lista_attributi[1]] = None
            dati[chiave+"."+lista_attributi[2]] = None

    return dati        



#funzione principale per l'estrazione 
def estrattore_pymupdf(path, busta_dict: dict) -> dict:
    """
   questa funziona rappresenta l'estrattore con pymupdf. estrae tutte le voci che si posso estrare senza problemi con pymupdf.
   riceve come parametro il path del pdf (busta paga), nonchè il dizionario che rappresenta la nostra busta paga estratta.

    """

    #prima si estrae tutto il testo dell'utima pagina del documento( dove si trovano le voci che ci interessano )
    righe_estratte = estrazione_testo(path)

    #aggiungo la sezione al dizionario della busta paga
    busta_dict["progressivi"] = estrazione_dati_tfr_o_progressivi(righe_estratte, indice_lista = 0) 
    busta_dict["tfr"] = estrazione_dati_tfr_o_progressivi(righe_estratte, indice_lista = 1)
    busta_dict["ratei"] = estrazione_dati_ratei(righe_estratte)