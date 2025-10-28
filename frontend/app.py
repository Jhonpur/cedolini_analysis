import streamlit as st
import requests
import os
from PIL import Image

# === CONFIGURAZIONE BASE ===
st.set_page_config(
    page_title="Payroll AGM",
    page_icon="agm_only.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# === STILI CUSTOM (CSS) ===
st.markdown("""
    <style>
    .main {
        background-color: #fafafa;
        color: #000000;
    }

    .title-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        margin-top: 10px;
        margin-bottom: 30px;
    }

    .title-text {
        font-size: 32px;
        font-weight: 800;
        color: #1f77b4;
        margin-top: 10px;
    }

    .subtitle-text {
        font-size: 18px;
        color: #555555;
        margin-top: -5px;
    }
    </style>
""", unsafe_allow_html=True)

# === CONFIG BACKEND ===
#BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8001")  PER QUANDO SONO IN DOCKER
BACKEND_URL = "http://localhost:8001"  # per quando sono in locale

# === FUNZIONI ===
def get_available_pdfs():
    try:
        resp = requests.get(f"{BACKEND_URL}/list-pdf")
        if resp.status_code == 200:
            return resp.json().get("files", [])
    except Exception:
        return []
    return []

# === LAYOUT PRINCIPALE ===
pdf_list = get_available_pdfs()

# === STATO PDF SELEZIONATO ===
if "selected_pdf" not in st.session_state:
    st.session_state["selected_pdf"] = pdf_list[0] if pdf_list else None

# =============================
# 📄 SIDEBAR: ANTEPRIMA PDF
# =============================
st.sidebar.header("📄 Anteprima PDF")

if pdf_list and "selected_pdf" in st.session_state and st.session_state["selected_pdf"] in pdf_list:
    selected_pdf_for_preview = st.session_state["selected_pdf"]
elif pdf_list:
    selected_pdf_for_preview = pdf_list[0]
    st.session_state["selected_pdf"] = selected_pdf_for_preview
else:
    selected_pdf_for_preview = None

if selected_pdf_for_preview:
    pdf_path = f"{BACKEND_URL}/get-pdf/{selected_pdf_for_preview}"
    st.sidebar.markdown(
        f"""
        <iframe src="{pdf_path}" width="100%" height="900px"
                style="border: 1px solid #ccc; border-radius: 8px;">
        </iframe>
        """,
        unsafe_allow_html=True,
    )
else:
    st.sidebar.info("Nessun PDF disponibile da mostrare.")

# =============================
# 🤖 PANNELLO DESTRA
# =============================
st.markdown("<div class='title-container'>", unsafe_allow_html=True)

try:
    image = Image.open("agm_solutions.png")
    st.image(image, width=180)
except Exception:
    st.write("")

st.markdown("""
    <div class='title-text'>Analizzatore di Cedolini</div>
    <div class='subtitle-text'>Carica, analizza e interroga i tuoi cedolini paga</div>
</div>
""", unsafe_allow_html=True)

# === UPLOAD PDF ===
st.header("📤 Carica un nuovo cedolino")
uploaded_file = st.file_uploader("Seleziona un file PDF", type=["pdf"])

if uploaded_file:
    if st.button("Invia al backend"):
        with st.spinner("Analisi del PDF in corso..."):
            files = {"uploaded_file": (uploaded_file.name, uploaded_file, "application/pdf")}
            try:
                response = requests.post(f"{BACKEND_URL}/secure-upload", files=files)
            except Exception as e:
                st.error(f"Errore di connessione: {e}")
                response = None

        if response and response.status_code == 200:
            st.success(f"{uploaded_file.name} caricato correttamente ✅")
            st.session_state["selected_pdf"] = uploaded_file.name
            st.cache_data.clear()
            pdf_list = get_available_pdfs()
        else:
            if response:
                st.error(f"Errore durante l'upload: {response.text}")

# =============================
# LISTA PDF (SELEZIONE UNICA)
# =============================
st.header("📚 Documenti disponibili")

if not pdf_list:
    st.info("Nessun PDF disponibile.")
    selected_pdf = None
else:
    # Selectbox principale: seleziona il PDF
    selected_pdf = st.selectbox(
        "Seleziona un PDF per analisi o chat:",
        pdf_list,
        index=pdf_list.index(st.session_state["selected_pdf"]) if st.session_state["selected_pdf"] in pdf_list else 0,
        key="main_pdf_select"
    )
    # Aggiorna lo stato condiviso
    st.session_state["selected_pdf"] = selected_pdf

st.divider()
# === ANALISI PRELIMINARE ===
st.header("🧠 Analisi preliminare con le anomalie conosciute")

def render_analysis_result(score):
    """Restituisce colore e verdetto in base al punteggio"""
    if score >= 0.9:
        return "#2ECC71", "✅ Cedolino corretto"
    elif score >= 0.6:
        return "#F1C40F", "⚠️ Alcune anomalie da verificare"
    else:
        return "#E74C3C", "❌ Potenziali errori o dati sospetti"

def get_severity_color(severity):
    """Restituisce il colore corrispondente alla gravità dell'errore"""
    colors = {
        "critical": "#E74C3C",  # Rosso
        "warning": "#F39C12",   # Arancione
        "info": "#3498DB"      # Blu
    }
    return colors.get(severity, "#95A5A6")

def get_severity_icon(severity):
    """Restituisce l'icona corrispondente alla gravità dell'errore"""
    icons = {
        "critical": "🔴",
        "warning": "🟡",
        "info": "🔵"
    }
    return icons.get(severity, "⚪")

if selected_pdf:
    if "analysis_result" not in st.session_state:
        st.session_state["analysis_result"] = None

    if st.button("Esegui analisi preliminare"):
        with st.spinner("Analisi in corso..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/preliminary-analysis",
                    json={"pdf_name": selected_pdf}
                )
                if response.status_code == 200:
                    st.session_state["analysis_result"] = response.json()
                else:
                    st.error(f"Errore backend: {response.text}")
                    st.session_state["analysis_result"] = None
            except Exception as e:
                st.error(f"Errore di connessione: {e}")
                st.session_state["analysis_result"] = None

    # Mostra il risultato se presente
    if st.session_state["analysis_result"]:
        data = st.session_state["analysis_result"]
        score = data.get("score", 0)
        sentiment = data.get("sentiment", "sconosciuto")
        sentiment_message = data.get("sentiment_message", "")
        severity_summary = data.get("severity_summary", {})
        errori_trovati = data.get("errori_trovati", [])

        color, verdict = render_analysis_result(score)

        # Card principale con score e sentiment
        st.markdown(f"""
        <div style="background-color:{color};padding:20px;border-radius:10px;color:white;font-weight:bold;margin-bottom:20px;">
            <div style="font-size:24px;margin-bottom:10px;">{verdict}</div>
            <div style="font-size:18px;">Punteggio: {score:.2f}/1.00</div>
            <div style="font-size:16px;opacity:0.9;margin-top:5px;">{sentiment_message}</div>
        </div>
        """, unsafe_allow_html=True)

        # Summary degli errori per gravità
        if severity_summary:
            critical = severity_summary.get("critical", 0)
            warning = severity_summary.get("warning", 0)
            info = severity_summary.get("info", 0)
            totale = severity_summary.get("totale", 0)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("🔴 Critici", critical)
            with col2:
                st.metric("🟡 Avvisi", warning)
            with col3:
                st.metric("🔵 Info", info)
            with col4:
                st.metric("📊 Totale", totale)
        
        # Dettaglio errori trovati
        if errori_trovati:
            st.markdown("### 📋 Dettaglio Anomalie Rilevate")
            
            # Raggruppa per severità
            errori_per_severity = {
                "critical": [],
                "warning": [],
                "info": []
            }
            
            for errore in errori_trovati:
                sev = errore.get("severity", "info")
                errori_per_severity[sev].append(errore)
            
            # Mostra prima i critici, poi warning, poi info
            for severity in ["critical", "warning", "info"]:
                errori_sev = errori_per_severity[severity]
                if errori_sev:
                    severity_labels = {
                        "critical": "Errori Critici",
                        "warning": "Avvisi",
                        "info": "Informazioni"
                    }
                    
                    with st.expander(f"{get_severity_icon(severity)} {severity_labels[severity]} ({len(errori_sev)})", expanded=(severity == "critical")):
                        for i, errore in enumerate(errori_sev, 1):
                            codice = errore.get("codice_voce", "N/D")
                            descrizione = errore.get("descrizione_voce", "")
                            messaggio = errore.get("messaggio", "")
                            valore_trovato = errore.get("valore_trovato", "N/D")
                            valore_atteso = errore.get("valore_atteso", "N/D")
                            regola = errore.get("regola_violata", "")
                            
                            color = get_severity_color(severity)
                            
                            st.markdown(f"""
                            <div style="border-left: 4px solid {color}; padding: 15px; margin-bottom: 15px; background-color: #f9f9f9; border-radius: 5px;">
                                <div style="font-weight: bold; font-size: 16px; color: #333; margin-bottom: 8px;">
                                    {i}. {codice} - {descrizione}
                                </div>
                                <div style="color: #555; margin-bottom: 8px;">
                                    {messaggio}
                                </div>
                                <div style="display: flex; gap: 20px; margin-top: 10px;">
                                    <div style="flex: 1;">
                                        <span style="font-weight: bold; color: #888;">Valore trovato:</span><br>
                                        <span style="color: #E74C3C;">{valore_trovato}</span>
                                    </div>
                                    <div style="flex: 1;">
                                        <span style="font-weight: bold; color: #888;">Valore atteso:</span><br>
                                        <span style="color: #27AE60;">{valore_atteso}</span>
                                    </div>
                                </div>
                                <div style="margin-top: 10px; font-size: 12px; color: #888; font-style: italic;">
                                    Regola: {regola}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
        else:
            st.success("✅ Nessuna anomalia rilevata! Il cedolino appare conforme alle regole contrattuali.")

else:
    st.info("Seleziona un cedolino per eseguire l'analisi preliminare.")

st.divider()

# === CHAT CON LLM ===
st.header("💬 Chat con il modello")

if selected_pdf:
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    if "loading" not in st.session_state:
        st.session_state["loading"] = False

    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if not st.session_state["loading"]:
        if prompt := st.chat_input("Scrivi una domanda sul PDF..."):
            st.session_state["messages"].append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            payload = {"pdf_name": selected_pdf, "question": prompt}
            st.session_state["loading"] = True

            with st.chat_message("assistant"):
                with st.spinner("💡 Elaborazione in corso..."):
                    try:
                        response = requests.post(f"{BACKEND_URL}/analyze", json=payload)
                    except Exception as e:
                        st.error(f"Errore di connessione: {e}")
                        st.session_state["loading"] = False
                        st.stop()

                    if response.status_code == 200:
                        answer = response.json().get("answer", "").strip()
                        st.markdown(answer)
                        st.session_state["messages"].append({"role": "assistant", "content": answer})
                    else:
                        st.error(f"Errore dal backend: {response.text}")

            st.session_state["loading"] = False
    else:
        st.warning("Attendi la risposta prima di inviare una nuova domanda...")