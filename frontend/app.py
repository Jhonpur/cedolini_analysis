import streamlit as st
import requests
import os

# URL backend (in locale o Docker)
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8001")

st.set_page_config(page_title="Analizzatore Cedolino Codeas", page_icon="📄", layout="wide")

# === LAYOUT PRINCIPALE A DUE COLONNE ===
col_left, col_right = st.columns([0.6, 0.4])

# =============================
# 📂 COLONNA SINISTRA — LOGICA APP
# =============================
with col_left:
    st.title("Analizzatore di Cedolini")
    st.write(
        "Carica un cedolino, che verrà analizzato e salvato nel sistema. "
        "Successivamente potrai porre domande sul suo contenuto."
    )

    # === UPLOAD PDF ===
    st.header("Carica un nuovo cedolino in formato PDF")
    uploaded_file = st.file_uploader("Seleziona un file PDF da caricare", type=["pdf"])

    if uploaded_file:
        if st.button("📤 Invia PDF al backend"):
            with st.spinner("Caricamento e analisi del PDF in corso..."):
                files = {"uploaded_file": (uploaded_file.name, uploaded_file, "application/pdf")}
                response = requests.post(f"{BACKEND_URL}/secure-upload", files=files)

            if response.status_code == 200:
                st.success(f"{uploaded_file.name} caricato e analizzato correttamente ✅")
                st.session_state["uploaded_pdf"] = uploaded_file.name
                st.cache_data.clear()
            else:
                st.error(f"Errore durante l'upload: {response.text}")

    # === LISTA PDF DISPONIBILI ===
    st.header("Documenti disponibili")

    @st.cache_data(show_spinner=False)
    def get_available_pdfs():
        try:
            resp = requests.get(f"{BACKEND_URL}/list-pdf")
            if resp.status_code == 200:
                return resp.json().get("files", [])
        except Exception:
            return []
        return []

    pdf_list = get_available_pdfs()

    if not pdf_list:
        st.info("Nessun PDF disponibile. Caricane uno per iniziare.")
        selected_pdf = None
    else:
        selected_pdf = st.selectbox("📂 Seleziona un PDF da analizzare", pdf_list)

    st.divider()

    # === CHAT CON L'LLM ===
    st.header("Chat con il modello LLM")

    if selected_pdf:
        if "messages" not in st.session_state:
            st.session_state["messages"] = []

        if "loading" not in st.session_state:
            st.session_state["loading"] = False

        # Mostra messaggi precedenti
        for msg in st.session_state["messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Input utente
        if not st.session_state["loading"]:
            if prompt := st.chat_input("Scrivi la tua domanda sul PDF selezionato..."):
                st.session_state["messages"].append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)

                payload = {"pdf_name": selected_pdf, "question": prompt}
                st.session_state["loading"] = True

                # Mostra spinner dentro al messaggio assistant
                with st.chat_message("assistant"):
                    with st.spinner("💡 Sto elaborando la risposta..."):
                        try:
                            response = requests.post(f"{BACKEND_URL}/analyze", json=payload)
                        except Exception as e:
                            st.error(f"Errore di connessione al backend: {e}")
                            st.session_state["loading"] = False
                            st.stop()

                        if response.status_code == 200:
                            answer = response.json().get("answer", "").strip()
                            st.markdown(answer)
                            st.session_state["messages"].append(
                                {"role": "assistant", "content": answer}
                            )
                        else:
                            st.error(f"Errore dal backend: {response.text}")

                st.session_state["loading"] = False
        else:
            st.warning("Analisi in corso, attendi la risposta prima di inviare una nuova domanda...")

# =============================
# 📄 COLONNA DESTRA — ANTEPRIMA PDF
# =============================
with col_right:
    st.subheader("Anteprima PDF")

    if "uploaded_pdf" in st.session_state:
        selected_pdf = st.session_state["uploaded_pdf"]

    if pdf_list and selected_pdf:
        pdf_path = f"{BACKEND_URL}/get-pdf/{selected_pdf}"
        st.markdown(
            f"""
            <iframe src="{pdf_path}" width="100%" height="900px"
                    style="border: 1px solid #ccc; border-radius: 8px;">
            </iframe>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.info("Seleziona un PDF per visualizzarne l’anteprima.")
