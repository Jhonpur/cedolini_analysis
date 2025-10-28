"""
Sistema di regole per la validazione automatica dei cedolini secondo CCNL Terziario Confcommercio.
Ogni regola è una funzione che prende il JSON del cedolino e restituisce una lista di errori trovati.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class Severity(Enum):
    """Livello di gravità dell'errore rilevato"""
    CRITICAL = "critical"  # Errore grave che richiede correzione immediata (rosso)
    WARNING = "warning"    # Anomalia da verificare (giallo)
    INFO = "info"         # Informazione o suggerimento (verde)


@dataclass
class ValidationError:
    """Rappresenta un errore o anomalia rilevata nel cedolino"""
    codice_voce: str
    descrizione_voce: str
    severity: Severity
    messaggio: str
    valore_trovato: Any
    valore_atteso: Any
    campo_errato: str
    regola_violata: str
    
    def to_dict(self) -> dict:
        return {
            "codice_voce": self.codice_voce,
            "descrizione_voce": self.descrizione_voce,
            "severity": self.severity.value,
            "messaggio": self.messaggio,
            "valore_trovato": str(self.valore_trovato),
            "valore_atteso": str(self.valore_atteso),
            "campo_errato": self.campo_errato,
            "regola_violata": self.regola_violata
        }


def trova_voce(voci: List[Dict], codice: str) -> Optional[Dict]:
    """Trova una voce specifica nelle voci variabili del cedolino"""
    for voce in voci:
        if voce.get("codice") == codice:
            return voce
    return None


def get_valore_numerico(voce: Dict, campo: str) -> Optional[float]:
    """Estrae un valore numerico da un campo, gestendo stringhe e None"""
    valore = voce.get(campo)
    if valore is None or valore == "":
        return None
    try:
        # Rimuovi eventuali simboli di valuta o spazi
        if isinstance(valore, str):
            valore = valore.replace("€", "").replace(",", ".").strip()
        return float(valore)
    except (ValueError, TypeError):
        return None


# ============================================================================
# REGOLE DI VALIDAZIONE - CCNL TERZIARIO CONFCOMMERCIO
# ============================================================================

def check_fondo_est(payroll_json: Dict) -> List[ValidationError]:
    """
    Regola: Il contributo al Fondo EST deve essere sempre 2,00 € mensili a carico dipendente.
    Codice voce: Z31000
    """
    errori = []
    voci = payroll_json.get("voci_variabili", [])
    voce_est = trova_voce(voci, "Z31000")
    
    if voce_est:
        importo_trattenuto = get_valore_numerico(voce_est, "trattenute")
        
        if importo_trattenuto is None:
            errori.append(ValidationError(
                codice_voce="Z31000",
                descrizione_voce="Contributo Fondo EST",
                severity=Severity.CRITICAL,
                messaggio="Fondo EST presente ma importo trattenuto non leggibile",
                valore_trovato="Non disponibile",
                valore_atteso="2.00 €",
                campo_errato="trattenute",
                regola_violata="CCNL Terziario - Art. Fondo EST"
            ))
        elif round(importo_trattenuto, 2) != 2.00:
            errori.append(ValidationError(
                codice_voce="Z31000",
                descrizione_voce="Contributo Fondo EST",
                severity=Severity.CRITICAL,
                messaggio=f"Importo Fondo EST errato: trattenuto {importo_trattenuto}€ invece di 2,00€",
                valore_trovato=f"{importo_trattenuto:.2f} €",
                valore_atteso="2.00 €",
                campo_errato="trattenute",
                regola_violata="CCNL Terziario - Art. Fondo EST"
            ))
    
    return errori


