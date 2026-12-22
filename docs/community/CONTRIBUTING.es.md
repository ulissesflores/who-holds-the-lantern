<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# Contribuir

[English](../../CONTRIBUTING.md) · [Português (Brasil)](CONTRIBUTING.pt-BR.md) · **Español** · [Italiano](CONTRIBUTING.it.md) · [עברית](CONTRIBUTING.he.md)

Este repositorio acompaña una evaluación terminada. Sus preinscripciones, salidas, el código que se ejecutó y los
sellos de tiempo están congelados: sus hashes se registraron y se sellaron, así que esos archivos no se editan, no se mueven
ni se reformatean. En la práctica:

- **Los errores en un archivo congelado** no se corrigen en el sitio. Se anotan, con fecha, en `data/ERRATA.md`, con su
  consecuencia. Si encuentras uno, abre una issue que cite el archivo, la línea y qué está mal.
- **Los análisis nuevos** no cambian un veredicto registrado. Van en un documento aparte y con fecha y, si necesitan código,
  en archivos nuevos marcados como post hoc, como `scripts/table7_contrasts.py` y `code/lantern/kit.py`.
- **Las correcciones y ampliaciones de las herramientas** (`run_all.py`, `make_provenance.py`, `verify_trail.py`, pruebas,
  CI, documentación) son bienvenidas como pull requests.

La rama `main` solo acepta cambios mediante pull request: las comprobaciones de CI `verify (3.11)`, `verify (3.12)` y `lint`
deben pasar en una rama al día con `main`, los commits van firmados y la fusión es por squash (ADR 0015). El CI instala los
paquetes por hash desde `.github/requirements/`; un pull request que cambie una dependencia regenera esos archivos con el
comando de su cabecera.

Antes de abrir un pull request, desde la raíz del repositorio:

```bash
uv run --project . --python 3.12 --extra dev python run_all.py     # debe terminar en "provenance verified"
uvx ruff check . && uvx ruff format --check .
uvx interrogate -f 100 code scripts tests run_all.py make_provenance.py verify_trail.py
uvx --from "reuse[charset-normalizer]" reuse lint
```

Cualquier cambio en `code/`, `scripts/`, `tests/`, `data/`, `colab/`, `timestamps/`, `bundles/` o `output/` cambia el
`chain_hash`; lo recalcula quien mantiene el repositorio con `python make_provenance.py` en la versión que acepta el cambio. Los archivos
Python nuevos llevan la cabecera SPDX y un docstring de módulo al estilo numpy, y cada función lleva un docstring al estilo numpy.

**Política de pruebas.** La funcionalidad nueva de peso llega con pruebas en el mismo pull request: un módulo, script o
número publicado nuevo recibe un archivo `tests/test_*.py` (o casos nuevos en el existente) que la suite automática ejecuta,
y el CI bloquea la fusión si falla. Las pruebas de un número publicado afirman el valor registrado en `data/paper_numbers.json`.

Los informes de reproducción valen tanto como los parches: si `run_all.py` falla en tu máquina, di qué plataforma, versión de
Python y de las bibliotecas usaste y pega la línea que falló.

La participación se rige por el [Código de Conducta](CODE_OF_CONDUCT.es.md).
