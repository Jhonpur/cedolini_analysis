import re
from PyPDF2 import PdfReader

def estrai_righe(pdf_path):
    reader = PdfReader(pdf_path)
    pagine = []
    
    for page in reader.pages:
        testo = page.extract_text()
        righe = testo.splitlines()
        pagine.append(righe)
    
    return pagine

def parse_tabella(righe):
    dati = []
    for riga in righe:
        # separa le colonne in base a 2+ spazi
        colonne = re.split(r"\s{2,}", riga.strip())
        # se mancano colonne, riempi con None
        while len(colonne) < 3:
            colonne.append(None)
        dati.append(colonne)
    return dati

# esempio
pdf_path = "dataset/cedolini/Azienda 200 dip 06 - mese 01.2025.pdf"
pagine = estrai_righe(pdf_path)

print("Pagina 1 (prime 5 righe):")
for r in parse_tabella(pagine[0])[:5]:
    print(r)

print("\nPagina 2 (prime 5 righe):")
for r in parse_tabella(pagine[1])[:5]:
    print(r)


# Esempio di uso
if __name__ == "__main__":
    path = "dataset/cedolini/Azienda 200 dip 06 - mese 01.2025.pdf"
    
