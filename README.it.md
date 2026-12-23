<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-it-dark.svg">
  <img src="assets/brand/banner-it-light.svg" width="100%" alt="Chi regge la lanterna? Che cosa dimostra il teorema platonico di Balestriero e LeCun, e che cosa le ombre non mostrano. Otto studi registrati chiedono da che cosa dipende la convergenza promessa dal teorema: l'abbinamento, la geometria del rendering, il rumore di osservazione, il codificatore che legge le didascalie e dove si legge la rappresentazione.">
</picture>

<h3>Otto studi registrati chiedono da che cosa dipende la convergenza promessa dal teorema: l'abbinamento, la geometria del rendering, il rumore di osservazione, il codificatore che legge le didascalie e dove si legge la rappresentazione.</h3>

[![code license: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![documents: CC BY 4.0](https://img.shields.io/badge/documents-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![tests](https://img.shields.io/badge/tests-664_passed%2C_4_skipped-brightgreen.svg)](tests/)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-blueviolet.svg)](output/hash-chain.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/who-holds-the-lantern/blob/main/colab/replication.ipynb)
[![CI](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/who-holds-the-lantern/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/who-holds-the-lantern)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18452/badge)](https://www.bestpractices.dev/projects/18452)

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · **Italiano** · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-it-dark.svg">
  <img src="assets/brand/findings-it-light.svg" width="100%" alt="Quattro risultati. Studio 2b: previsioni congelate prima dell'addestramento superano la regola registrata in 94 su 96 celle informative; la parte tra modalità, da sola, vale in 95. Studio 7: tre codificatori di testo congelati individuano sottospazi diversi dello stesso abbinamento di didascalie, R da ,224 a ,437 contro ,972 per caso, k = 32. Studio 4: leggere il modello del token successivo in [SEP] invece che per media porta l'R@1 da 13,9 a 22,0, contro 25,2 della JEPA con buone viste, D = 3,13 punti, non conclusivo. Studio 5: 157 su 172 voci ricalcolabili dell'articolo valutato coincidono, quattro delle quali con dati che non stampa.">
</picture>

Questo repository accompagna una valutazione di Balestriero e LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs" ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)), costruita sulla correzione di Li ([arXiv:2611.16182](https://arxiv.org/abs/2611.16182)). Otto studi sono stati registrati prima di essere eseguiti (Studi 1, 2, 2b, 2c, 3, 4, 5 e 7; lo Studio 6 è stato progettato e non eseguito), con marca temporale di OpenTimestamps e RFC 3161, e la traccia di ricerca è pubblicata come proiezione concatenata da hash, in cui alcune voci mostrano solo il loro hash. Un kit diagnostico post hoc ([`code/lantern/kit.py`](code/lantern/kit.py), [`docs/kit.md`](docs/kit.md)) esegue lo stesso censimento sui tuoi dati accoppiati.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img src="assets/demo/verify-light.gif" width="100%" alt="Registrazione del terminale: make_provenance.py --verify stampa il chain hash della versione sigillata, verify_trail.py termina con research trail verified e verify_paper_numbers.py termina con 169 numeri elencati su 169 che coincidono con i loro file congelati.">
</picture>

<p align="center"><sub>Riproduzione dei controlli che non richiedono download: il sigillo, la traccia di ricerca e i numeri elencati (l'output del terminale è in inglese). Scritta con <a href="https://github.com/charmbracelet/vhs">vhs</a> in <a href="assets/demo/">assets/demo/</a>; registrata dopo il sigillo finale e registrata di nuovo dopo ogni nuovo sigillo.</sub></p>

> [!IMPORTANT]
> **Risultato.** In mondi sintetici, previsioni calcolate da un ottimo in forma chiusa e congelate prima dell'addestramento hanno riprodotto entro la tolleranza il disaccordo tra codificatori lineari di due modalità in 95 su 96 celle informative; 94 superano la regola registrata, che controlla anche due codificatori della stessa modalità (Studio 2b).
>
> - Lo Studio 2b è stato registrato dopo lo Studio 2, in cui una cella di controllo è fallita in tutte e otto le combinazioni.
> - Su un dataset di didascalie, tre codificatori di testo congelati individuano sottospazi diversi dello stesso abbinamento (Studio 7). La differenza registrata di R@1 tra un modello del token successivo e una JEPA non è conclusiva con tre semi (Studio 4).
> - Il repository ripete verifiche numeriche del teorema (Studio 1). Non lo dimostra né lo confuta.

L'articolo che presenta questi studi non è ancora pubblicato. Questa pagina descrive solo ciò che il repository contiene.

## Che cosa contribuisce

1. Una previsione di quanto due codificatori lineari di modalità diverse siano in disaccordo, calcolata da un ottimo in forma chiusa con rumore di valutazione simulato, congelata prima dell'addestramento e poi verificata (95 su 96 celle informative; 94 superano la regola congiunta, Studio 2b), e una verifica di una spiegazione per operatore per codificatori flessibili in mondi sintetici (Studio 2c).
2. Un censimento dell'operatore delle coppie di didascalie su tre codificatori di testo congelati (Studio 7) e un audit della lettura della previsione del token successivo rispetto a un modello di testo a embedding congiunto (Studio 4). Esaminano due scelte: il codificatore e la lettura.
3. Un registro che chiunque può controllare: preregistrazioni con marca temporale di OpenTimestamps e RFC 3161, una proiezione pubblica della traccia di ricerca concatenata da hash, un chain hash SHA-256, test delle regole di decisione e delle 169 voci di `data/paper_numbers.json`, e un kit diagnostico post hoc.

## In breve

| | |
| --- | --- |
| Che cos'è | Repository di accompagnamento di una valutazione di arXiv:2610.39302, costruita su arXiv:2611.16182; candidata al rilascio 1.0.0-rc1, [10.5281/zenodo.25534303](https://doi.org/10.5281/zenodo.25534303) |
| Studi | Otto, registrati prima di essere eseguiti: 1, 2, 2b, 2c, 3, 4, 5 e 7; lo Studio 6 è stato progettato e non eseguito ([`docs/findings.md`](docs/findings.md)) |
| Marche temporali | 17 prove OpenTimestamps (Bitcoin) e ricevute RFC 3161 (FreeTSA) sulle preregistrazioni e sulle teste della traccia di ricerca ([`timestamps/README.md`](timestamps/README.md)) |
| Decisioni | 17 registri di decisione architetturale ([`docs/adr/`](docs/adr/README.md)) |
| Test | 668 casi sulle regole di decisione e sulle 169 voci di `data/paper_numbers.json`; 4 sono saltati senza `matplotlib` |
| Riprodurre | Percorso 1: minuti su CPU, senza rete una volta installate le dipendenze. Percorso 2: ore, e una GPU per lo Studio 4 ([`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)) |
| Ambiente | Python 3.11 o 3.12; l'ambiente locale è fissato in [`requirements.lock`](requirements.lock); lo Studio 4 è stato eseguito in un ambiente ospitato, registrato in ogni `DONE.json` di `output/study4/registered/` |
| Non distribuito | Immagini e didascalie di Flickr30k, pesi dei codificatori e il codice di origine (vedi [`NOTICE`](NOTICE)) |

## Avvio rapido

Rideriva i file di decisione dagli output congelati, esegue i test, controlla i numeri elencati e la traccia di ricerca e verifica il sigillo. Nessun addestramento registrato viene ripetuto, ma i test addestrano piccoli modelli. La prima esecuzione scarica le dipendenze; i controlli non usano la rete:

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
seal holds: chain_hash f2d7ac9280a250da463a5e69d335131ea16b0fec76b15126a8a593e5f32c3b26
provenance verified
```

Su un altro sistema operativo o con un'altra libreria di algebra lineare alcune di queste righe riportano `bytes differ, ...` invece di `identical bytes`, e la riga dello Studio 2c conta i valori che differiscono nelle celle il cui intervallo spettrale è sotto il minimo della banda, che nessun verdetto legge; [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) riporta quanto misurato su Linux e perché nessuna decisione cambia (ADR 0014).

Le figure sono ridisegnate dai file congelati con [`scripts/make_figures.py`](scripts/make_figures.py), e le immagini di questa pagina con [`assets/brand/make_brand.py`](assets/brand/make_brand.py); entrambi richiedono `matplotlib` 3.11 o successivo, che non fa parte dell'ambiente congelato.

Il [notebook Colab](colab/replication.ipynb) punta al tag `v1.0.0`, che non esiste ancora; nella prima cella di codice imposta `REF` su `v1.0.0-rc1`.

## Risultati

Ogni riga è letta dal file congelato dell'ultima colonna; [`docs/findings.md`](docs/findings.md) riporta i dettagli e i limiti. Lo Studio 6 è stato progettato e non eseguito.

| Studio | Domanda | Risultato | File congelato |
| --- | --- | --- | --- |
| 1 | La teoria dell'articolo si riproduce al commit fissato del codice di origine? | 37 su 37 casi di test del codice di origine passano; la differenza massima rispetto alle riderivazioni indipendenti è 5.3e-8 | `output/study1/` |
| 2 | Quale minimizzatore sceglie l'addestramento a gradiente? | Tutte e otto le combinazioni sono `faulty` (una cella di controllo fallisce) e la regola dell'80% è `undecidable` | `output/study2/decision.json` |
| 2b | Un ottimo in forma chiusa prevede codificatori lineari con rumore di osservazione? | `formula_verified`: 94 su 96 celle informative e 36 su 36 controlli negativi superano la regola congiunta. Solo la parte tra modalità: 95 su 96. Celle descrittive, fuori dal verdetto: 22 su 24 | `output/study2b/decision.json` |
| 2c | Che cosa decide ciò che un codificatore flessibile impara da coppie dello stesso stato? | Cinque ipotesi confermate secondo le loro regole registrate (H5 in 5 mondi su 6), sintetico, una famiglia di codificatori; nulla si dice sulle modalità reali | `output/study2c/decision.json` |
| 3 | Qual è lo spettro del nucleo delle coppie di didascalie? (descrittivo) | 29.000 immagini e 145.000 didascalie di Flickr30k; nessun verdetto | `output/study3/results.json` |
| 4 | L'audit di lettura si replica? (GPU, tre semi) | D = 3,13 punti, `inconclusive` secondo le fasce registrate; l'audit del 10-NN reciproco si replica | `output/study4/decision.json` |
| 5 | I numeri citati nell'articolo seguono dalle sue stesse grandezze? | 172 su 185 voci sono ricalcolabili; 157 coincidono e 15 divergono (13 che i dati arrotondati possono spiegare, 2 che non possono). Quattro di quelle che coincidono usano dati che l'articolo non stampa | `output/study5/results.json` |
| 7 | Codificatori diversi individuano lo stesso sottospazio dell'abbinamento di didascalie? | `the encoder decides` a k = 32: R da ,224 a ,437 tra codificatori contro ,972 per caso | `output/study7/results.json` |

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig1-prediction-vs-measurement-it-dark.svg">
  <img src="output/figures/fig1-prediction-vs-measurement-it.svg" width="100%" alt="Figura 1: R previsto contro R misurato, in scala log-log, con la fascia di tolleranza registrata; 94 su 96 celle informative e 36 su 36 controlli confermano">
</picture></p>

Le previsioni congelate di R superano la regola congiunta in 94 su 96 celle informative e in 36 su 36 controlli negativi. Delle due celle fuori dalla fascia di tolleranza, una fallisce sull'R tra modalità e l'altra sull'R tra codificatori della stessa modalità (Studio 2b).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig2-who-decides-it-dark.svg">
  <img src="output/figures/fig2-who-decides-it.svg" width="100%" alt="Figura 2: disaccordo tra semi contro rumore di osservazione in mondi lisci e senza struttura, e previsione contro misura tra modalità">
</picture></p>

(a) In mondi senza struttura il disaccordo tra semi all'estremo fedele va da ,578 a ,628; al livello di rumore del massimo gap dell'operatore è minore che ai due estremi della griglia; (b) le celle tra modalità della fascia coincidono con la previsione dell'operatore in 30 su 30 (Studio 2c, sintetico).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig3-census-it-dark.svg">
  <img src="output/figures/fig3-census-it.svg" width="100%" alt="Figura 3: R tra metà a k = 32 e 128 contro un abbinamento permutato, e R tra i sottospazi di tre codificatori contro il caso">
</picture></p>

A k = 32 l'abbinamento di didascalie identifica un sottospazio in ciascuno di tre codificatori congelati (R tra metà circa ,04, contro circa ,72 con abbinamento permutato), e i sottospazi di codificatori diversi differiscono: R da ,224 a ,437 contro ,972 per caso (Studio 7).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig4-readout-it-dark.svg">
  <img src="output/figures/fig4-readout-it.svg" width="100%" alt="Figura 4: R@1 e 10-NN reciproco per seme per la JEPA con buone viste e il modello del token successivo letto in [SEP] o per media; D = 3,13 punti">
</picture></p>

Leggere il modello del token successivo in [SEP] lascia la JEPA con buone viste in vantaggio di D = 3,13 punti, non conclusivo secondo la fascia registrata di 2,0 punti; G_s supera ,25 in ogni seme; l'audit del 10-NN reciproco si replica (Studio 4).

Le figure sono disegnate dai file congelati con [`scripts/make_figures.py`](scripts/make_figures.py) nelle cinque lingue di questa pagina; [`tests/test_figures.py`](tests/test_figures.py) controlla i numeri su cui si basano.

## Che cosa si afferma e che cosa no

**Affermato**

- Per codificatori lineari nei mondi sintetici registrati, previsioni congelate prima dell'addestramento hanno riprodotto entro la tolleranza il disaccordo tra modalità in 95 su 96 celle informative, e 94 superano la regola congiunta.
- Sull'abbinamento di didascalie di un dataset, tre codificatori di testo congelati individuano sottospazi diversi a k = 32 (R da ,224 a ,437, contro ,972 per caso).
- Leggere il modello del token successivo in [SEP] riduce la distanza dalla JEPA con buone viste a 3,13 punti; con tre semi la regola registrata non è conclusiva.
- 157 delle 172 voci ricalcolabili dell'articolo valutato coincidono, quattro delle quali con dati che non stampa; due divergenze non sono spiegate dall'arrotondamento.

**Non affermato**

- **Che il teorema sia dimostrato o confutato qui.** Lo Studio 1 ripete verifiche numeriche dei suoi enunciati; non sono una dimostrazione.
- **Che i risultati si estendano a modalità reali o ad altre famiglie di codificatori.** Gli Studi 2b e 2c sono sintetici; lo Studio 2c copre una famiglia di codificatori.
- **Che le didascalie identifichino la loro immagine.** Il censimento dello Studio 7 non lo verifica e copre il lato testo di un dataset.
- **Che lo Studio 4 risolva l'audit di lettura dell'articolo.** Su R@1, tre semi danno un test di bassa potenza e il verdetto registrato è `inconclusive`; solo la parte del 10-NN reciproco si replica secondo la sua regola.
- **Niente del kit post hoc né dei contrasti sulla Tabella 7 stampata.** Sono etichettati come post hoc e nessuna affermazione si fonda su di essi.
- **Lo Studio 6.** È stato progettato e non eseguito.

**Congelato, non rieseguibile bit per bit**

- L'addestramento su GPU dello Studio 4 (ambiente A100 ospitato), gli stessi ambienti ospitati e i download di terzi.
- Le marche temporali: attestano date e non si possono rigenerare.
- Le matrici di embedding dello Studio 7 restano fuori dal repository; i loro hash sono in `output/study7/results.json`.

## Integrità

Un `chain_hash` SHA-256 sigilla gli 872 file elencati in `output/SHA256SUMS.txt`: codice, test, evidenze congelate e risultati congelati. La traccia pubblica e le prove OpenTimestamps si controllano a parte, e `verify_paper_numbers.py` è fuori dal sigillo. Il `chain_hash` qui sotto è quello di questa versione (letto da [`output/provenance.json`](output/provenance.json)); cambia ogni volta che cambia un file sigillato.

```text
f2d7ac9280a250da463a5e69d335131ea16b0fec76b15126a8a593e5f32c3b26
```

```bash
python make_provenance.py --verify          # ricalcola il sigillo
shasum -a 256 -c output/SHA256SUMS.txt      # ogni file sigillato, con strumenti standard
python verify_trail.py                      # la traccia di ricerca pubblica
python verify_paper_numbers.py              # le 169 voci di data/paper_numbers.json
```

`verify_trail.py` elenca anche i file del repository cambiati dalla loro ultima registrazione; l'elenco è informativo, e il comando termina con `research trail verified`. Il README, i documenti di `docs/` oltre alla traccia, le immagini e le registrazioni sono fuori dal sigillo. Per controllare tu stesso una marca temporale (il client `ots` è `pip install opentimestamps-client`; `ots verify` richiede un nodo Bitcoin locale; senza, confronta la radice di Merkle mostrata da `ots -v info` con un block explorer pubblico):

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
| [`docs/adr/`](docs/adr/README.md) | Perché il repository è costruito così: diciassette registri di decisione |
| [`docs/kit.md`](docs/kit.md) | Come eseguire il censimento delle didascalie sui tuoi dati (post hoc) |
| [`docs/code-reference.md`](docs/code-reference.md) | File per file: scopo, input e output del codice sigillato |
| [`docs/research-trail/`](docs/research-trail/README.md) | La proiezione pubblica della traccia di ricerca concatenata da hash |
| [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) | Che cosa si riesegue, che cosa no, e i due sigilli |
| [`timestamps/README.md`](timestamps/README.md) | Che cosa sigilla ogni marca temporale e come verificarla |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Come segnalare un errore o proporre una correzione |
| [`SECURITY.md`](SECURITY.md) | Come segnalare un problema di sicurezza |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | Le regole di partecipazione, in cinque lingue |

I documenti di ricerca di `docs/`, le preregistrazioni e gli output congelati sono solo in inglese: un documento datato e un file congelato non si traducono.

## Struttura

```text
code/lantern/ il pacchetto: teoria, gli studi, il kit post hoc
scripts/      gli script che hanno eseguito ogni studio; figure come codice
tests/        regole di decisione e i numeri elencati, come asserzioni
data/         preregistrazioni, emendamenti, previsioni congelate, errata
output/       risultati congelati, il sigillo, le figure
timestamps/   prove OpenTimestamps e RFC 3161
bundles/      copie del codice di esecuzioni registrate, con hash precedente all'esecuzione (lo Studio 4 non ne ha)
docs/         risultati, il kit, il riferimento del codice, registri di decisione, la traccia di ricerca
colab/        notebook di replicazione (si apre in Google Colab) e i notebook degli Studi 2 e 4
assets/       banner, schede, figure per pagine scure, il marchio del laboratorio, registrazioni del terminale
run_all.py, make_provenance.py, verify_trail.py, verify_paper_numbers.py
```

## Autore

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores** — Codex Hash Research Laboratory (Codex Hash Ltda.)

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/Website-ulissesflores.com-1f6feb)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes%20CV-CNPq-0a7d3c)](http://lattes.cnpq.br/6905246706890561)

## Citazione

Cita il software come segue. [`CITATION.cff`](CITATION.cff) contiene i metadati di citazione in un formato che gli strumenti di citazione leggono.

```bibtex
@software{flores2026lantern,
  author  = {Flores, Carlos Ulisses},
  title   = {Who Holds the Lantern? What Balestriero and LeCun's Platonic Theorem Proves, and What the Shadows Do Not Show},
  year    = {2026},
  version = {1.0.0-rc1},
  doi     = {10.5281/zenodo.25534303},
  url     = {https://github.com/ulissesflores/who-holds-the-lantern}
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