def check_quas_dipendente(payroll_json: Dict) -> List[ValidationError]:
    """
    Regola: Il contributo QU.A.S. (Quadri Aziende Terziario) spetta SOLO ai Quadri.
    Codice voce: Z31141 (trattenuta dipendente) / Z31140 (quota azienda)
    """
    errori = []
    voci = payroll_json.get("voci_variabili", [])
    tipo_livello = payroll_json.get("tipo_livello", "").strip()
    
    # Normalizza il livello (potrebbero esserci variazioni nella scrittura)
    is_quadro = tipo_livello.upper() in ["QUADRO", "QUADRI", "Q"]
    
    voce_quas_dip = trova_voce(voci, "Z31141")
    voce_quas_az = trova_voce(voci, "Z31140")
    
    # Se c'è QU.A.S. ma il dipendente non è un Quadro, è un errore
    if not is_quadro and (voce_quas_dip or voce_quas_az):
        descrizione = "QU.A.S. Dipendente" if voce_quas_dip else "QU.A.S. Azienda"
        codice = "Z31141" if voce_quas_dip else "Z31140"
        
        errori.append(ValidationError(
            codice_voce=codice,
            descrizione_voce=descrizione,
            severity=Severity.CRITICAL,
            messaggio=f"Contributo QU.A.S. presente ma il dipendente ha livello '{tipo_livello}' (spetta solo ai Quadri)",
            valore_trovato=f"Presente (livello: {tipo_livello})",
            valore_atteso="Non dovuto (solo per Quadri)",
            campo_errato="presenza_voce",
            regola_violata="CCNL Terziario - Art. Quadri Dirigenti"
        ))
    
    return errori


def check_contributo_negri(payroll_json: Dict) -> List[ValidationError]:
    """
    Regola: Il contributo Fondo Negri spetta SOLO ai Dirigenti, non ad altre categorie.
    Codici voce comuni: potrebbero variare, tipicamente iniziano con "NEGRI" o codici specifici
    """
    errori = []
    voci = payroll_json.get("voci_variabili", [])
    tipo_contratto = payroll_json.get("tipo_contratto", "").strip()
    
    # Normalizza il livello
    is_dirigente = tipo_contratto.upper() in ["DIRIGENTE", "DIRIGENTI", "DIR"]
    
    # Cerca voci che contengono "NEGRI" nella descrizione o nel codice
    for voce in voci:
        codice = str(voce.get("codice", "") or "").strip()
        descrizione = str(voce.get("descrizione", "") or "").strip()
        
        if "NEGRI" in codice.upper() or "NEGRI" in descrizione.upper():
            if not is_dirigente:
                errori.append(ValidationError(
                    codice_voce=codice,
                    descrizione_voce=descrizione,
                    severity=Severity.CRITICAL,
                    messaggio=f"Contributo Fondo Negri presente ma il dipendente ha contratto '{tipo_contratto}' (spetta solo ai Dirigenti)",
                    valore_trovato=f"Presente (contratto: {tipo_contratto})",
                    valore_atteso="Non dovuto (solo per Dirigenti)",
                    campo_errato="presenza_voce",
                    regola_violata="CCNL Terziario - Art. Dirigenti"
                ))
    
    return errori


def check_detrazioni_fiscali(payroll_json: Dict) -> List[ValidationError]:
    """
    Regola: Verifica la correttezza delle detrazioni fiscali secondo normativa vigente.
    In particolare, controlla la detrazione ulteriore L.207/24 (Bonus IRPEF)
    Codice voce: F02801
    """
    errori = []
    voci = payroll_json.get("voci_variabili", [])
    
    # Recupera dati fiscali
    imponibile_irpef = payroll_json.get("imponibile_irpef")
    retribuzione_lorda = payroll_json.get("retribuzione_lorda")
    
    voce_detrazione = trova_voce(voci, "F02801")
    
    if voce_detrazione:
        importo_detrazione = get_valore_numerico(voce_detrazione, "competenze")
        
        # La detrazione L.207/24 (Bonus Renzi aggiornato) spetta per redditi fino a 28.000€ annui
        # Verifica base: se presente, dovrebbe essere coerente con l'imponibile
        if importo_detrazione and imponibile_irpef:
            try:
                imponibile_irpef_val = float(str(imponibile_irpef).replace(",", "."))
                
                # Se l'imponibile mensile è molto alto, la detrazione potrebbe non spettare
                # (questo è un controllo semplificato, andrebbero considerati anche mesi precedenti)
                if imponibile_irpef_val > 2500:  # Circa 30.000€ annui
                    errori.append(ValidationError(
                        codice_voce="F02801",
                        descrizione_voce="Ulteriore detrazione L.207/24",
                        severity=Severity.WARNING,
                        messaggio=f"Detrazione L.207/24 presente con imponibile IRPEF mensile elevato ({imponibile_irpef_val:.2f}€). Verificare spettanza annuale.",
                        valore_trovato=f"{importo_detrazione:.2f} €",
                        valore_atteso="Verifica necessaria",
                        campo_errato="competenze",
                        regola_violata="L. 207/2024 - Detrazioni fiscali"
                    ))
            except (ValueError, TypeError):
                pass
    
    return errori


