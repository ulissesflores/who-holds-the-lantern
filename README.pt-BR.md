<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-pt-BR-dark.svg">
  <img src="assets/brand/banner-pt-BR-light.svg" width="100%" alt="Quem segura a lanterna? O que o teorema platônico de Balestriero e LeCun prova, e o que as sombras não mostram. O teorema está correto e é condicional: a convergência que ele promete mede, em parte, quem define os pares, quem descreve a cena e onde a representação é lida.">
</picture>

<h3>O teorema está correto e é condicional: a convergência que ele promete mede, em parte, quem define os pares, quem descreve a cena e onde a representação é lida.</h3>

[![code license: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![documents: CC BY 4.0](https://img.shields.io/badge/documents-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![tests](https://img.shields.io/badge/tests-664_passed,_4_skipped-brightgreen.svg)](tests/)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-blueviolet.svg)](output/hash-chain.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/who-holds-the-lantern/blob/main/colab/replication.ipynb)
[![CI](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/who-holds-the-lantern/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/who-holds-the-lantern)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18452/badge)](https://www.bestpractices.dev/projects/18452)

[English](README.md) · **Português (Brasil)** · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-pt-BR-dark.svg">
  <img src="assets/brand/findings-pt-BR-light.svg" width="100%" alt="Quatro achados. Estudo 2b: uma fórmula fechada, congelada antes do treino, previu a discordância entre modalidades em 94 de 96 células informativas. Estudo 7: três codificadores de texto congelados escolhem subespaços diferentes do mesmo pareamento de legendas, R ,224 a ,437 contra ,972 ao acaso, k = 32. Estudo 4: ler o modelo de próximo token em [SEP] em vez de pela média eleva o R@1 de 13,9 para 22,0, contra 25,2 da JEPA de boas vistas, D = 3,13 pontos, inconclusivo. Estudo 5: 157 de 172 números recalculáveis do artigo avaliado conferem.">
</picture>

Este repositório acompanha uma avaliação de Balestriero e LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs" ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)), construída sobre a correção de Li ([arXiv:2611.16182](https://arxiv.org/abs/2611.16182)). Oito estudos foram registrados antes de rodar (Estudos 1, 2, 2b, 2c, 3, 4, 5 e 7; o Estudo 6 foi desenhado e não executado), com carimbo de tempo do OpenTimestamps e da RFC 3161, e cada passo está numa trilha de pesquisa pública encadeada por hash. Um kit de diagnóstico post hoc ([`code/lantern/kit.py`](code/lantern/kit.py), [`docs/kit.md`](docs/kit.md)) roda o mesmo censo nos seus próprios dados pareados.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img src="assets/demo/verify-light.gif" width="100%" alt="Gravação de terminal: make_provenance.py --verify imprime o chain hash da versão selada, verify_trail.py termina com research trail verified e verify_paper_numbers.py termina com todos os números do artigo conferindo com o arquivo congelado.">
</picture>

<p align="center"><sub>Reprodução das verificações que não exigem download: o selo, a trilha de pesquisa e os números do artigo (a saída do terminal está em inglês). Roteirizada com <a href="https://github.com/charmbracelet/vhs">vhs</a> em <a href="assets/demo/">assets/demo/</a>; gravada depois do selo final e regravada depois de qualquer selo novo.</sub></p>

> [!IMPORTANT]
> **Achado.** O teorema está correto e é condicional. Em mundos sintéticos, uma fórmula fechada, com previsões congeladas antes do treino, acertou a discordância entre modalidades de codificadores lineares treinados em 94 de 96 células informativas (Estudo 2b).
>
> - Em legendas reais, três codificadores de texto congelados escolhem subespaços diferentes do mesmo pareamento de legendas: R ,224 a ,437 contra ,972 ao acaso, k = 32 (Estudo 7).
> - Ler o modelo de próximo token em [SEP] em vez de pela média eleva o R@1 de 13,9 para 22,0, contra 25,2 da JEPA de boas vistas; D = 3,13 pontos, inconclusivo pela regra registrada (Estudo 4).
> - 157 dos 172 números recalculáveis do artigo avaliado conferem quando recalculados com as próprias quantidades dele (Estudo 5).

## O artigo

O artigo, *Codex Hash Research Report 2026-11*, tem edições em português (Brasil), inglês, espanhol, italiano e hebraico. O PDF e o DOCX de cada edição estão em [`docs/paper/`](docs/paper/); cada edição tem o seu próprio DOI no Zenodo, e o pacote tem o DOI de conceito [10.5281/zenodo.25534302](https://doi.org/10.5281/zenodo.25534302). A edição deste README: [PDF](docs/paper/paper-final.pdf).

| Edição | Título | PDF |
| --- | --- | --- |
| **Português (Brasil)** | Quem segura a lanterna? O que o teorema platônico de Balestriero e LeCun prova, e o que as sombras não mostram | [PDF](docs/paper/paper-final.pdf) · [DOCX](docs/paper/paper-final.docx) · DOI [10.5281/zenodo.25534798](https://doi.org/10.5281/zenodo.25534798) |
| Inglês | Who Holds the Lantern? What Balestriero and LeCun's Platonic Theorem Proves, and What the Shadows Do Not Show | [PDF](docs/paper/paper-final-en.pdf) · [DOCX](docs/paper/paper-final-en.docx) · DOI [10.5281/zenodo.25534796](https://doi.org/10.5281/zenodo.25534796) |
| Espanhol | ¿Quién sostiene la linterna? Lo que demuestra el teorema platónico de Balestriero y LeCun, y lo que las sombras no muestran | [PDF](docs/paper/paper-final-es.pdf) · [DOCX](docs/paper/paper-final-es.docx) · DOI [10.5281/zenodo.25534800](https://doi.org/10.5281/zenodo.25534800) |
| Italiano | Chi regge la lanterna? Che cosa dimostra il teorema platonico di Balestriero e LeCun, e che cosa le ombre non mostrano | [PDF](docs/paper/paper-final-it.pdf) · [DOCX](docs/paper/paper-final-it.docx) · DOI [10.5281/zenodo.25534802](https://doi.org/10.5281/zenodo.25534802) |
| Hebraico | מי מחזיק בפנס? מה שהמשפט האפלטוני של Balestriero ושל LeCun מוכיח, ומה שהצללים אינם מראים | [PDF](docs/paper/paper-final-he.pdf) · [DOCX](docs/paper/paper-final-he.docx) · DOI [10.5281/zenodo.25534804](https://doi.org/10.5281/zenodo.25534804) |

## O que isto contribui

1. Uma explicação em forma fechada de quanto dois codificadores lineares de modalidades diferentes discordam, testada com previsões congeladas antes do treino (94 de 96 células informativas, Estudo 2b), e um teste de uma explicação por operador para codificadores flexíveis em mundos sintéticos (Estudo 2c).
2. Um censo do operador de pares de legendas em três codificadores de texto congelados (Estudo 7) e uma auditoria de leitura da previsão do próximo token contra um modelo de texto de embedding conjunto (Estudo 4): dois pontos em que a convergência prometida pelo teorema depende de escolhas fora do teorema.
3. Um registro que qualquer pessoa confere: pré-registros com carimbo de tempo do OpenTimestamps e da RFC 3161, uma trilha de pesquisa pública encadeada por hash, um chain hash SHA-256, 668 testes que travam as regras de decisão e todo número que o artigo cita, e um kit de diagnóstico post hoc.

## Em resumo

| | |
| --- | --- |
| O que é | Repositório de acompanhamento de uma avaliação de arXiv:2610.39302, construída sobre arXiv:2611.16182; versão 1.0.0 |
| Estudos | Oito, registrados antes de rodar: 1, 2, 2b, 2c, 3, 4, 5 e 7; o Estudo 6 foi desenhado e não executado ([`docs/findings.md`](docs/findings.md)) |
| Carimbos de tempo | 17 provas do OpenTimestamps (Bitcoin) e recibos da RFC 3161 (FreeTSA) sobre os pré-registros e as cabeças da trilha de pesquisa ([`timestamps/README.md`](timestamps/README.md)) |
| Decisões | 16 registros de decisão de arquitetura ([`docs/adr/`](docs/adr/README.md)) |
| Testes | 668 testes travam as regras de decisão e todo número que o artigo cita |
| Reproduzir | Trilha 1: minutos em CPU, sem rede. Trilha 2: horas, e uma GPU para o Estudo 4 ([`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)) |
| Ambiente | Python 3.11 ou 3.12; o ambiente exato das execuções congeladas está em [`requirements.lock`](requirements.lock) |
| Não distribuído | Imagens e legendas do Flickr30k, pesos dos codificadores e o código de origem (baixados em revisões fixadas, ver [`NOTICE`](NOTICE)) |

## Início rápido

Rederiva os arquivos de decisão a partir das saídas congeladas, roda os testes, confere os números do artigo e a trilha de pesquisa e verifica o selo (nenhum modelo é treinado e nenhuma rede é usada):

```bash
uv run --project . --python 3.12 --extra dev python run_all.py
```

ou, sem `uv`, instale [`requirements.txt`](requirements.txt) e rode `python run_all.py`. Saída esperada, resumida (os tempos variam; a saída está em inglês):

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

Em outro sistema operacional ou outra biblioteca de álgebra linear, algumas dessas linhas trazem `bytes differ, ...` em vez de `identical bytes`, e a linha do Estudo 2c conta os valores que diferem em células com intervalo espectral abaixo do mínimo da faixa, que nenhum veredito lê; o [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) traz o que foi medido no Linux e por que nenhuma decisão muda (ADR 0014).

As figuras do artigo são redesenhadas a partir dos arquivos congelados por [`scripts/make_figures.py`](scripts/make_figures.py), e as imagens desta página por [`assets/brand/make_brand.py`](assets/brand/make_brand.py); ambos precisam do `matplotlib` 3.11 ou mais novo, que não faz parte do ambiente congelado.

## Resultados

Cada linha é lida do arquivo congelado da última coluna; [`docs/findings.md`](docs/findings.md) traz os detalhes e os limites. O Estudo 6 foi desenhado e não executado.

| Estudo | Pergunta | Resultado | Arquivo congelado |
| --- | --- | --- | --- |
| 1 | A teoria do artigo se reproduz no commit fixado do código de origem? | 37 de 37 casos de teste do código de origem passam; a maior diferença para as rederivações independentes é 5.3e-8 | `output/study1/` |
| 2 | Qual minimizador o treino por gradiente escolhe? | As oito combinações são `faulty` (uma célula de controle falha) e a regra de 80% é `undecidable` | `output/study2/decision.json` |
| 2b | Um ótimo em forma fechada prevê codificadores lineares com ruído de observação? | `formula_verified`: 94 de 96 células informativas e 36 de 36 controles negativos confirmam | `output/study2b/decision.json` |
| 2c | O que decide o que um codificador flexível aprende de pares do mesmo estado? | Cinco hipóteses confirmadas em mundos sintéticos, uma família de codificadores; nada é dito sobre modalidades reais | `output/study2c/decision.json` |
| 3 | Qual é o espectro do núcleo de pares de legendas? (descritivo) | 29.000 imagens e 145.000 legendas do Flickr30k; sem veredito | `output/study3/results.json` |
| 4 | A auditoria de leitura se replica? (GPU, três sementes) | D = 3,13 pontos, `inconclusive` pelas faixas registradas; a auditoria de 10-NN mútuo se replica | `output/study4/decision.json` |
| 5 | Os números citados no artigo decorrem das quantidades dele? | 172 de 185 itens são recalculáveis; 157 conferem e 15 divergem (13 por arredondamento, 2 sem explicação) | `output/study5/results.json` |
| 7 | Codificadores diferentes escolhem o mesmo subespaço do pareamento de legendas? | `the encoder decides` em k = 32: R ,224 a ,437 entre codificadores contra ,972 ao acaso | `output/study7/results.json` |

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig1-prediction-vs-measurement-pt-BR-dark.svg">
  <img src="output/figures/fig1-prediction-vs-measurement-pt-BR.svg" width="100%" alt="Figura 1: R previsto contra R medido, em escala log-log, com a faixa de tolerância registrada; 94 de 96 células informativas e 36 de 36 controles confirmam">
</picture></p>

A previsão em forma fechada de R vale em 94 de 96 células informativas e em 36 de 36 controles negativos; as duas células que não confirmam ficam logo fora da faixa de tolerância registrada (Estudo 2b).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig2-who-decides-pt-BR-dark.svg">
  <img src="output/figures/fig2-who-decides-pt-BR.svg" width="100%" alt="Figura 2: discordância entre sementes contra ruído de observação em mundos suaves e sem estrutura, e previsão contra medida entre modalidades">
</picture></p>

(a) Em mundos sem estrutura, a discordância entre sementes na ponta fiel é de ,578 a ,628 e é mínima perto do nível de ruído da maior margem do operador; (b) as células entre modalidades da faixa batem com a previsão do operador em 30 de 30 (Estudo 2c, sintético).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig3-census-pt-BR-dark.svg">
  <img src="output/figures/fig3-census-pt-BR.svg" width="100%" alt="Figura 3: R entre metades em k = 32 e 128 contra um pareamento embaralhado, e R entre os subespaços de três codificadores contra o acaso">
</picture></p>

Em k = 32 o pareamento de legendas identifica um subespaço em cada um de três codificadores congelados (R entre metades cerca de ,04, contra cerca de ,71 com pareamento embaralhado), e os subespaços de codificadores diferentes diferem: R ,224 a ,437 contra ,972 ao acaso (Estudo 7).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig4-readout-pt-BR-dark.svg">
  <img src="output/figures/fig4-readout-pt-BR.svg" width="100%" alt="Figura 4: R@1 e 10-NN mútuo por semente para a JEPA de boas vistas e o modelo de próximo token lido em [SEP] ou pela média; D = 3,13 pontos">
</picture></p>

Ler o modelo de próximo token em [SEP] deixa D = 3,13 pontos para a JEPA de boas vistas, inconclusivo pela faixa registrada de 2,0 pontos; G_s fica acima de ,25 em toda semente; a auditoria de 10-NN mútuo se replica (Estudo 4).

As figuras são desenhadas a partir dos arquivos congelados por [`scripts/make_figures.py`](scripts/make_figures.py) nos cinco idiomas desta página, com a afirmação de cada uma nomeada no script e travada por [`tests/test_figures.py`](tests/test_figures.py).

## O que é e o que não é afirmado

**Afirmado**

- A convergência prometida pelo teorema é condicional: para codificadores lineares nos mundos sintéticos registrados, uma fórmula fechada previu a discordância entre modalidades em 94 de 96 células informativas.
- No pareamento de legendas de um conjunto de dados, três codificadores de texto congelados escolhem subespaços diferentes em k = 32 (R ,224 a ,437, contra ,972 ao acaso).
- Ler o modelo de próximo token em [SEP] reduz a distância para a JEPA de boas vistas a 3,13 pontos; com três sementes a regra registrada é inconclusiva.
- 157 dos 172 números recalculáveis do artigo avaliado conferem; duas divergências não são explicadas por arredondamento.

**Não afirmado**

- **Que o teorema esteja errado.** Ele é reproduzido (Estudo 1) e considerado correto e condicional.
- **Que os achados se estendam a modalidades reais ou a outras famílias de codificadores.** Os Estudos 2b e 2c são sintéticos; o Estudo 2c cobre uma família de codificadores.
- **Que as legendas identifiquem a imagem.** O censo do Estudo 7 não testa isso e cobre o lado do texto de um conjunto de dados.
- **Que o Estudo 4 replique ou refute a auditoria de leitura do artigo.** Três sementes dão um teste de baixo poder e o veredito registrado é `inconclusive`.
- **Qualquer coisa do kit post hoc ou dos contrastes sobre a Tabela 7 impressa.** Eles estão marcados como post hoc e nenhuma afirmação se apoia neles.
- **O Estudo 6.** Foi desenhado e não executado.

**Congelado, sem reexecução bit a bit**

- O treino em GPU do Estudo 4 (ambiente A100 hospedado), os próprios ambientes hospedados e os downloads de terceiros em revisões fixadas.
- Os carimbos de tempo: atestam datas e não podem ser regenerados.
- As matrizes de embedding do Estudo 7 ficam fora do repositório; seus hashes estão em `output/study7/results.json`.

## Integridade

Um `chain_hash` SHA-256 sela o código, os testes, as evidências congeladas e os resultados congelados. O `chain_hash` abaixo é o desta versão (lido de [`output/provenance.json`](output/provenance.json)); ele muda sempre que um arquivo selado muda.

```text
2d8848de7fcf9ad18a64629afb559538b5497f89a09bd51c7c9bd2ade83c74c6
```

```bash
python make_provenance.py --verify          # recalcula o selo
shasum -a 256 -c output/SHA256SUMS.txt      # cada arquivo selado, com ferramentas padrão
python verify_trail.py                      # a trilha de pesquisa pública
python verify_paper_numbers.py              # cada número do artigo, a partir do arquivo congelado
```

`verify_trail.py` também lista os arquivos do repositório que mudaram desde o último registro; essa lista é informativa, e o comando termina com `research trail verified`. O README, os documentos de `docs/` além da trilha, as imagens e as gravações ficam fora do selo. Para conferir um carimbo de tempo você mesmo (o cliente `ots` é `pip install opentimestamps-client`; `ots verify` precisa de um nó Bitcoin ou de um explorador de blocos):

```bash
cd timestamps
openssl ts -verify -in preregistration.sha256.tsr -queryfile preregistration.sha256.tsq \
  -CAfile freetsa-cacert.pem -untrusted freetsa-tsa.crt    # última linha: Verification: OK
ots info preregistration.sha256.ots                        # as atestações são listadas offline com `ots info`
ots verify preregistration.sha256.ots
```

O que cada carimbo sela está em [`timestamps/README.md`](timestamps/README.md); a trilha de pesquisa é explicada em [`docs/research-trail/README.md`](docs/research-trail/README.md).

## Documentação

| Documento | O que responde |
| --- | --- |
| [`docs/findings.md`](docs/findings.md) | O que cada estudo achou, com o arquivo de cada número |
| [`docs/adr/`](docs/adr/README.md) | Por que o repositório é construído assim: dezesseis registros de decisão |
| [`docs/kit.md`](docs/kit.md) | Como rodar o censo de legendas nos seus dados (post hoc) |
| [`docs/code-reference.md`](docs/code-reference.md) | Arquivo por arquivo: finalidade, entradas e saídas do código selado |
| [`docs/research-trail/`](docs/research-trail/README.md) | A projeção pública da trilha de pesquisa encadeada por hash |
| [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) | O que se reexecuta, o que não, e os dois selos |
| [`timestamps/README.md`](timestamps/README.md) | O que cada carimbo de tempo sela e como verificá-lo |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Como relatar um erro ou propor uma correção |
| [`SECURITY.md`](SECURITY.md) | Como relatar um problema de segurança |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | As regras de participação, em cinco idiomas |

Os documentos de `docs/`, os pré-registros e as saídas congeladas estão só em inglês: documento datado e arquivo congelado não se traduzem.

## Estrutura

```text
code/lantern/ o pacote: teoria, os estudos, o kit post hoc
scripts/      os scripts que rodaram cada estudo; figuras como código
tests/        regras de decisão e todo número do artigo, como asserções
data/         pré-registros, emendas, previsões congeladas, errata
output/       resultados congelados, o selo, as figuras do artigo
timestamps/   provas do OpenTimestamps e da RFC 3161
bundles/      o código que rodou cada execução registrada, com hash anterior à execução
docs/         achados, o kit, a referência do código, registros de decisão, a trilha de pesquisa
colab/        caderno de replicação (abre no Google Colab) e os cadernos dos Estudos 2 e 4
assets/       banner, cartões, figuras para páginas escuras, a marca do laboratório, gravações de terminal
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

## Citação

Cite o artigo e o pacote separadamente, como abaixo: o artigo pelo DOI da edição em inglês, o pacote pelo DOI de conceito. [`CITATION.cff`](CITATION.cff) traz os metadados de citação em formato que as ferramentas de citação leem.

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

## Licença

Código-fonte sob **Apache-2.0** ([`LICENSE`](LICENSE)); documentos, dados, figuras e saídas congeladas sob **CC BY 4.0** ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt)). A marca do laboratório em `assets/brand/` fica fora das duas licenças. Material e termos de terceiros estão em [`NOTICE`](NOTICE); [`REUSE.toml`](REUSE.toml) declara a política arquivo por arquivo.

## Referências de âncora

- Artigo avaliado: <https://arxiv.org/abs/2610.39302>
- Correção em que ele se apoia: <https://arxiv.org/abs/2611.16182>
- Código de origem: <https://github.com/galilai-group/prh-proof>
- OpenTimestamps: <https://opentimestamps.org>
- FreeTSA (RFC 3161): <https://freetsa.org>
