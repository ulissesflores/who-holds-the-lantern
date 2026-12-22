<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# Contribuire

[English](../../CONTRIBUTING.md) · [Português (Brasil)](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md) · **Italiano** · [עברית](CONTRIBUTING.he.md)

Questo repository accompagna una valutazione conclusa. Le sue pre-registrazioni, gli output, il codice che è stato eseguito e
i timbri temporali sono congelati: i loro hash sono stati registrati e timbrati, quindi questi file non vengono modificati,
spostati né riformattati. In pratica:

- **Gli errori in un file congelato** non si correggono sul posto. Vengono elencati, con data, in `data/ERRATA.md`, con la
  loro conseguenza. Se ne trovi uno, apri una issue che citi il file, la riga e che cosa non va.
- **Le analisi nuove** non cambiano un verdetto registrato. Stanno in un documento separato e datato e, se servono codice,
  in file nuovi etichettati come post hoc, come `scripts/table7_contrasts.py` e `code/lantern/kit.py`.
- **Le correzioni e le estensioni degli strumenti** (`run_all.py`, `make_provenance.py`, `verify_trail.py`, test, CI,
  documentazione) sono benvenute come pull request.

Il ramo `main` accetta modifiche solo tramite pull request: i controlli di CI `verify (3.11)`, `verify (3.12)` e `lint`
devono passare su un ramo aggiornato rispetto a `main`, i commit sono firmati e l'unione avviene con squash (ADR 0015). La CI
installa i pacchetti per hash da `.github/requirements/`; una pull request che cambia una dipendenza rigenera quei file con il
comando indicato nella loro intestazione.

Prima di aprire una pull request, dalla radice del repository:

```bash
uv run --project . --python 3.12 --extra dev python run_all.py     # deve terminare con "provenance verified"
uvx ruff check . && uvx ruff format --check .
uvx interrogate -f 100 code scripts tests run_all.py make_provenance.py verify_trail.py
uvx --from "reuse[charset-normalizer]" reuse lint
```

Ogni modifica a `code/`, `scripts/`, `tests/`, `data/`, `colab/`, `timestamps/`, `bundles/` o `output/` cambia il
`chain_hash`; lo ricalcola chi mantiene il repository con `python make_provenance.py` nella versione che accetta la modifica. I nuovi
file Python portano l'intestazione SPDX e un docstring di modulo in stile numpy, e ogni funzione un docstring in stile numpy.

**Politica dei test.** Una funzionalità nuova di rilievo arriva con i test nella stessa pull request: un modulo, script o
numero pubblicato nuovo riceve un file `tests/test_*.py` (o nuovi casi in quello esistente) che la suite automatica esegue, e
la CI blocca l'unione se fallisce. I test di un numero pubblicato verificano il valore registrato in `data/paper_numbers.json`.

I rapporti di riproduzione valgono quanto le correzioni: se `run_all.py` fallisce sulla tua macchina, indica quale
piattaforma e quali versioni di Python e delle librerie hai usato e incolla la riga che è fallita.

La partecipazione è regolata dal [Codice di Condotta](CODE_OF_CONDUCT.it.md).
