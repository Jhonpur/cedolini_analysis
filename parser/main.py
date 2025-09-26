from pymupdf_estrattore import estrattore_pymupdf
from pdfplumber_estrattore import estrattore_pdfplumber
from hashing import anonymize_dict

path_3 = r"C:\Users\lorenzo.pourpour\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 03 - mese 01.2025_clean.pdf"
path_5 = r"C:\Users\lorenzo.pourpour\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 05 - mese 01.2025_clean.pdf"
path_22 = r"C:\Users\lorenzo.pourpour\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 22 - mese 01.2025_clean.pdf"

#non funzionano perche sono immagini 
path_6 = r"C:\Users\ange.kadjafomekon\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 06 - mese 01.2025_clean.pdf"
path_10 = r"C:\Users\ange.kadjafomekon\OneDrive - AGM Solutions\Desktop\cedolini_analysis\parser\buste_paghe\Azienda 200 dip 10 - mese 01.2025_clean.pdf"

busta_dict = {}

estrattore_pdfplumber(path_22,busta_dict)
estrattore_pymupdf(path_22,busta_dict)

busta_dict_anon = anonymize_dict(busta_dict)

for chiave, valore in busta_dict_anon.items():
    print(f"{chiave}: {valore}")

