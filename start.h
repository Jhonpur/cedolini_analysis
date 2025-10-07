#!/bin/bash
set -e

# Avvia Ollama in background
ollama serve --host 0.0.0.0 --port 11435 &

# Attendi che il server sia pronto
sleep 10

# Scarica il modello phi3:mini se non presente
if ! ollama list | grep -q "phi3:mini"; then
    echo "Scarico modello phi3:mini..."
    ollama pull phi3:mini
fi

# Mantieni il server in foreground
wait
