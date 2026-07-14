# Analisi dati vendite 2024

## Problemi trovati nei dati e come li ho risolti

### 1. Date scritte in formati diversi

Nel CSV le date erano scritte in tre modi diversi:

- La maggior parte: `2024-11-23` (formato ISO)
- Riga 16: `03/02/2024` (formato italiano)
- Riga 69: `13-10-2024` (formato italiano con trattini)

**Soluzione:** Ho scritto un ciclo che prova tre formati diversi (`%Y-%m-%d`, `%d/%m/%Y`, `%d-%m-%Y`) con `datetime.strptime()`. Appena uno funziona, tengo quello. Poi normalizzo tutto in `YYYY-MM-DD`.

---

### 2. Nomi degli agenti con maiuscole/minuscole sbagliate

- Riga 35: `rossi marco` (tutto minuscolo) → sistemato in `Rossi Marco`
- Riga 91: `BIANCHI LAURA` (tutto maiuscolo) → sistemato in `Bianchi Laura`

**Soluzione:** Usato `.title()` di Python, che trasforma automaticamente in "Prima Lettera Maiuscola".

---

### 3. Codice agente in conflitto con il nome (problema serio)

In due righe il codice agente non corrispondeva al nome scritto:

| Riga | Codice | Nome scritto | Nome corretto (dal codice) |
|------|--------|-------------|---------------------------|
| 35 | AG002 | Rossi Marco | Bianchi Laura |
| 91 | AG005 | Bianchi Laura | Marino Luca |

Sembra che i nomi siano stati scambiati tra le due righe per errore.

**Soluzione:** Mi sono fidato del codice agente (identificativo univoco) e ho ignorato il campo nome quando era in conflitto. Ho creato una mappa fissa:

```
AG001 → Rossi Marco
AG002 → Bianchi Laura
AG003 → Ferrari Giovanni
AG004 → Conti Sara
AG005 → Marino Luca
```

---

### 4. Quantità e totale vuoti

Riga 122 (ORD1120): quantità e totale sono vuoti, c'è solo il prezzo unitario (76,98 €).

**Soluzione:** Non potendo calcolare il totale senza quantità, ho messo 0 €. Ho tenuto l'ordine nelle statistiche per non perdere dati.

---

### 5. Cliente mancante

Riga 157 (ORD1155): codice_cliente e nome_cliente sono entrambi vuoti.

**Soluzione:** Ordine processato per i totali prodotto/agente, escluso dall'analisi clienti.

---

## Come ho lavorato

- Linguaggio: **Python 3**
- Librerie usate: solo `csv`, `datetime`, `collections.defaultdict` (niente pandas)
- Motivo: i dati sono pochi (200 righe), così si vede tutta la logica

Procedimento:

```
1. Leggo il CSV riga per riga
2. Pulisco ogni campo (date, nomi, spazi, valori mancanti)
3. Segnalo ogni problema trovato
4. Aggrego i dati per le 4 domande
5. Stampo il report
```

Il codice è in `analisi.py` e si esegue con:

```
python3 analisi.py
```
