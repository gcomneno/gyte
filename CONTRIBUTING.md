# Contributing to GYTE

Grazie per l’interesse! GYTE accetta contributi su CLI, pipeline, provider, test e documentazione.

## Setup rapido (sviluppo)

Requisiti:
- Python (vedi `pyproject.toml`)
- `git`

Esempio di setup locale:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
pip install -e ".[dev]"
```

### Quality gates (prima di aprire una PR)
GYTE usa CI con lint + test.

ruff check .
pytest

Se tocchi la CLI o i provider:
- aggiungi test quando sensato
- mantieni i comandi “umani” (UX prima della magia)

### Dipendenza yt-dlp nei controlli

- Il check richiesto **Shellcheck + smoke (deterministic)** usa la versione
  e l'hash del wheel ufficiale definiti in
  [`.github/requirements/yt-dlp-ci.txt`](.github/requirements/yt-dlp-ci.txt).
  Il log di installazione stampa `Supported yt-dlp:`. Per aggiornare il
  supporto, approva una PR che aggiorni versione e hash PyPI insieme e superi
  lo smoke offline; gli aggiornamenti upstream non cambiano questa baseline.
- **GYTE upstream compatibility (latest)** è un canary osservativo, **non
  richiesto per il merge**. Risolve la release stabile corrente di PyPI
  indipendentemente dal pin, stampa `Upstream yt-dlp:` e verifica i metadati
  di un fixture locale. Non scarica media e non consulta YouTube. Una
  mancata risoluzione o un contratto diverso fa fallire il canary visibilmente,
  senza far fallire il check richiesto. Parte ogni martedì alle 07:17 UTC,
  manualmente oppure su PR che modificano il canary o il suo test.
- Il workflow manuale **yt-dlp dry-run** per YouTube resta separato; non fa
  parte di questi due controlli.

### Policy `pip-audit`

- Il check richiesto **Shellcheck + smoke (deterministic)** verifica con
  `pip-audit` solo la baseline supportata: l'unico pacchetto e relativo hash in
  [`.github/requirements/yt-dlp-ci.txt`](.github/requirements/yt-dlp-ci.txt).
  Non risolve dipendenze aggiuntive, non aggiorna pacchetti e non usa la
  versione del canary.
- Ogni avviso riportato per questa baseline blocca il check, indipendentemente
  da gravità e disponibilità di una correzione. Il log indica pacchetto,
  versione e identificativo. Un avviso non prova che il codice sia sfruttabile
  in GYTE: per falsi positivi o casi non applicabili si verifica e si documenta
  il caso con l'advisory a monte; non sono supportate eccezioni silenziose o
  esenzioni generiche. Il check resta bloccato finché il dato o il pin non è
  corretto con una PR verificata.
- Un errore del servizio/scanner, un timeout o una verifica incompleta
  bloccano senza essere presentati come una vulnerabilità. Verifica
  la fonte upstream e ripeti il controllo quando è di nuovo disponibile.
- **GYTE optional AI dependency audit (observational)** controlla
  `requirements-optional.txt` separatamente, ogni martedì alle 07:37 UTC
  o manualmente. Il suo esito resta visibile ma non è richiesto per il merge;
  un problema nel set AI non modifica la baseline supportata.

## Tipi di contributi benvenuti
- Bugfix riproducibili
- Nuovi provider / miglioramenti pipeline
- Test e CI
- Docs ed esempi CLI

## Linee guida
- PR piccole e focalizzate
- Niente credenziali, token o dati sensibili
- Mantieni separazione netta dei provider
- Aggiorna README se cambi API/CLI

## Licenza
Contribuendo accetti la licenza del progetto.
