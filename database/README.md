# Avvia venv docker
source /opt/venv/bin/activate

# Aggiungere comando psql all'interno docker
apt update && apt install -y postgresql-client

# Avvio del DB

# 2. Avvia PostgreSQL
service postgresql start

# Entrare nel docker
docker exec -it postgres-db /bin/bash

# 3. Crea utente e database
su - postgres -c "createuser -s postgres"
su - postgres -c "createdb cedolini_db"

# 4. Esegui lo script di inizializzazione
psql -U postgres -d cedolini_db -f init.sql

# .5 Verifica della struttura db
psql -U postgres -d cedolini_db -c "\dt"

# 6. Mostra la cartella di salvataggio del db
su - postgres -c "psql -t -P format=unaligned -c 'SHOW data_directory;'"

# 7. Per droppare le tabelle
psql -U root -d cedolini-db << 'EOF'
DROP TABLE IF EXISTS Giustificativi CASCADE;
DROP TABLE IF EXISTS Timbrature CASCADE;
DROP TABLE IF EXISTS PresenzeOre CASCADE;
DROP TABLE IF EXISTS VociRetributive CASCADE;
DROP TABLE IF EXISTS Ratei CASCADE;
DROP TABLE IF EXISTS Cedolini CASCADE;
DROP TABLE IF EXISTS Dipendenti CASCADE;
DROP TABLE IF EXISTS Aziende CASCADE;
EOF

# Database Structure

## Database in PostgreSQL
