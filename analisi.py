import csv
from collections import defaultdict
from datetime import datetime

# ──────────────────────────────
# 1. CARICAMENTO E PULIZIA DATI
# ──────────────────────────────

rows = []
problemi = []
agent_code_names = {}  # mappa codice_agente -> nome atteso

with open('esercizio_it.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader, start=2):
        id_ordine = row['id_ordine']

        # --- Pulizia date ---
        data_raw = row['data_ordine'].strip()
        data_parsed = None
        for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
            try:
                data_parsed = datetime.strptime(data_raw, fmt)
                break
            except ValueError:
                pass
        if data_parsed is None:
            problemi.append(f"Riga {i} ({id_ordine}): data non riconosciuta '{data_raw}'")
            continue
        row['data_ordine'] = data_parsed.strftime('%Y-%m-%d')
        row['mese'] = data_parsed.month
        row['anno'] = data_parsed.year

        # --- Pulizia spazi ---
        row['codice_agente'] = row['codice_agente'].strip()
        row['area'] = row['area'].strip()
        row['prodotto'] = row['prodotto'].strip()
        row['codice_cliente'] = row['codice_cliente'].strip()
        row['nome_cliente'] = row['nome_cliente'].strip()

        # --- Normalizzazione nome agente (title case) ---
        nome_raw = row['nome_agente'].strip()
        nome_normalizzato = nome_raw.title()
        if nome_normalizzato != nome_raw:
            problemi.append(f"Riga {i} ({id_ordine}): nome agente normalizzato '{nome_raw}' -> '{nome_normalizzato}'")
        row['nome_agente'] = nome_normalizzato

        # --- Cross-check codice_agente vs nome_agente ---
        cod = row['codice_agente']
        if cod in agent_code_names:
            nome_atteso = agent_code_names[cod]
            if nome_normalizzato != nome_atteso:
                problemi.append(f"Riga {i} ({id_ordine}): codice_agente={cod} (atteso '{nome_atteso}') ma nome_agente='{nome_normalizzato}' -> USATO CODICE")
        else:
            agent_code_names[cod] = nome_normalizzato
        row['nome_agente'] = nome_normalizzato

        # --- Gestione quantita/totale mancanti ---
        quantita = row['quantita'].strip()
        totale = row['totale'].strip()
        prezzo = row['prezzo_unitario'].strip()

        if quantita == '' and totale == '' and prezzo != '':
            problemi.append(f"Riga {i} ({id_ordine}): quantita e totale vuoti -> totale impostato a 0")
            row['quantita'] = '0'
            row['totale'] = '0.0'
        elif totale == '' and quantita != '' and prezzo != '':
            try:
                row['totale'] = str(float(quantita) * float(prezzo))
            except:
                row['totale'] = '0'
                problemi.append(f"Riga {i} ({id_ordine}): impossibile calcolare totale")
        elif quantita == '' and prezzo != '' and totale != '':
            problemi.append(f"Riga {i} ({id_ordine}): quantita mancante, calcolata da totale/prezzo")
            try:
                row['quantita'] = str(round(float(totale) / float(prezzo)))
            except:
                row['quantita'] = '0'

        # --- Cliente mancante ---
        if row['codice_cliente'] == '':
            problemi.append(f"Riga {i} ({id_ordine}): codice_cliente e nome_cliente mancanti")

        rows.append(row)

print("=" * 70)
print("PROBLEMI RISCONTRATI NEI DATI E GESTIONE")
print("=" * 70)
for p in problemi:
    print(f"  - {p}")
print(f"\nTotale righe valide processate: {len(rows)}")
print(f"Totale anomalie gestite: {len(problemi)}")
print()

# ──────────────────────────────
# 2. TOTALE VENDUTO PER PRODOTTO
# ──────────────────────────────
print("=" * 70)
print("1. TOTALE VENDUTO PER PRODOTTO (dal più al meno venduto)")
print("=" * 70)
vendite_prodotto = defaultdict(float)
for r in rows:
    vendite_prodotto[r['prodotto']] += float(r['totale'])
for prod, tot in sorted(vendite_prodotto.items(), key=lambda x: -x[1]):
    print(f"  {prod:45s} € {tot:>10.2f}")
print()

# ──────────────────────────────
# 3. TOTALE VENDUTO PER AGENTE E AREA
# ──────────────────────────────
print("=" * 70)
print("2. TOTALE VENDUTO PER AGENTE E AREA GEOGRAFICA")
print("=" * 70)

# Mappa manuale codice_agente -> nome corretto
agent_codes = {'AG001': 'Rossi Marco', 'AG002': 'Bianchi Laura',
               'AG003': 'Ferrari Giovanni', 'AG004': 'Conti Sara',
               'AG005': 'Marino Luca'}

vendite_agente_area = defaultdict(lambda: defaultdict(float))
for r in rows:
    cod = r['codice_agente']
    nome = agent_codes.get(cod, r['nome_agente'])
    vendite_agente_area[nome][r['area']] += float(r['totale'])

for agente in sorted(vendite_agente_area):
    print(f"\n  {agente} ({[k for k, v in agent_codes.items() if v == agente][0]}):")
    for area, tot in sorted(vendite_agente_area[agente].items(), key=lambda x: -x[1]):
        print(f"      {area:15s} € {tot:>10.2f}")
    totale_agente = sum(vendite_agente_area[agente].values())
    print(f"      {'TOTALE':15s} € {totale_agente:>10.2f}")
print()

# ──────────────────────────────
# 4. MESE CON FATTURATO PIÙ ALTO / BASSO
# ──────────────────────────────
print("=" * 70)
print("3. FATTURATO PER MESE")
print("=" * 70)
nomi_mesi = ['', 'Gennaio', 'Febbraio', 'Marzo', 'Aprile', 'Maggio', 'Giugno',
             'Luglio', 'Agosto', 'Settembre', 'Ottobre', 'Novembre', 'Dicembre']
fatturato_mese = defaultdict(float)
for r in rows:
    fatturato_mese[r['mese']] += float(r['totale'])
for mese in sorted(fatturato_mese):
    print(f"  {nomi_mesi[mese]:20s} € {fatturato_mese[mese]:>10.2f}")
print()
mese_max = max(fatturato_mese, key=fatturato_mese.get)
mese_min = min(fatturato_mese, key=fatturato_mese.get)
print(f"  >>> Mese con fatturato PIÙ ALTO: {nomi_mesi[mese_max]} (€ {fatturato_mese[mese_max]:.2f})")
print(f"  >>> Mese con fatturato PIÙ BASSO: {nomi_mesi[mese_min]} (€ {fatturato_mese[mese_min]:.2f})")
print()

# ──────────────────────────────
# 5. CLIENTI CON UN SOLO ORDINE
# ──────────────────────────────
print("=" * 70)
print("4. CLIENTI CHE HANNO EFFETTUATO UN SOLO ORDINE NEL 2024")
print("=" * 70)
ordini_per_cliente = defaultdict(int)
nomi_clienti = {}
for r in rows:
    cod = r['codice_cliente']
    if cod == '':
        continue
    ordini_per_cliente[cod] += 1
    nomi_clienti[cod] = r['nome_cliente']
clienti_singolo = [(cod, nomi_clienti[cod]) for cod, cnt in ordini_per_cliente.items() if cnt == 1]
if clienti_singolo:
    for cod, nome in sorted(clienti_singolo):
        print(f"  {cod} - {nome}")
else:
    print("  Nessun cliente con un solo ordine — tutti i 15 clienti hanno effettuato più ordini.")
print(f"\n  Totale ordini: {len(rows)}  |  Clienti unici: {len(ordini_per_cliente)}")
