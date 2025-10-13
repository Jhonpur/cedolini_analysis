
-- da montare con: volumes: → ./init.sql:/docker-entrypoint-initdb.d/init.sql

-- Creazione schema per gestione cedolini
-- Compatibile con PostgreSQL 16+

-- Creazione database
-- CREATE DATABASE "cedolini_db" IF NOT EXISTS;

-- Elimina tabelle se già esistono (per debug/rebuild veloci)
DROP TABLE IF EXISTS Dipendenti CASCADE;
DROP TABLE IF EXISTS Aziende CASCADE;
DROP TABLE IF EXISTS Cedolini CASCADE;
DROP TABLE IF EXISTS PresenzeOre CASCADE;
DROP TABLE IF EXISTS Giustificativi CASCADE;
DROP TABLE IF EXISTS Timbrature CASCADE;
DROP TABLE IF EXISTS VociRetributive CASCADE;
DROP TABLE IF EXISTS Ratei CASCADE;

-- ========================
-- Tabelle di anagrafica
-- ========================

CREATE TABLE Dipendenti (
    codice_dipendente VARCHAR(20) PRIMARY KEY,
    nome_cognome VARCHAR(100),
    codice_fiscale_dip VARCHAR(100) UNIQUE,
    indirizzo_dip VARCHAR(100),
    matricola VARCHAR(20) UNIQUE,
    data_di_nascita VARCHAR(100),
    data_assunzione DATE,
    data_cessazione DATE,
    tipo_ccnl VARCHAR(50),
    livello VARCHAR(20),
    orario_contrattuale NUMERIC(5,2)
);

CREATE TABLE Aziende (
    codice_azienda VARCHAR(20) PRIMARY KEY,
    ragione_sociale VARCHAR(100),
    indirizzo VARCHAR(200),
    codice_fiscale_az VARCHAR(100),
    posizione_inps VARCHAR(100),
    pat_inail VARCHAR(100),
    dipendenza_filiale VARCHAR(50)
);

-- ========================
-- Tabella principale Cedolini
-- ========================

CREATE TABLE Cedolini (
    cedolino_id SERIAL PRIMARY KEY,
    periodo_riferimento DATE NOT NULL,
    periodo_retribuzione DATE NOT NULL,

    -- FK verso dipendente e azienda
    codice_dipendente VARCHAR(20) REFERENCES Dipendenti(codice_dipendente) ON DELETE CASCADE,
    codice_azienda VARCHAR(20) REFERENCES Aziende(codice_azienda) ON DELETE CASCADE,

    -- Centro costo
    centro_costo VARCHAR(50),
    tipo_costo VARCHAR(50),
    ragg_app VARCHAR(50),

    -- Elementi della retribuzione
    paga_base NUMERIC,
    scatti NUMERIC,
    contingenti NUMERIC,
    elemento_3 NUMERIC,
    superminimo NUMERIC,
    superminimo_assorbibile NUMERIC,
    totale_elementi NUMERIC,

    -- Dati contrattuali
    settimane_inps INT,
    giorni_inps INT,
    ore_inps NUMERIC(6,2),
    minimale_giorni NUMERIC(6,2),
    minimale_ore NUMERIC(6,2),
    giorni_lavorato INT,
    ore_ordinarie_lavorato NUMERIC(6,2),
    ore_straordinarie_lavorato NUMERIC(6,2),
    giorni_detrazione INT,

    -- Progressivi
    imponibile_inps NUMERIC(10,2),
    imponibile_inail NUMERIC(10,2),
    imponibile_irpef NUMERIC(10,2),
    irpef_pagata NUMERIC(10,2),

    -- TFR
    fondo_31_12 NUMERIC(10,2),
    rivalutazione NUMERIC(10,2),
    importo_rivalutato NUMERIC(10,2),
    quota_anno NUMERIC(10,2),
    tfr_a_fondi NUMERIC(10,2),
    anticipi NUMERIC(10,2),

    -- Totali
    totale_competenze NUMERIC(10,2),
    totale_trattenute NUMERIC(10,2),
    arrotondamento NUMERIC(10,2),
    netto_mese NUMERIC(10,2)
);