def check_coerenza_imponibili(payroll_json: Dict) -> List[ValidationError]:
    """
    Regola: Verifica la coerenza tra i vari imponibili (IRPEF, INPS, TFR).
    Normalmente dovrebbero essere uguali o molto simili, salvo casi particolari.
    """
    errori = []
    
    try:
        imponibile_irpef = payroll_json.get("imponibile_irpef")
        imponibile_inps = payroll_json.get("imponibile_inps")
        imponibile_tfr = payroll_json.get("imponibile_tfr")
        
        if imponibile_irpef and imponibile_inps:
            irpef_val = float(str(imponibile_irpef).replace(",", "."))
            inps_val = float(str(imponibile_inps).replace(",", "."))
            
            # Tolleranza del 5% per differenze legittime
            diff_percentuale = abs(irpef_val - inps_val) / max(irpef_val, inps_val) * 100
            
            if diff_percentuale > 5:
                errori.append(ValidationError(
                    codice_voce="IMPONIBILI",
                    descrizione_voce="Verifica coerenza imponibili",
                    severity=Severity.WARNING,
                    messaggio=f"Differenza significativa tra imponibile IRPEF ({irpef_val:.2f}€) e INPS ({inps_val:.2f}€): {diff_percentuale:.1f}%",
                    valore_trovato=f"IRPEF: {irpef_val:.2f} / INPS: {inps_val:.2f}",
                    valore_atteso="Valori simili (diff < 5%)",
                    campo_errato="imponibili",
                    regola_violata="Coerenza dati fiscali/contributivi"
                ))
    except (ValueError, TypeError, ZeroDivisionError):
        pass
    
    return errori


# def check_totale_trattenute(payroll_json: Dict) -> List[ValidationError]:
#     """
#     Regola: Verifica che la somma delle trattenute corrisponda al totale trattenute dichiarato.
#     """
#     errori = []
#     voci = payroll_json.get("voci_variabili", [])
#     totale_trattenute_dichiarato = payroll_json.get("totale_trattenute")
    
#     if not totale_trattenute_dichiarato:
#         return errori
    
#     try:
#         totale_dichiarato = float(str(totale_trattenute_dichiarato).replace(",", "."))
        
#         # Somma tutte le trattenute dalle voci variabili
#         somma_trattenute = 0.0
#         for voce in voci:
#             trattenuta = get_valore_numerico(voce, "trattenute")
#             if trattenuta:
#                 somma_trattenute += trattenuta
        
#         # Tolleranza di 0.50€ per arrotondamenti
#         diff = abs(totale_dichiarato - somma_trattenute)
        
#         if diff > 0.50:
#             errori.append(ValidationError(
#                 codice_voce="TOT_TRATT",
#                 descrizione_voce="Totale trattenute",
#                 severity=Severity.CRITICAL,
#                 messaggio=f"Discrepanza nel totale trattenute: dichiarato {totale_dichiarato:.2f}€, calcolato {somma_trattenute:.2f}€ (diff: {diff:.2f}€)",
#                 valore_trovato=f"{somma_trattenute:.2f} €",
#                 valore_atteso=f"{totale_dichiarato:.2f} €",
#                 campo_errato="totale_trattenute",
#                 regola_violata="Coerenza matematica"
#             ))
#     except (ValueError, TypeError):
#         pass
    
#     return errori


