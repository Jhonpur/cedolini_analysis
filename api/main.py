from fastapi import FastAPI, File, UploadFile, HTTPException
from typing import List
from parser.pymupdf_estrattore import estrattore_pymupdf
from parser.pdfplumber_estrattore import estrattore_pdfplumber
from parser.extract_voices import extract_voci_variabili
from parser.hashing import anonymize_dict, formatta_date
from database.salvataggioDB import salvataggio_su_db
import shutil
import fitz
import io, traceback
import tempfile, os

app = FastAPI()


@app.post("/secure-upload")
async def secure_upload(uploaded_file: UploadFile = File(...)):
    # solo file .pdf
    if not uploaded_file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Caricare solo file PDF")
    
    # solo file di max 5MB
    contents = await uploaded_file.read()
    if len(contents) > 5 * 1024*1024:
        raise HTTPException(status_code=400, detail="File troppo grande (max 5MB)")

    busta_dict = {}
    try:
        # Salva il file temporaneamente
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        # Estrazione con pdfplumber e pymupdf usando il path temp
        dati_pdfplumber = estrattore_pdfplumber(tmp_path, busta_dict)
        dati_pymupdf = estrattore_pymupdf(tmp_path, busta_dict)
        dati_voci_variabili = extract_voci_variabili(tmp_path, busta_dict)
         # 4. gestione date in formato (YY-MM-DD)
        formatta_date(busta_dict)
        # Anonimizzazione e inserimento dati a DB
        busta_dict_anon = anonymize_dict(busta_dict)
        # print(busta_dict_anon)
        salvataggio_su_db(busta_dict_anon)

        return{
            "Messaggio": f"File '{uploaded_file.filename}' elaborato e salvato nel DB"
        }

    except Exception as e:
        print("ERRORE", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Errore durante l'elaborazione: {str(e)}")
    
    finally:
        # Cancella il file temporaneo
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            os.remove(tmp_path)

    # return {
    #     "Messaggio": f"File '{uploaded_file.filename}' processato correttamente",
    #     #"busta dict": busta_dict,
    #     "dati_anonimizzati": busta_dict_anon,
    #     # "estrazione_plumber": dati_pdfplumber,
    #     # "estrazione_pymu": dati_pymupdf
    # }



# @app.post("/upload")
# async def upload_file(uploaded_file: UploadFile = File(...)):
#     contents = await uploaded_file.read()
#     busta_dict = {}

#     # Passa direttamente i bytes a fitz.open
#     with fitz.open(stream=contents, filetype="pdf") as doc:
#         dati_pdfplumber = estrattore_pdfplumber(io.BytesIO(contents), busta_dict)
#         dati_pymupdf = estrattore_pymupdf(doc, busta_dict)
    
#     return {
#         "filename": uploaded_file.filename,
#         "content_type": uploaded_file.content_type,
#         "dati": busta_dict
#     }
    #print(busta_dict)

# Possibilità di drag and droppare file
# @app.post("/multi_upload")
# async def multi_upload(uploaded_files: List[UploadFile] = File(...)):
#     return {"filenames": [file.filename for file in uploaded_files]}





# @app.post("/save/")
# async def save_file(file: UploadFile = File()):
#     with open(f"uploads/{file.filename}", "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)
#     return {"message": f"{file.filename} saved successfully"}

# @app.post("/secure-upload")
# async def secure_upload(uploaded_file: UploadFile = File(...)):
#     if not uploaded_file.filename.endswith(".pdf"):
#         raise HTTPException(status_code=400, detail="Caricare solo file PDF")
    
#     contents = await uploaded_file.read()
#     if len(contents) > 5 * 1024*1024:      # File maggiore di 5 mb
#         raise HTTPException(status_code=400, detail="File troppo grande (max 2MB)") 
    
#     pdf_stream = io.BytesIO(contents)
#     busta_dict = {}
#     try:
#         pdf_stream.seek(0)
#     # Estrazione con pdfplumber
#         dati_pdfplumber = estrattore_pdfplumber(pdf_stream, busta_dict)
#     # Estrazione con pymupdf
#         pdf_stream.seek(0)
#         dati_pymupdf = estrattore_pymupdf(pdf_stream, busta_dict)
#     except Exception as e:
#         print("ERRORE", e)
#         traceback.print_exc()
#         raise HTTPException(status_code=500, detail=f"Errore durante l'estrazione: {str(e)}")
    
#     #print(busta_dict)
#     busta_dict_anon = anonymize_dict(busta_dict)
#     print(busta_dict_anon)
#     return {"Messaggio": f"File '{uploaded_file.filename}' processato correttamente",
#             "busta dict": busta_dict,
#             "dati_anonimizzati": busta_dict_anon,
#             # "estrazione_plumber": dati_pdfplumber,
#             # "estrazione_pymu": dati_pymupdf
#             }