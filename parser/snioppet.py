import re

def to_float(val):
    if val is None:
        return None

    s = str(val).strip()

    # Se ci sono lettere, lascia stare
    if re.search(r"[a-zA-Z]", s):
        return s

    # Se il valore è tra parentesi → è negativo
    is_negative = False
    if "(" in s and ")" in s:
        is_negative = True
        s = s.replace("(", "").replace(")", "").strip()

    # Pulisce eventuali punti migliaia
    s = s.replace(".", "").replace(",", ".")

    try:
        value = float(s)
    except ValueError:
        return val  # ritorna la stringa originale se non convertibile

    # Applica segno negativo se necessario
    if is_negative:
        value = -value

    return value

test_values = ["12,00", "(12,00)", "1.234,56", "(1.234,56)", "ABC"]

for t in test_values:
    print(f"{t} → {to_float(t)}")