def check_netto_busta(payroll_json: Dict) -> List[ValidationError]:
    """
    Regola: Verifica che Netto in busta = Retribuzione lorda - Totale trattenute.
    """
    errori = []
    
    try:
        retribuzione_lorda = payroll_json.get("retribuzione_lorda")
        totale_trattenute = payroll_json.get("totale_trattenute")
        netto_busta = payroll_json.get("netto_in_busta")
        
        if retribuzione_lorda and totale_trattenute and netto_busta:
            lorda = float(str(retribuzione_lorda).replace(",", "."))
            trattenute = float(str(totale_trattenute).replace(",", "."))
            netto = float(str(netto_busta).replace(",", "."))
            
            netto_calcolato = lorda - trattenute
            diff = abs(netto - netto_calcolato)
            
            # Tolleranza di 0.50€ per arrotondamenti
            if diff > 0.50:
                errori.append(ValidationError(
                    codice_voce="NETTO",
                    descrizione_voce="Netto in busta",
                    severity=Severity.CRITICAL,
                    messaggio=f"Errore nel calcolo del netto: dichiarato {netto:.2f}€, dovrebbe essere {netto_calcolato:.2f}€ (diff: {diff:.2f}€)",
                    valore_trovato=f"{netto:.2f} €",
                    valore_atteso=f"{netto_calcolato:.2f} €",
                    campo_errato="netto_in_busta",
                    regola_violata="Formula: Lorda - Trattenute = Netto"
                ))
    except (ValueError, TypeError):
        pass
    
    return errori


# ============================================================================
# FUNZIONE PRINCIPALE DI VALIDAZIONE
# ============================================================================

def validate_payroll(payroll_json: Dict) -> Dict[str, Any]:
    """
    Esegue tutte le regole di validazione sul cedolino e restituisce un report completo.
    
    Args:
        payroll_json: Dizionario con i dati del cedolino (formato JSON estratto)
    
    Returns:
        Dizionario con:
        - errori_trovati: lista di tutti gli errori rilevati
        - score: punteggio da 0 a 1 (1 = perfetto, 0 = molti errori critici)
        - severity_summary: conteggio errori per gravità
        - sentiment: valutazione generale (positivo/neutro/negativo)
    """
    
    # Lista di tutte le funzioni di validazione
    regole = [
        check_fondo_est,
        check_quas_dipendente,
        check_contributo_negri,
        check_detrazioni_fiscali,
        check_coerenza_imponibili,
        # check_totale_trattenute,
        check_netto_busta
    ]
    
    # Esegui tutte le regole
    tutti_errori = []
    for regola in regole:
        try:
            errori_regola = regola(payroll_json)
            tutti_errori.extend(errori_regola)
        except Exception as e:
            # Se una regola fallisce, logga ma continua con le altre
            print(f"Errore nell'esecuzione della regola {regola.__name__}: {e}")
    
    # Conta errori per severità
    critical_count = sum(1 for e in tutti_errori if e.severity == Severity.CRITICAL)
    warning_count = sum(1 for e in tutti_errori if e.severity == Severity.WARNING)
    info_count = sum(1 for e in tutti_errori if e.severity == Severity.INFO)
    
    # Calcola score (penalizza molto i critical, meno i warning)
    # Score va da 0 (pessimo) a 1 (perfetto)
    penalita = (critical_count * 0.3) + (warning_count * 0.1) + (info_count * 0.02)
    score = max(0.0, 1.0 - penalita)
    
    # Determina sentiment in base allo score
    if score >= 0.9:
        sentiment = "positivo"
        sentiment_message = "Cedolino corretto o con anomalie minime"
    elif score >= 0.6:
        sentiment = "neutro"
        sentiment_message = "Cedolino con alcune anomalie da verificare"
    else:
        sentiment = "negativo"
        sentiment_message = "Cedolino con errori significativi che richiedono correzione"
    
    return {
        "errori_trovati": [e.to_dict() for e in tutti_errori],
        "score": round(score, 2),
        "severity_summary": {
            "critical": critical_count,
            "warning": warning_count,
            "info": info_count,
            "totale": len(tutti_errori)
        },
        "sentiment": sentiment,
        "sentiment_message": sentiment_message,
        "validazione_completa": True
    }
