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
        ollama_answer = data.get("ollama_response", "")
        related_errors = data.get("related_errors", [])

        color, verdict = render_analysis_result(score)

        st.markdown(f"""
        <div style="background-color:{color};padding:15px;border-radius:10px;color:white;font-weight:bold;">
            Punteggio analisi: {score:.2f}<br>
            Sentiment: {sentiment}<br>
            {verdict}
        </div>
        """, unsafe_allow_html=True)

        if related_errors:
            st.markdown("**Errori noti correlati:**")
            for err in related_errors:
                st.markdown(f"- {err}")

        # st.markdown("**Risposta completa del modello:**")
        # st.info(ollama_answer)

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