-- ========================
-- Tabelle collegate 1:N
-- ========================

CREATE TABLE PresenzeOre (
    presenza_id SERIAL PRIMARY KEY,
    cedolino_id INT REFERENCES Cedolini(cedolino_id) ON DELETE CASCADE,
    giorno VARCHAR(20),
    ore_ordinarie NUMERIC(5,2),
    ore_straordinarie NUMERIC(5,2)
);
CREATE TABLE VociRetributive (
    voce_id SERIAL PRIMARY KEY,
    cedolino_id INT REFERENCES Cedolini(cedolino_id) ON DELETE CASCADE,
    codice VARCHAR(20),
    descrizione VARCHAR(100),
    importo_base NUMERIC(10,5),
    riferimento VARCHAR(50),
    trattenute NUMERIC(10,2),
    competenze NUMERIC(10,2)
);
CREATE TABLE Ratei (
    rateo_id SERIAL PRIMARY KEY,
    cedolino_id INT REFERENCES Cedolini(cedolino_id) ON DELETE CASCADE,
    tipo_rateo VARCHAR(20), -- ferie, permessi, ex-fs
    residuo_ap NUMERIC,
    maturato NUMERIC
    goduto NUMERIC,
    saldo NUMERIC
);

-- nessun dato da inserire
CREATE TABLE Giustificativi (
    giustificativo_id SERIAL PRIMARY KEY,
    presenza_id INT REFERENCES PresenzeOre(presenza_id) ON DELETE CASCADE,
    codice VARCHAR(20),
    ore INT,
    minuti INT
    -- descrizione VARCHAR(100)
);

-- nessun dato da inserire
CREATE TABLE Timbrature (
    timbratura_id SERIAL PRIMARY KEY,
    presenza_id INT REFERENCES PresenzeOre(presenza_id) ON DELETE CASCADE,
    entrata VARCHAR(5),
    uscita VARCHAR(5)
);

--INSERITI IN CEDOLINI
-- CREATE TABLE Progressivi (
--     progressivo_id SERIAL PRIMARY KEY,
--     cedolino_id INT REFERENCES Cedolini(cedolino_id) ON DELETE CASCADE,
--     imponibile_inps NUMERIC(10,2),
--     imponibile_inail NUMERIC(10,2),
--     imponibile_irpef NUMERIC(10,2),
--     irpef_pagata NUMERIC(10,2)
-- );

--INSERITI IN CEDOLINI
-- CREATE TABLE TFR (
--     tfr_id SERIAL PRIMARY KEY,
--     cedolino_id INT REFERENCES Cedolini(cedolino_id) ON DELETE CASCADE,
--     fondo_31_12 NUMERIC(10,2),
--     rivalutazione NUMERIC(10,2),
--     importo_rivalutato NUMERIC(10,2),
--     quota_anno NUMERIC(10,2),
--     tfr_a_fondi NUMERIC(10,2),
--     anticipi NUMERIC(10,2)
-- );

-- ========================
-- Indici utili
-- ========================
CREATE INDEX idx_cedolini_dipendente ON Cedolini(codice_dipendente);
CREATE INDEX idx_cedolini_azienda ON Cedolini(codice_azienda);
CREATE INDEX idx_presenze_cedolino ON PresenzeOre(cedolino_id);
CREATE INDEX idx_voci_cedolino ON VociRetributive(cedolino_id);
CREATE INDEX idx_ratei_cedolino ON Ratei(cedolino_id);
-- CREATE INDEX idx_progressivi_cedolino ON Progressivi(cedolino_id);
-- CREATE INDEX idx_tfr_cedolino ON TFR(cedolino_id);
