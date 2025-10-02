from pymupdf_estrattore import estrattore_pymupdf
from pdfplumber_estrattore import estrattore_pdfplumber
from hashing import anonymize_dict
from extract_voices import extract_voci_variabili
import json 


path_3 = r"C:\Users\lorenzo.pourpour\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 03 - mese 01.2025_clean.pdf"
path_5 = r"C:\Users\lorenzo.pourpour\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 05 - mese 01.2025_clean.pdf"
path_22 = r"C:\Users\lorenzo.pourpour\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 22 - mese 01.2025_clean.pdf"
#non funzionano perche sono immagini 
path_6 = r"C:\Users\ange.kadjafomekon\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 06 - mese 01.2025_clean.pdf"
path_10 = r"C:\Users\ange.kadjafomekon\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 10 - mese 01.2025_clean.pdf"

#path per container
path_3_cont = "/workspaces/cedolini_analysis/parser/buste_paghe/Azienda 200 dip 03 - mese 01.2025_clean.pdf"
path_5_cont = "/workspaces/cedolini_analysis/parser/buste_paghe/Azienda 200 dip 05 - mese 01.2025_clean.pdf"
path_22_cont = "/workspaces/cedolini_analysis/parser/buste_paghe/Azienda 200 dip 22 - mese 01.2025_clean.pdf"

busta_dict = {}

#per fare l'estrazione completa , si deve chiamare tutti e tre funzioni in questo ordine preciso :

#1
estrattore_pdfplumber(path_22_cont,busta_dict)
#2
estrattore_pymupdf(path_22_cont,busta_dict)
#3
extract_voci_variabili(path_22_cont, busta_dict)

busta_dict_anon = anonymize_dict(busta_dict)

for chiave, valore in busta_dict_anon.items():
    print(f"{chiave}: {valore}")

# for chiave, valore in busta_dict.items():
#     print(f"{chiave}: {valore}")
   

#crea un file json con le info della busta paga 
with open("dati.json", "w", encoding="utf-8") as f:
    json.dump(busta_dict_anon, f, ensure_ascii=False, indent=4)
