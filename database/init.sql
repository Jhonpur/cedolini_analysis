
-- da montare con: volumes: → ./init.sql:/docker-entrypoint-initdb.d/init.sql

-- Creazione schema per gestione cedolini
-- Compatibile con PostgreSQL 16+

-- Elimina tabelle se già esistono (per debug/rebuild veloci)
DROP TABLE IF EXISTS Giustificativi CASCADE;
DROP TABLE IF EXISTS Timbrature CASCADE;
DROP TABLE IF EXISTS PresenzeOre CASCADE;
DROP TABLE IF EXISTS VociRetributive CASCADE;
DROP TABLE IF EXISTS Ratei CASCADE;
DROP TABLE IF EXISTS Cedolini CASCADE;
-- DROP TABLE IF EXISTS Dipendenti CASCADE;
-- DROP TABLE IF EXISTS Aziende CASCADE;

-- ========================
-- Tabelle di anagrafica
-- ========================

-- CREATE TABLE Dipendenti (
--     codice_dipendente VARCHAR(20) PRIMARY KEY,
--     matricola VARCHAR(20) UNIQUE,
--     data_assunzione DATE,
--     data_cessazione DATE,
--     ccnl VARCHAR(50),
--     livello VARCHAR(20),
--     mansione VARCHAR(100)
-- );

-- CREATE TABLE Aziende (
--     codice_azienda VARCHAR(20) PRIMARY KEY,
--     filiale VARCHAR(50),
--     dipendenza_filiale VARCHAR(50)
-- );

-- ========================
-- Tabella principale Cedolini
-- ========================

CREATE TABLE Cedolini (
    cedolino_id SERIAL PRIMARY KEY,
    data_riferimento DATE NOT NULL,
    data_retribuzione DATE,

    -- FK verso dipendente e azienda
    codice_dipendente VARCHAR(20) REFERENCES Dipendenti(codice_dipendente) ON DELETE CASCADE,
    codice_azienda VARCHAR(20) REFERENCES Aziende(codice_azienda) ON DELETE CASCADE,

    -- Centro costo
    centro_costo VARCHAR(50),
    tipo_costo VARCHAR(50),
    ragg_app VARCHAR(50),

    -- Dati contrattuali
    settimane_inps INT,
    giorni_inps INT,
    ore_inps NUMERIC(6,2),
    minimale_ore NUMERIC(6,2),
    giorni_lavorato INT,
    totale_ore_ordinarie NUMERIC(6,2),
    ore_straordinarie NUMERIC(6,2),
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
    giorno DATE NOT NULL,
    ore_ordinarie NUMERIC(5,2),
    ore_straordinarie NUMERIC(5,2),
    ferie NUMERIC(5,2),
    permessi NUMERIC(5,2),
    malattia NUMERIC(5,2)
);

CREATE TABLE Giustificativi (
    giustificativo_id SERIAL PRIMARY KEY,
    presenza_id INT REFERENCES PresenzeOre(presenza_id) ON DELETE CASCADE,
    codice VARCHAR(20),
    ore INT,
    minuti INT,
    descrizione VARCHAR(100)
);

CREATE TABLE Timbrature (
    timbratura_id SERIAL PRIMARY KEY,
    presenza_id INT REFERENCES PresenzeOre(presenza_id) ON DELETE CASCADE,
    entrata TIME,
    uscita TIME
);

CREATE TABLE VociRetributive (
    voce_id SERIAL PRIMARY KEY,
    cedolino_id INT REFERENCES Cedolini(cedolino_id) ON DELETE CASCADE,
    codice_voce VARCHAR(20),
    descrizione VARCHAR(100),
    importo NUMERIC(10,2),
    tipo_voce VARCHAR(20) -- competenza / trattenuta
);

CREATE TABLE Ratei (
    rateo_id SERIAL PRIMARY KEY,
    cedolino_id INT REFERENCES Cedolini(cedolino_id) ON DELETE CASCADE,
    tipo_rateo VARCHAR(20), -- ferie, permessi, ex-fs
    residuo_ap NUMERIC(5,2),
    maturato NUMERIC(5,2),
    goduto NUMERIC(5,2),
    saldo NUMERIC(5,2)
);

-- ========================
-- Indici utili
-- ========================
CREATE INDEX idx_cedolini_dipendente ON Cedolini(codice_dipendente);
CREATE INDEX idx_cedolini_azienda ON Cedolini(codice_azienda);
CREATE INDEX idx_presenze_cedolino ON PresenzeOre(cedolino_id);
CREATE INDEX idx_voci_cedolino ON VociRetributive(cedolino_id);
CREATE INDEX idx_ratei_cedolino ON Ratei(cedolino_id);
