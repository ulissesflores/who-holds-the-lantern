<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# Contribuir

[English](../../CONTRIBUTING.md) · **Português (Brasil)** · [Español](CONTRIBUTING.es.md) · [Italiano](CONTRIBUTING.it.md) · [עברית](CONTRIBUTING.he.md)

Este repositório acompanha uma avaliação concluída. Suas pré-inscrições, saídas, código que rodou e carimbos de tempo
estão congelados: os hashes foram registrados e carimbados, então esses arquivos não são editados, movidos nem reformatados.
Na prática:

- **Erros num arquivo congelado** não são corrigidos no lugar. Entram, datados, em `data/ERRATA.md`, com a consequência.
  Se encontrar um, abra uma issue citando o arquivo, a linha e o que está errado.
- **Análises novas** não mudam um veredito registrado. Ficam num documento separado e datado e, se precisarem de código,
  em arquivos novos marcados como post hoc, como `scripts/table7_contrasts.py` e `code/lantern/kit.py`.
- **Correções e extensões das ferramentas** (`run_all.py`, `make_provenance.py`, `verify_trail.py`, testes, CI,
  documentação) são bem-vindas como pull requests.

O ramo `main` só aceita mudanças por pull request: as verificações de CI `verify (3.11)`, `verify (3.12)` e `lint` precisam
passar num ramo atualizado com o `main`, os commits são assinados e a mesclagem é por squash (ADR 0015). O CI instala os
pacotes por hash a partir de `.github/requirements/`; um pull request que muda uma dependência regenera esses arquivos com o
comando do cabeçalho deles.

Antes de abrir um pull request, na raiz do repositório:

```bash
uv run --project . --python 3.12 --extra dev python run_all.py     # deve terminar em "provenance verified"
uvx ruff check . && uvx ruff format --check .
uvx interrogate -f 100 code scripts tests run_all.py make_provenance.py verify_trail.py
uvx --from "reuse[charset-normalizer]" reuse lint
```

Qualquer mudança em `code/`, `scripts/`, `tests/`, `data/`, `colab/`, `timestamps/`, `bundles/` ou `output/` muda o
`chain_hash`; quem o recalcula é quem mantém o repositório, com `python make_provenance.py`, na versão que aceita a mudança. Arquivos
Python novos levam o cabeçalho SPDX e um docstring de módulo no estilo numpy, e toda função leva um docstring no estilo numpy.

**Política de testes.** Funcionalidade nova de peso vem com testes no mesmo pull request: um módulo, script ou número
publicado novo ganha um arquivo `tests/test_*.py` (ou casos novos no existente) que a suíte automática executa, e o CI
bloqueia a mesclagem se falhar. Os testes de um número publicado afirmam o valor registrado em `data/paper_numbers.json`.

Relatos de reprodução valem tanto quanto correções: se `run_all.py` falhar na sua máquina, diga qual plataforma, versão do
Python e das bibliotecas usou e cole a linha que falhou.

A participação segue o [Código de Conduta](CODE_OF_CONDUCT.pt-BR.md).
