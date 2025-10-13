import json
import psycopg2
from database.funzioni_inserimento import (
    inserisci_cedolino,
    inserisci_presenza,
    inserisci_voce,
    inserisci_rateo,
    inserisci_dipendente_e_azienda,
    estrai_ratei_da_json
)


def salvataggio_su_db(dati: dict):
    """Inserisce i dati estratti dal file JSON nel database PostgreSQL."""

    # # === Caricamento file JSON ===
    # try:
    #     with open("dataset/payrolls_json/payroll_5.json", 'r', encoding="utf-8") as f:
    #         dati = json.load(f)
    # except FileNotFoundError:
    #     print("Errore: file JSON non trovato.")
    #     return
    # except json.JSONDecodeError:
    #     print("Errore: formato JSON non valido.")
    #     return

    # === Connessione al database ===
    try:
        with psycopg2.connect(
            dbname="cedolini_db",
            user="postgres",
            password="postgres",
            host="localhost",
            port="5433"
        ) as conn:
            with conn.cursor() as cur:
                print("Connessione al database riuscita.")

                # === Inserisci Dipendente e Azienda ===
                inserisci_dipendente_e_azienda(cur, dati)
                print("Inseriti dati anagrafici di dipendente e azienda.")

                # === Inserisci Cedolino ===
                cedolino_id = inserisci_cedolino(cur, dati)
                print(f"Cedolino inserito (ID: {cedolino_id})")

                # === Inserisci presenze giornaliere ===
                for giorno_ore in dati.get("lista_gorni_ore_lavorate", []):
                    if len(giorno_ore) < 2:
                        continue  # salta righe incomplete
                    presenza = {
                        "giorno": giorno_ore[0],
                        "ore_ordinarie": giorno_ore[1],
                    }
                    inserisci_presenza(cur, cedolino_id, presenza)
                print("Inserite presenze giornaliere.")

                # === Inserisci voci retributive ===
                for voce in dati.get("voci_variabili", []):
                    inserisci_voce(cur, cedolino_id, voce)
                print("Inserite voci retributive.")

                # === Inserisci ratei ===
                for rateo in estrai_ratei_da_json(dati.get("ratei", {})):
                    inserisci_rateo(cur, cedolino_id, rateo)
                print("Inseriti ratei.")

                # Commit finale — salviamo davvero nel DB
                conn.commit()
                print("\nTutti i dati sono stati salvati correttamente nel database.")

    except Exception as e:
        print(f"Errore durante l'inserimento dei dati nel DB: {e}")
        raise

    # except psycopg2.Error as e:
    #     print(f"Errore nel database: {e}")
    #     if 'conn' in locals():
    #         conn.rollback()
    #         print("Rollback automatico eseguito per sicurezza.")
    # finally:
    #     print("Connessione chiusa.")


if __name__ == "__main__":
    salvataggio_su_db()
