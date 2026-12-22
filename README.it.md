<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-it-dark.svg">
  <img src="assets/brand/banner-it-light.svg" width="100%" alt="Chi regge la lanterna? Che cosa dimostra il teorema platonico di Balestriero e LeCun, e che cosa le ombre non mostrano. Il teorema è corretto e condizionale: la convergenza che promette misura, in parte, chi definisce le coppie, chi descrive la scena e dove si legge la rappresentazione.">
</picture>

<h3>Il teorema è corretto e condizionale: la convergenza che promette misura, in parte, chi definisce le coppie, chi descrive la scena e dove si legge la rappresentazione.</h3>

[![code license: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![documents: CC BY 4.0](https://img.shields.io/badge/documents-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![tests](https://img.shields.io/badge/tests-664_passed,_4_skipped-brightgreen.svg)](tests/)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-blueviolet.svg)](output/hash-chain.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/who-holds-the-lantern/blob/main/colab/replication.ipynb)
[![CI](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/who-holds-the-lantern/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/who-holds-the-lantern)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18452/badge)](https://www.bestpractices.dev/projects/18452)

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · **Italiano** · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-it-dark.svg">
  <img src="assets/brand/findings-it-light.svg" width="100%" alt="Quattro risultati. Studio 2b: una formula chiusa, congelata prima dell'addestramento, ha previsto il disaccordo tra modalità in 94 su 96 celle informative. Studio 7: tre codificatori di testo congelati individuano sottospazi diversi dello stesso abbinamento di didascalie, R da ,224 a ,437 contro ,972 per caso, k = 32. Studio 4: leggere il modello del token successivo in [SEP] invece che per media porta l'R@1 da 13,9 a 22,0, contro 25,2 della JEPA con buone viste, D = 3,13 punti, inconcludente. Studio 5: 157 su 172 numeri ricalcolabili dell'articolo valutato coincidono.">
</picture>

Questo repository accompagna una valutazione di Balestriero e LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs" ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)), costruita sulla correzione di Li ([arXiv:2611.16182](https://arxiv.org/abs/2611.16182)). Otto studi sono stati registrati prima di essere eseguiti (Studi 1, 2, 2b, 2c, 3, 4, 5 e 7; lo Studio 6 è stato progettato e non eseguito), con marca temporale di OpenTimestamps e RFC 3161, e ogni passo è in una traccia di ricerca pubblica concatenata da hash. Un kit diagnostico post hoc ([`code/lantern/kit.py`](code/lantern/kit.py), [`docs/kit.md`](docs/kit.md)) esegue lo stesso censimento sui tuoi dati accoppiati.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img src="assets/demo/verify-light.gif" width="100%" alt="Registrazione del terminale: make_provenance.py --verify stampa il chain hash della versione sigillata, verify_trail.py termina con research trail verified e verify_paper_numbers.py termina con tutti i numeri dell'articolo che coincidono con il file congelato.">
</picture>

<p align="center"><sub>Riproduzione dei controlli che non richiedono download: il sigillo, la traccia di ricerca e i numeri dell'articolo (l'output del terminale è in inglese). Scritta con <a href="https://github.com/charmbracelet/vhs">vhs</a> in <a href="assets/demo/">assets/demo/</a>; registrata dopo il sigillo finale e registrata di nuovo dopo ogni nuovo sigillo.</sub></p>

> [!IMPORTANT]
> **Risultato.** Il teorema è corretto e condizionale. In mondi sintetici, una formula chiusa con previsioni congelate prima dell'addestramento ha indovinato il disaccordo tra modalità di codificatori lineari addestrati in 94 su 96 celle informative (Studio 2b).
>
> - Su didascalie reali, tre codificatori di testo congelati individuano sottospazi diversi dello stesso abbinamento di didascalie: R da ,224 a ,437 contro ,972 per caso, k = 32 (Studio 7).
> - Leggere il modello del token successivo in [SEP] invece che per media porta l'R@1 da 13,9 a 22,0, contro 25,2 della JEPA con buone viste; D = 3,13 punti, inconcludente secondo la regola registrata (Studio 4).
> - 157 dei 172 numeri ricalcolabili dell'articolo valutato coincidono se ricalcolati con le sue stesse grandezze (Studio 5).

## L'articolo

L'articolo, *Codex Hash Research Report 2026-11*, ha edizioni in portoghese (Brasile), inglese, spagnolo, italiano ed ebraico. Il PDF e il DOCX di ogni edizione sono in [`docs/paper/`](docs/paper/); ogni edizione ha il proprio DOI su Zenodo, e il pacchetto ha il DOI di concetto [10.5281/zenodo.25534302](https://doi.org/10.5281/zenodo.25534302). L'edizione di questo README: [PDF](docs/paper/paper-final-it.pdf).

| Edizione | Titolo | PDF |
| --- | --- | --- |
| **Italiano** | Chi regge la lanterna? Che cosa dimostra il teorema platonico di Balestriero e LeCun, e che cosa le ombre non mostrano | [PDF](docs/paper/paper-final-it.pdf) · [DOCX](docs/paper/paper-final-it.docx) · DOI [10.5281/zenodo.25534802](https://doi.org/10.5281/zenodo.25534802) |
| Inglese | Who Holds the Lantern? What Balestriero and LeCun's Platonic Theorem Proves, and What the Shadows Do Not Show | [PDF](docs/paper/paper-final-en.pdf) · [DOCX](docs/paper/paper-final-en.docx) · DOI [10.5281/zenodo.25534796](https://doi.org/10.5281/zenodo.25534796) |
| Portoghese (Brasile) | Quem segura a lanterna? O que o teorema platônico de Balestriero e LeCun prova, e o que as sombras não mostram | [PDF](docs/paper/paper-final.pdf) · [DOCX](docs/paper/paper-final.docx) · DOI [10.5281/zenodo.25534798](https://doi.org/10.5281/zenodo.25534798) |
| Spagnolo | ¿Quién sostiene la linterna? Lo que demuestra el teorema platónico de Balestriero y LeCun, y lo que las sombras no muestran | [PDF](docs/paper/paper-final-es.pdf) · [DOCX](docs/paper/paper-final-es.docx) · DOI [10.5281/zenodo.25534800](https://doi.org/10.5281/zenodo.25534800) |
| Ebraico | מי מחזיק בפנס? מה שהמשפט האפלטוני של Balestriero ושל LeCun מוכיח, ומה שהצללים אינם מראים | [PDF](docs/paper/paper-final-he.pdf) · [DOCX](docs/paper/paper-final-he.docx) · DOI [10.5281/zenodo.25534804](https://doi.org/10.5281/zenodo.25534804) |

## Che cosa contribuisce

1. Una spiegazione in forma chiusa di quanto due codificatori lineari di modalità diverse siano in disaccordo, verificata con previsioni congelate prima dell'addestramento (94 su 96 celle informative, Studio 2b), e una verifica di una spiegazione per operatore per codificatori flessibili in mondi sintetici (Studio 2c).
2. Un censimento dell'operatore delle coppie di didascalie su tre codificatori di testo congelati (Studio 7) e un audit della lettura della previsione del token successivo rispetto a un modello di testo a embedding congiunto (Studio 4): due punti in cui la convergenza promessa dal teorema dipende da scelte esterne al teorema.
3. Un registro che chiunque può controllare: preregistrazioni con marca temporale di OpenTimestamps e RFC 3161, una traccia di ricerca pubblica concatenata da hash, un chain hash SHA-256, 668 test che fissano le regole di decisione e ogni numero citato dall'articolo, e un kit diagnostico post hoc.

## In breve

| | |
| --- | --- |
| Che cos'è | Repository di accompagnamento di una valutazione di arXiv:2610.39302, costruita su arXiv:2611.16182; versione 1.0.0 |
| Studi | Otto, registrati prima di essere eseguiti: 1, 2, 2b, 2c, 3, 4, 5 e 7; lo Studio 6 è stato progettato e non eseguito ([`docs/findings.md`](docs/findings.md)) |
| Marche temporali | 17 prove OpenTimestamps (Bitcoin) e ricevute RFC 3161 (FreeTSA) sulle preregistrazioni e sulle teste della traccia di ricerca ([`timestamps/README.md`](timestamps/README.md)) |
| Decisioni | 16 registri di decisione architetturale ([`docs/adr/`](docs/adr/README.md)) |
| Test | 668 test fissano le regole di decisione e ogni numero citato dall'articolo |
| Riprodurre | Percorso 1: minuti su CPU, senza rete. Percorso 2: ore, e una GPU per lo Studio 4 ([`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)) |
| Ambiente | Python 3.11 o 3.12; l'ambiente esatto delle esecuzioni congelate è in [`requirements.lock`](requirements.lock) |
| Non distribuito | Immagini e didascalie di Flickr30k, pesi dei codificatori e il codice di origine (scaricati a revisioni fissate, vedi [`NOTICE`](NOTICE)) |

## Avvio rapido

Rideriva i file di decisione dagli output congelati, esegue i test, controlla i numeri dell'articolo e la traccia di ricerca e verifica il sigillo (nessun modello viene addestrato e non si usa la rete):

```bash
uv run --project . --python 3.12 --extra dev python run_all.py
```

oppure, senza `uv`, installa [`requirements.txt`](requirements.txt) ed esegui `python run_all.py`. Output atteso, abbreviato (i tempi variano; l'output è in inglese):

```text
== re-derive from frozen outputs (temporary directory)
  ok   Study 2 decision: identical bytes (output/study2/decision.json) [1s]
  ok   Study 2b decision: identical bytes (output/study2b/decision.json) [1s]
  ...
  ok   Study 2c predictions (slow): identical bytes (data/study2c_predictions.json) [210s]
== tests
664 passed, 4 skipped in 71s
== article numbers
hashes: 0 problem(s) in the source files and scripts
  ...
169 of 169 numbers match; 0 do not
== research trail
  ...
research trail verified
== verify seal
seal holds: chain_hash 2d8848de7fcf9ad18a64629afb559538b5497f89a09bd51c7c9bd2ade83c74c6
provenance verified
```

Su un altro sistema operativo o con un'altra libreria di algebra lineare alcune di queste righe riportano `bytes differ, ...` invece di `identical bytes`, e la riga dello Studio 2c conta i valori che differiscono nelle celle il cui intervallo spettrale è sotto il minimo della banda, che nessun verdetto legge; [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) riporta quanto misurato su Linux e perché nessuna decisione cambia (ADR 0014).

Le figure dell'articolo sono ridisegnate dai file congelati con [`scripts/make_figures.py`](scripts/make_figures.py), e le immagini di questa pagina con [`assets/brand/make_brand.py`](assets/brand/make_brand.py); entrambi richiedono `matplotlib` 3.11 o successivo, che non fa parte dell'ambiente congelato.

## Risultati

Ogni riga è letta dal file congelato dell'ultima colonna; [`docs/findings.md`](docs/findings.md) riporta i dettagli e i limiti. Lo Studio 6 è stato progettato e non eseguito.

| Studio | Domanda | Risultato | File congelato |
| --- | --- | --- | --- |
| 1 | La teoria dell'articolo si riproduce al commit fissato del codice di origine? | 37 su 37 casi di test del codice di origine passano; la differenza massima rispetto alle riderivazioni indipendenti è 5.3e-8 | `output/study1/` |
| 2 | Quale minimizzatore sceglie l'addestramento a gradiente? | Tutte e otto le combinazioni sono `faulty` (una cella di controllo fallisce) e la regola dell'80% è `undecidable` | `output/study2/decision.json` |
| 2b | Un ottimo in forma chiusa prevede codificatori lineari con rumore di osservazione? | `formula_verified`: 94 su 96 celle informative e 36 su 36 controlli negativi confermano | `output/study2b/decision.json` |
| 2c | Che cosa decide ciò che un codificatore flessibile impara da coppie dello stesso stato? | Cinque ipotesi confermate in mondi sintetici, una famiglia di codificatori; nulla si dice sulle modalità reali | `output/study2c/decision.json` |
| 3 | Qual è lo spettro del nucleo delle coppie di didascalie? (descrittivo) | 29.000 immagini e 145.000 didascalie di Flickr30k; nessun verdetto | `output/study3/results.json` |
| 4 | L'audit di lettura si replica? (GPU, tre semi) | D = 3,13 punti, `inconclusive` secondo le fasce registrate; l'audit del 10-NN reciproco si replica | `output/study4/decision.json` |
| 5 | I numeri citati nell'articolo seguono dalle sue stesse grandezze? | 172 su 185 voci sono ricalcolabili; 157 coincidono e 15 divergono (13 per arrotondamento, 2 senza spiegazione) | `output/study5/results.json` |
| 7 | Codificatori diversi individuano lo stesso sottospazio dell'abbinamento di didascalie? | `the encoder decides` a k = 32: R da ,224 a ,437 tra codificatori contro ,972 per caso | `output/study7/results.json` |

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig1-prediction-vs-measurement-it-dark.svg">
  <img src="output/figures/fig1-prediction-vs-measurement-it.svg" width="100%" alt="Figura 1: R previsto contro R misurato, in scala log-log, con la fascia di tolleranza registrata; 94 su 96 celle informative e 36 su 36 controlli confermano">
</picture></p>

La previsione in forma chiusa di R vale in 94 su 96 celle informative e in 36 su 36 controlli negativi; le due celle che non confermano stanno appena fuori dalla fascia di tolleranza registrata (Studio 2b).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig2-who-decides-it-dark.svg">
  <img src="output/figures/fig2-who-decides-it.svg" width="100%" alt="Figura 2: disaccordo tra semi contro rumore di osservazione in mondi lisci e senza struttura, e previsione contro misura tra modalità">
</picture></p>

(a) In mondi senza struttura il disaccordo tra semi all'estremo fedele va da ,578 a ,628 ed è minimo vicino al livello di rumore del massimo gap dell'operatore; (b) le celle tra modalità della fascia coincidono con la previsione dell'operatore in 30 su 30 (Studio 2c, sintetico).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig3-census-it-dark.svg">
  <img src="output/figures/fig3-census-it.svg" width="100%" alt="Figura 3: R tra metà a k = 32 e 128 contro un abbinamento permutato, e R tra i sottospazi di tre codificatori contro il caso">
</picture></p>

A k = 32 l'abbinamento di didascalie identifica un sottospazio in ciascuno di tre codificatori congelati (R tra metà circa ,04, contro circa ,71 con abbinamento permutato), e i sottospazi di codificatori diversi differiscono: R da ,224 a ,437 contro ,972 per caso (Studio 7).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig4-readout-it-dark.svg">
  <img src="output/figures/fig4-readout-it.svg" width="100%" alt="Figura 4: R@1 e 10-NN reciproco per seme per la JEPA con buone viste e il modello del token successivo letto in [SEP] o per media; D = 3,13 punti">
</picture></p>

Leggere il modello del token successivo in [SEP] lascia D = 3,13 punti alla JEPA con buone viste, inconcludente secondo la fascia registrata di 2,0 punti; G_s supera ,25 in ogni seme; l'audit del 10-NN reciproco si replica (Studio 4).

Le figure sono disegnate dai file congelati con [`scripts/make_figures.py`](scripts/make_figures.py) nelle cinque lingue di questa pagina, con l'affermazione di ciascuna nominata nello script e fissata da [`tests/test_figures.py`](tests/test_figures.py).

## Che cosa si afferma e che cosa no

**Affermato**

- La convergenza promessa dal teorema è condizionale: per codificatori lineari nei mondi sintetici registrati, una formula chiusa ha previsto il disaccordo tra modalità in 94 su 96 celle informative.
- Sull'abbinamento di didascalie di un dataset, tre codificatori di testo congelati individuano sottospazi diversi a k = 32 (R da ,224 a ,437, contro ,972 per caso).
- Leggere il modello del token successivo in [SEP] riduce la distanza dalla JEPA con buone viste a 3,13 punti; con tre semi la regola registrata è inconcludente.
- 157 dei 172 numeri ricalcolabili dell'articolo valutato coincidono; due divergenze non sono spiegate dall'arrotondamento.

**Non affermato**

- **Che il teorema sia sbagliato.** È riprodotto (Studio 1) e risulta corretto e condizionale.
- **Che i risultati si estendano a modalità reali o ad altre famiglie di codificatori.** Gli Studi 2b e 2c sono sintetici; lo Studio 2c copre una famiglia di codificatori.
- **Che le didascalie identifichino la loro immagine.** Il censimento dello Studio 7 non lo verifica e copre il lato testo di un dataset.
- **Che lo Studio 4 replichi o confuti l'audit di lettura dell'articolo.** Tre semi danno un test di bassa potenza e il verdetto registrato è `inconclusive`.
- **Niente del kit post hoc né dei contrasti sulla Tabella 7 stampata.** Sono etichettati come post hoc e nessuna affermazione si fonda su di essi.
- **Lo Studio 6.** È stato progettato e non eseguito.

**Congelato, non rieseguibile bit per bit**

- L'addestramento su GPU dello Studio 4 (ambiente A100 ospitato), gli stessi ambienti ospitati e i download di terzi a revisioni fissate.
- Le marche temporali: attestano date e non si possono rigenerare.
- Le matrici di embedding dello Studio 7 restano fuori dal repository; i loro hash sono in `output/study7/results.json`.

## Integrità

Un `chain_hash` SHA-256 sigilla il codice, i test, le evidenze congelate e i risultati congelati. Il `chain_hash` qui sotto è quello di questa versione (letto da [`output/provenance.json`](output/provenance.json)); cambia ogni volta che cambia un file sigillato.

```text
2d8848de7fcf9ad18a64629afb559538b5497f89a09bd51c7c9bd2ade83c74c6
```

```bash
python make_provenance.py --verify          # ricalcola il sigillo
shasum -a 256 -c output/SHA256SUMS.txt      # ogni file sigillato, con strumenti standard
python verify_trail.py                      # la traccia di ricerca pubblica
python verify_paper_numbers.py              # ogni numero dell'articolo, dal suo file congelato
```

`verify_trail.py` elenca anche i file del repository cambiati dalla loro ultima registrazione; l'elenco è informativo, e il comando termina con `research trail verified`. Il README, i documenti di `docs/` oltre alla traccia, le immagini e le registrazioni sono fuori dal sigillo. Per controllare tu stesso una marca temporale (il client `ots` è `pip install opentimestamps-client`; `ots verify` richiede un nodo Bitcoin o un block explorer):

```bash
cd timestamps
openssl ts -verify -in preregistration.sha256.tsr -queryfile preregistration.sha256.tsq \
  -CAfile freetsa-cacert.pem -untrusted freetsa-tsa.crt    # ultima riga: Verification: OK
ots info preregistration.sha256.ots                        # le attestazioni si elencano offline con `ots info`
ots verify preregistration.sha256.ots
```

Ciò che ogni marca sigilla è in [`timestamps/README.md`](timestamps/README.md); la traccia di ricerca è spiegata in [`docs/research-trail/README.md`](docs/research-trail/README.md).

## Documentazione

| Documento | A che cosa risponde |
| --- | --- |
| [`docs/findings.md`](docs/findings.md) | Che cosa ha trovato ogni studio, con il file di ogni numero |
| [`docs/adr/`](docs/adr/README.md) | Perché il repository è costruito così: sedici registri di decisione |
| [`docs/kit.md`](docs/kit.md) | Come eseguire il censimento delle didascalie sui tuoi dati (post hoc) |
| [`docs/code-reference.md`](docs/code-reference.md) | File per file: scopo, input e output del codice sigillato |
| [`docs/research-trail/`](docs/research-trail/README.md) | La proiezione pubblica della traccia di ricerca concatenata da hash |
| [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) | Che cosa si riesegue, che cosa no, e i due sigilli |
| [`timestamps/README.md`](timestamps/README.md) | Che cosa sigilla ogni marca temporale e come verificarla |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Come segnalare un errore o proporre una correzione |
| [`SECURITY.md`](SECURITY.md) | Come segnalare un problema di sicurezza |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | Le regole di partecipazione, in cinque lingue |

I documenti di `docs/`, le preregistrazioni e gli output congelati sono solo in inglese: un documento datato e un file congelato non si traducono.

## Struttura

```text
code/lantern/ il pacchetto: teoria, gli studi, il kit post hoc
scripts/      gli script che hanno eseguito ogni studio; figure come codice
tests/        regole di decisione e ogni numero dell'articolo, come asserzioni
data/         preregistrazioni, emendamenti, previsioni congelate, errata
output/       risultati congelati, il sigillo, le figure dell'articolo
timestamps/   prove OpenTimestamps e RFC 3161
bundles/      il codice che ha eseguito ogni esecuzione registrata, con hash precedente all'esecuzione
docs/         risultati, il kit, il riferimento del codice, registri di decisione, la traccia di ricerca
colab/        notebook di replicazione (si apre in Google Colab) e i notebook degli Studi 2 e 4
assets/       banner, schede, figure per pagine scure, il marchio del laboratorio, registrazioni del terminale
run_all.py, make_provenance.py, verify_trail.py, verify_paper_numbers.py
```

## Author

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores** — Codex Hash Research Laboratory (Codex Hash Ltda.)

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/Website-ulissesflores.com-1f6feb)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes%20CV-CNPq-0a7d3c)](http://lattes.cnpq.br/6905246706890561)

## Citazione

Cita l'articolo e il pacchetto separatamente, come segue: l'articolo con il DOI della sua edizione in inglese, il pacchetto con il suo DOI di concetto. [`CITATION.cff`](CITATION.cff) contiene i metadati di citazione in un formato che gli strumenti di citazione leggono.

```bibtex
@techreport{flores2026lanternarticle,
  author      = {Flores, Carlos Ulisses},
  title       = {Who Holds the Lantern? What Balestriero and LeCun's Platonic Theorem Proves, and What the Shadows Do Not Show},
  institution = {Codex Hash Research Laboratory},
  type        = {Codex Hash Research Report 2026-11},
  year        = {2026},
  doi         = {10.5281/zenodo.25534796},
  url         = {https://doi.org/10.5281/zenodo.25534796}
}

@software{flores2026lantern,
  author  = {Flores, Carlos Ulisses},
  title   = {Who Holds the Lantern? Replication package},
  year    = {2026},
  version = {1.0.0},
  doi     = {10.5281/zenodo.25534302},
  url     = {https://doi.org/10.5281/zenodo.25534302}
}
```

## Licenza

Codice sorgente sotto **Apache-2.0** ([`LICENSE`](LICENSE)); documenti, dati, figure e output congelati sotto **CC BY 4.0** ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt)). Il marchio del laboratorio in `assets/brand/` è fuori da entrambe le licenze. Materiale e termini di terzi sono in [`NOTICE`](NOTICE); [`REUSE.toml`](REUSE.toml) dichiara la politica file per file.

## Riferimenti di ancoraggio

- Articolo valutato: <https://arxiv.org/abs/2610.39302>
- Correzione su cui si fonda: <https://arxiv.org/abs/2611.16182>
- Codice di origine: <https://github.com/galilai-group/prh-proof>
- OpenTimestamps: <https://opentimestamps.org>
- FreeTSA (RFC 3161): <https://freetsa.org>
