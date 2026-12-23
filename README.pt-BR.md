<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-pt-BR-dark.svg">
  <img src="assets/brand/banner-pt-BR-light.svg" width="100%" alt="Quem segura a lanterna? O que o teorema platônico de Balestriero e LeCun prova, e o que as sombras não mostram. Oito estudos registrados perguntam de que depende a convergência que o teorema promete: o pareamento, a geometria da renderização, o ruído de observação, o codificador que lê as legendas e onde a representação é lida.">
</picture>

<h3>Oito estudos registrados perguntam de que depende a convergência que o teorema promete: o pareamento, a geometria da renderização, o ruído de observação, o codificador que lê as legendas e onde a representação é lida.</h3>

[![code license: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![documents: CC BY 4.0](https://img.shields.io/badge/documents-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![tests](https://img.shields.io/badge/tests-664_passed%2C_4_skipped-brightgreen.svg)](tests/)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-blueviolet.svg)](output/hash-chain.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/who-holds-the-lantern/blob/main/colab/replication.ipynb)
[![CI](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/who-holds-the-lantern/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/who-holds-the-lantern)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18452/badge)](https://www.bestpractices.dev/projects/18452)

[English](README.md) · **Português (Brasil)** · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-pt-BR-dark.svg">
  <img src="assets/brand/findings-pt-BR-light.svg" width="100%" alt="Quatro resultados. Estudo 2b: previsões congeladas antes do treino passam na regra registrada em 94 de 96 células informativas; a parte entre modalidades, sozinha, vale em 95. Estudo 7: três codificadores de texto congelados escolhem subespaços diferentes do mesmo pareamento de legendas, R ,224 a ,437 contra ,972 ao acaso, k = 32. Estudo 4: ler o modelo de próximo token em [SEP] em vez de pela média eleva o R@1 de 13,9 para 22,0, contra 25,2 da JEPA de boas vistas, D = 3,13 pontos, inconclusivo. Estudo 5: 157 de 172 itens recalculáveis do artigo avaliado conferem, quatro deles com entradas que ele não imprime.">
</picture>

Este repositório acompanha uma avaliação de Balestriero e LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs" ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)), construída sobre a correção de Li ([arXiv:2611.16182](https://arxiv.org/abs/2611.16182)). Oito estudos foram registrados antes de rodar (Estudos 1, 2, 2b, 2c, 3, 4, 5 e 7; o Estudo 6 foi desenhado e não executado), com carimbo de tempo do OpenTimestamps e da RFC 3161, e a trilha de pesquisa é publicada como uma projeção encadeada por hash, em que algumas entradas mostram só o hash. Um kit de diagnóstico post hoc ([`code/lantern/kit.py`](code/lantern/kit.py), [`docs/kit.md`](docs/kit.md)) roda o mesmo censo nos seus próprios dados pareados.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img src="assets/demo/verify-light.gif" width="100%" alt="Gravação de terminal: make_provenance.py --verify imprime o chain hash da versão selada, verify_trail.py termina com research trail verified e verify_paper_numbers.py termina com 169 de 169 números listados conferindo com os arquivos congelados.">
</picture>

<p align="center"><sub>Reprodução das verificações que não exigem download: o selo, a trilha de pesquisa e os números listados (a saída do terminal está em inglês). Roteirizada com <a href="https://github.com/charmbracelet/vhs">vhs</a> em <a href="assets/demo/">assets/demo/</a>; gravada depois do selo final e regravada depois de qualquer selo novo.</sub></p>

> [!IMPORTANT]
> **Achado.** Em mundos sintéticos, previsões calculadas a partir de um ótimo em forma fechada e congeladas antes do treino acertaram a discordância entre codificadores lineares de duas modalidades em 95 de 96 células informativas; 94 passam na regra registrada, que também confere dois codificadores da mesma modalidade (Estudo 2b).
>
> - O Estudo 2b foi registrado depois do Estudo 2, em que uma célula de controle falhou nas oito combinações.
> - Em um conjunto de legendas, três codificadores de texto congelados escolhem subespaços diferentes do mesmo pareamento (Estudo 7). A diferença registrada de R@1 entre um modelo de próximo token e uma JEPA é inconclusiva com três sementes (Estudo 4).
> - O repositório repete verificações numéricas do teorema (Estudo 1). Ele não prova nem refuta o teorema.

O artigo que relata estes estudos ainda não foi publicado. Esta página descreve só o que o repositório contém.

## O que isto contribui

1. Uma previsão de quanto dois codificadores lineares de modalidades diferentes discordam, calculada a partir de um ótimo em forma fechada com ruído de avaliação simulado, congelada antes do treino e depois testada (95 de 96 células informativas; 94 passam na regra conjunta, Estudo 2b), e um teste de uma explicação por operador para codificadores flexíveis em mundos sintéticos (Estudo 2c).
2. Um censo do operador de pares de legendas em três codificadores de texto congelados (Estudo 7) e uma auditoria de leitura da previsão do próximo token contra um modelo de texto de embedding conjunto (Estudo 4). Eles olham para duas escolhas: o codificador e a leitura.
3. Um registro que qualquer pessoa confere: pré-registros com carimbo de tempo do OpenTimestamps e da RFC 3161, uma projeção pública da trilha de pesquisa encadeada por hash, um chain hash SHA-256, testes das regras de decisão e das 169 entradas de `data/paper_numbers.json`, e um kit de diagnóstico post hoc.

## Em resumo

| | |
| --- | --- |
| O que é | Repositório de acompanhamento de uma avaliação de arXiv:2610.39302, construída sobre arXiv:2611.16182; candidata a lançamento 1.0.0-rc1, [10.5281/zenodo.25534303](https://doi.org/10.5281/zenodo.25534303) |
| Estudos | Oito, registrados antes de rodar: 1, 2, 2b, 2c, 3, 4, 5 e 7; o Estudo 6 foi desenhado e não executado ([`docs/findings.md`](docs/findings.md)) |
| Carimbos de tempo | 17 provas do OpenTimestamps (Bitcoin) e recibos da RFC 3161 (FreeTSA) sobre os pré-registros e as cabeças da trilha de pesquisa ([`timestamps/README.md`](timestamps/README.md)) |
| Decisões | 17 registros de decisão de arquitetura ([`docs/adr/`](docs/adr/README.md)) |
| Testes | 668 casos sobre as regras de decisão e as 169 entradas de `data/paper_numbers.json`; 4 são pulados sem o `matplotlib` |
| Reproduzir | Trilha 1: minutos em CPU, sem rede depois de instaladas as dependências. Trilha 2: horas, e uma GPU para o Estudo 4 ([`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)) |
| Ambiente | Python 3.11 ou 3.12; o ambiente local está fixado em [`requirements.lock`](requirements.lock); o Estudo 4 rodou em um ambiente hospedado, registrado em cada `DONE.json` de `output/study4/registered/` |
| Não distribuído | Imagens e legendas do Flickr30k, pesos dos codificadores e o código de origem (ver [`NOTICE`](NOTICE)) |

## Início rápido

Rederiva os arquivos de decisão a partir das saídas congeladas, roda os testes, confere os números listados e a trilha de pesquisa e verifica o selo. Nenhum treino registrado é repetido, mas os testes treinam modelos pequenos. A primeira execução baixa as dependências; as verificações não usam rede:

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
seal holds: chain_hash f2d7ac9280a250da463a5e69d335131ea16b0fec76b15126a8a593e5f32c3b26
provenance verified
```

Em outro sistema operacional ou outra biblioteca de álgebra linear, algumas dessas linhas trazem `bytes differ, ...` em vez de `identical bytes`, e a linha do Estudo 2c conta os valores que diferem em células com intervalo espectral abaixo do mínimo da faixa, que nenhum veredito lê; o [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) traz o que foi medido no Linux e por que nenhuma decisão muda (ADR 0014).

As figuras são redesenhadas a partir dos arquivos congelados por [`scripts/make_figures.py`](scripts/make_figures.py), e as imagens desta página por [`assets/brand/make_brand.py`](assets/brand/make_brand.py); ambos precisam do `matplotlib` 3.11 ou mais novo, que não faz parte do ambiente congelado.

O [caderno do Colab](colab/replication.ipynb) aponta para a etiqueta `v1.0.0`, que ainda não existe; na primeira célula de código, troque `REF` por `v1.0.0-rc1`.

## Resultados

Cada linha é lida do arquivo congelado da última coluna; [`docs/findings.md`](docs/findings.md) traz os detalhes e os limites. O Estudo 6 foi desenhado e não executado.

| Estudo | Pergunta | Resultado | Arquivo congelado |
| --- | --- | --- | --- |
| 1 | A teoria do artigo se reproduz no commit fixado do código de origem? | 37 de 37 casos de teste do código de origem passam; a maior diferença para as rederivações independentes é 5.3e-8 | `output/study1/` |
| 2 | Qual minimizador o treino por gradiente escolhe? | As oito combinações são `faulty` (uma célula de controle falha) e a regra de 80% é `undecidable` | `output/study2/decision.json` |
| 2b | Um ótimo em forma fechada prevê codificadores lineares com ruído de observação? | `formula_verified`: 94 de 96 células informativas e 36 de 36 controles negativos passam na regra conjunta. Só a parte entre modalidades: 95 de 96. Células descritivas, fora do veredito: 22 de 24 | `output/study2b/decision.json` |
| 2c | O que decide o que um codificador flexível aprende de pares do mesmo estado? | Cinco hipóteses confirmadas pelas regras registradas (H5 em 5 de 6 mundos), sintético, uma família de codificadores; nada é dito sobre modalidades reais | `output/study2c/decision.json` |
| 3 | Qual é o espectro do núcleo de pares de legendas? (descritivo) | 29.000 imagens e 145.000 legendas do Flickr30k; sem veredito | `output/study3/results.json` |
| 4 | A auditoria de leitura se replica? (GPU, três sementes) | D = 3,13 pontos, `inconclusive` pelas faixas registradas; a auditoria de 10-NN mútuo se replica | `output/study4/decision.json` |
| 5 | Os números citados no artigo decorrem das quantidades dele? | 172 de 185 itens são recalculáveis; 157 conferem e 15 divergem (13 que entradas arredondadas podem explicar, 2 que não). Quatro dos que conferem usam entradas que o artigo não imprime | `output/study5/results.json` |
| 7 | Codificadores diferentes escolhem o mesmo subespaço do pareamento de legendas? | `the encoder decides` em k = 32: R ,224 a ,437 entre codificadores contra ,972 ao acaso | `output/study7/results.json` |

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig1-prediction-vs-measurement-pt-BR-dark.svg">
  <img src="output/figures/fig1-prediction-vs-measurement-pt-BR.svg" width="100%" alt="Figura 1: R previsto contra R medido, em escala log-log, com a faixa de tolerância registrada; 94 de 96 células informativas e 36 de 36 controles confirmam">
</picture></p>

As previsões congeladas de R passam na regra conjunta em 94 de 96 células informativas e em 36 de 36 controles negativos. Das duas células fora da faixa de tolerância, uma falha no R entre modalidades e a outra no R entre codificadores da mesma modalidade (Estudo 2b).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig2-who-decides-pt-BR-dark.svg">
  <img src="output/figures/fig2-who-decides-pt-BR.svg" width="100%" alt="Figura 2: discordância entre sementes contra ruído de observação em mundos suaves e sem estrutura, e previsão contra medida entre modalidades">
</picture></p>

(a) Em mundos sem estrutura, a discordância entre sementes na ponta fiel é de ,578 a ,628; no nível de ruído da maior margem do operador ela é menor do que nas duas pontas da grade; (b) as células entre modalidades da faixa batem com a previsão do operador em 30 de 30 (Estudo 2c, sintético).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig3-census-pt-BR-dark.svg">
  <img src="output/figures/fig3-census-pt-BR.svg" width="100%" alt="Figura 3: R entre metades em k = 32 e 128 contra um pareamento embaralhado, e R entre os subespaços de três codificadores contra o acaso">
</picture></p>

Em k = 32 o pareamento de legendas identifica um subespaço em cada um de três codificadores congelados (R entre metades cerca de ,04, contra cerca de ,72 com pareamento embaralhado), e os subespaços de codificadores diferentes diferem: R ,224 a ,437 contra ,972 ao acaso (Estudo 7).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig4-readout-pt-BR-dark.svg">
  <img src="output/figures/fig4-readout-pt-BR.svg" width="100%" alt="Figura 4: R@1 e 10-NN mútuo por semente para a JEPA de boas vistas e o modelo de próximo token lido em [SEP] ou pela média; D = 3,13 pontos">
</picture></p>

Ler o modelo de próximo token em [SEP] deixa D = 3,13 pontos para a JEPA de boas vistas, inconclusivo pela faixa registrada de 2,0 pontos; G_s fica acima de ,25 em toda semente; a auditoria de 10-NN mútuo se replica (Estudo 4).

As figuras são desenhadas a partir dos arquivos congelados por [`scripts/make_figures.py`](scripts/make_figures.py) nos cinco idiomas desta página; [`tests/test_figures.py`](tests/test_figures.py) confere os números por trás delas.

## O que é e o que não é afirmado

**Afirmado**

- Para codificadores lineares nos mundos sintéticos registrados, previsões congeladas antes do treino acertaram a discordância entre modalidades em 95 de 96 células informativas, e 94 passam na regra conjunta.
- No pareamento de legendas de um conjunto de dados, três codificadores de texto congelados escolhem subespaços diferentes em k = 32 (R ,224 a ,437, contra ,972 ao acaso).
- Ler o modelo de próximo token em [SEP] reduz a distância para a JEPA de boas vistas a 3,13 pontos; com três sementes a regra registrada é inconclusiva.
- 157 dos 172 itens recalculáveis do artigo avaliado conferem, quatro deles com entradas que ele não imprime; duas divergências não são explicadas por arredondamento.

**Não afirmado**

- **Que o teorema seja provado ou refutado aqui.** O Estudo 1 repete verificações numéricas dos enunciados; elas não são uma prova.
- **Que os achados se estendam a modalidades reais ou a outras famílias de codificadores.** Os Estudos 2b e 2c são sintéticos; o Estudo 2c cobre uma família de codificadores.
- **Que as legendas identifiquem a imagem.** O censo do Estudo 7 não testa isso e cobre o lado do texto de um conjunto de dados.
- **Que o Estudo 4 resolva a auditoria de leitura do artigo.** Em R@1, três sementes dão um teste de baixo poder e o veredito registrado é `inconclusive`; só a parte de 10-NN mútuo se replica pela regra dela.
- **Qualquer coisa do kit post hoc ou dos contrastes sobre a Tabela 7 impressa.** Eles estão marcados como post hoc e nenhuma afirmação se apoia neles.
- **O Estudo 6.** Foi desenhado e não executado.

**Congelado, sem reexecução bit a bit**

- O treino em GPU do Estudo 4 (ambiente A100 hospedado), os próprios ambientes hospedados e os downloads de terceiros.
- Os carimbos de tempo: atestam datas e não podem ser regenerados.
- As matrizes de embedding do Estudo 7 ficam fora do repositório; seus hashes estão em `output/study7/results.json`.

## Integridade

Um `chain_hash` SHA-256 sela os 872 arquivos listados em `output/SHA256SUMS.txt`: código, testes, evidências congeladas e resultados congelados. A trilha pública e as provas do OpenTimestamps são conferidas à parte, e o `verify_paper_numbers.py` fica fora do selo. O `chain_hash` abaixo é o desta versão (lido de [`output/provenance.json`](output/provenance.json)); ele muda sempre que um arquivo selado muda.

```text
f2d7ac9280a250da463a5e69d335131ea16b0fec76b15126a8a593e5f32c3b26
```

```bash
python make_provenance.py --verify          # recalcula o selo
shasum -a 256 -c output/SHA256SUMS.txt      # cada arquivo selado, com ferramentas padrão
python verify_trail.py                      # a trilha de pesquisa pública
python verify_paper_numbers.py              # as 169 entradas de data/paper_numbers.json
```

`verify_trail.py` também lista os arquivos do repositório que mudaram desde o último registro; essa lista é informativa, e o comando termina com `research trail verified`. O README, os documentos de `docs/` além da trilha, as imagens e as gravações ficam fora do selo. Para conferir um carimbo de tempo você mesmo (o cliente `ots` é `pip install opentimestamps-client`; `ots verify` precisa de um nó Bitcoin local; sem ele, compare a raiz de Merkle mostrada por `ots -v info` com um explorador de blocos público):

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
| [`docs/adr/`](docs/adr/README.md) | Por que o repositório é construído assim: dezessete registros de decisão |
| [`docs/kit.md`](docs/kit.md) | Como rodar o censo de legendas nos seus dados (post hoc) |
| [`docs/code-reference.md`](docs/code-reference.md) | Arquivo por arquivo: finalidade, entradas e saídas do código selado |
| [`docs/research-trail/`](docs/research-trail/README.md) | A projeção pública da trilha de pesquisa encadeada por hash |
| [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) | O que se reexecuta, o que não, e os dois selos |
| [`timestamps/README.md`](timestamps/README.md) | O que cada carimbo de tempo sela e como verificá-lo |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Como relatar um erro ou propor uma correção |
| [`SECURITY.md`](SECURITY.md) | Como relatar um problema de segurança |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | As regras de participação, em cinco idiomas |

Os documentos de pesquisa de `docs/`, os pré-registros e as saídas congeladas estão só em inglês: documento datado e arquivo congelado não se traduzem.

## Estrutura

```text
code/lantern/ o pacote: teoria, os estudos, o kit post hoc
scripts/      os scripts que rodaram cada estudo; figuras como código
tests/        regras de decisão e os números listados, como asserções
data/         pré-registros, emendas, previsões congeladas, errata
output/       resultados congelados, o selo, as figuras
timestamps/   provas do OpenTimestamps e da RFC 3161
bundles/      cópias do código de execuções registradas, com hash anterior à execução (o Estudo 4 não tem)
docs/         achados, o kit, a referência do código, registros de decisão, a trilha de pesquisa
colab/        caderno de replicação (abre no Google Colab) e os cadernos dos Estudos 2 e 4
assets/       banner, cartões, figuras para páginas escuras, a marca do laboratório, gravações de terminal
run_all.py, make_provenance.py, verify_trail.py, verify_paper_numbers.py
```

## Autor

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores** — Codex Hash Research Laboratory (Codex Hash Ltda.)

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/Website-ulissesflores.com-1f6feb)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes%20CV-CNPq-0a7d3c)](http://lattes.cnpq.br/6905246706890561)

## Citação

Cite o software como abaixo. [`CITATION.cff`](CITATION.cff) traz os metadados de citação em formato que as ferramentas de citação leem.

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

## Licença

Código-fonte sob **Apache-2.0** ([`LICENSE`](LICENSE)); documentos, dados, figuras e saídas congeladas sob **CC BY 4.0** ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt)). A marca do laboratório em `assets/brand/` fica fora das duas licenças. Material e termos de terceiros estão em [`NOTICE`](NOTICE); [`REUSE.toml`](REUSE.toml) declara a política arquivo por arquivo.

## Referências de âncora

- Artigo avaliado: <https://arxiv.org/abs/2610.39302>
- Correção em que ele se apoia: <https://arxiv.org/abs/2611.16182>
- Código de origem: <https://github.com/galilai-group/prh-proof>
- OpenTimestamps: <https://opentimestamps.org>
- FreeTSA (RFC 3161): <https://freetsa.org>
