# Documentazione del Frontend Streamlit – Payroll AGM

**Streamlit** è un framework open-source per la creazione rapida di interfacce web dedicate a progetti di data science, machine learning o analisi dati. È pensato per essere semplice, veloce e interattivo, permettendo agli sviluppatori di costruire dashboard e app front-end scrivendo solo Python, senza bisogno di HTML, CSS o JavaScript.

Caratteristiche principali:
- Interfacce web con zero configurazione front-end
- Aggiornamenti automatici in tempo reale
- Supporto a elementi dinamici come grafici, file uploader, chatbot e altro
- Ideale per prototipi e tool interni

## Funzionalità dell'applicazione
Questa applicazione consente di caricare, analizzare e interrogare in modo interattivo cedolini paga (PDF). Si interfaccia con un backend via REST API per eseguire analisi e chat basate su LLM.

## Architettura generale
Frontend: Streamlit
Backend: REST API (non incluso qui)
Comunicazione: tramite chiamate HTTP al backend (http://localhost:8001 o configurabile con BACKEND_URL)

## Funzionalità principali
1. Anteprima PDF
Sidebar che mostra l’anteprima del cedolino selezionato tramite un iframe.
Recupero dinamico della lista PDF disponibili tramite /list-pdf.
2. Upload Cedolini
Permette di caricare nuovi cedolini .pdf attraverso un uploader.
I file vengono inviati al backend via POST /secure-upload.
3. Analisi Preliminare
Analizza il contenuto del PDF selezionato per identificare anomalie.
Chiamata API: POST /preliminary-analysis con pdf_name.
Mostra il punteggio, il sentiment, e un verdetto visivo (✅, ⚠️, ❌) con eventuali errori noti.
4. Chat con LLM
Chat interattiva con un modello linguistico (LLM) basato sul contenuto del PDF selezionato.
Chiamata API: POST /analyze con pdf_name e question
La conversazione è mantenuta nello stato della sessione Streamlit.