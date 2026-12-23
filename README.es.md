<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-es-dark.svg">
  <img src="assets/brand/banner-es-light.svg" width="100%" alt="¿Quién sostiene la linterna? Lo que demuestra el teorema platónico de Balestriero y LeCun, y lo que las sombras no muestran. Ocho estudios registrados preguntan de qué depende la convergencia que promete el teorema: el emparejamiento, la geometría del renderizado, el ruido de observación, el codificador que lee las descripciones y dónde se lee la representación.">
</picture>

<h3>Ocho estudios registrados preguntan de qué depende la convergencia que promete el teorema: el emparejamiento, la geometría del renderizado, el ruido de observación, el codificador que lee las descripciones y dónde se lee la representación.</h3>

[![code license: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![documents: CC BY 4.0](https://img.shields.io/badge/documents-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![tests](https://img.shields.io/badge/tests-664_passed%2C_4_skipped-brightgreen.svg)](tests/)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_chain-blueviolet.svg)](output/hash-chain.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/who-holds-the-lantern/blob/main/colab/replication.ipynb)
[![CI](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/who-holds-the-lantern/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/who-holds-the-lantern/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/who-holds-the-lantern)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18452/badge)](https://www.bestpractices.dev/projects/18452)

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español** · [Italiano](README.it.md) · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-es-dark.svg">
  <img src="assets/brand/findings-es-light.svg" width="100%" alt="Cuatro resultados. Estudio 2b: predicciones congeladas antes del entrenamiento cumplen la regla registrada en 94 de 96 celdas informativas; la parte entre modalidades, sola, vale en 95. Estudio 7: tres codificadores de texto congelados eligen subespacios distintos del mismo emparejamiento de descripciones, R ,224 a ,437 frente a ,972 al azar, k = 32. Estudio 4: leer el modelo de siguiente token en [SEP] en vez de por la media sube el R@1 de 13,9 a 22,0, frente a 25,2 de la JEPA de buenas vistas, D = 3,13 puntos, no concluyente. Estudio 5: 157 de 172 elementos recalculables del artículo evaluado coinciden, cuatro de ellos con entradas que no imprime.">
</picture>

Este repositorio acompaña una evaluación de Balestriero y LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs" ([arXiv:2610.39302](https://arxiv.org/abs/2610.39302)), construida sobre la corrección de Li ([arXiv:2611.16182](https://arxiv.org/abs/2611.16182)). Ocho estudios se registraron antes de ejecutarse (Estudios 1, 2, 2b, 2c, 3, 4, 5 y 7; el Estudio 6 se diseñó y no se ejecutó), con sello de tiempo de OpenTimestamps y de RFC 3161, y el rastro de investigación se publica como una proyección encadenada por hash, en la que algunas entradas muestran solo su hash. Un kit de diagnóstico post hoc ([`code/lantern/kit.py`](code/lantern/kit.py), [`docs/kit.md`](docs/kit.md)) ejecuta el mismo censo con tus propios datos emparejados.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img src="assets/demo/verify-light.gif" width="100%" alt="Grabación de terminal: make_provenance.py --verify imprime el chain hash de la versión sellada, verify_trail.py termina con research trail verified y verify_paper_numbers.py termina con 169 de 169 números listados que coinciden con sus archivos congelados.">
</picture>

<p align="center"><sub>Reproducción de las comprobaciones que no exigen descargas: el sello, el rastro de investigación y los números listados (la salida del terminal está en inglés). Guionizada con <a href="https://github.com/charmbracelet/vhs">vhs</a> en <a href="assets/demo/">assets/demo/</a>; grabada después del sello final y regrabada después de cualquier sello nuevo.</sub></p>

> [!IMPORTANT]
> **Hallazgo.** En mundos sintéticos, predicciones calculadas a partir de un óptimo en forma cerrada y congeladas antes del entrenamiento acertaron la discordancia entre codificadores lineales de dos modalidades en 95 de 96 celdas informativas; 94 cumplen la regla registrada, que también comprueba dos codificadores de la misma modalidad (Estudio 2b).
>
> - El Estudio 2b se registró después del Estudio 2, en el que una celda de control falló en las ocho combinaciones.
> - En un conjunto de descripciones de imágenes, tres codificadores de texto congelados eligen subespacios distintos del mismo emparejamiento (Estudio 7). La diferencia registrada de R@1 entre un modelo de siguiente token y una JEPA no es concluyente con tres semillas (Estudio 4).
> - El repositorio repite comprobaciones numéricas del teorema (Estudio 1). No lo demuestra ni lo refuta.

El artículo que presenta estos estudios aún no se ha publicado. Esta página describe solo lo que contiene el repositorio.

## Qué aporta

1. Una predicción de cuánto discrepan dos codificadores lineales de modalidades distintas, calculada a partir de un óptimo en forma cerrada con ruido de evaluación simulado, congelada antes del entrenamiento y luego puesta a prueba (95 de 96 celdas informativas; 94 cumplen la regla conjunta, Estudio 2b), y una prueba de una explicación por operador para codificadores flexibles en mundos sintéticos (Estudio 2c).
2. Un censo del operador de pares de descripciones en tres codificadores de texto congelados (Estudio 7) y una auditoría de lectura de la predicción del siguiente token frente a un modelo de texto de incrustación conjunta (Estudio 4). Examinan dos decisiones: el codificador y la lectura.
3. Un registro que cualquiera puede comprobar: preinscripciones con sello de tiempo de OpenTimestamps y de RFC 3161, una proyección pública del rastro de investigación encadenada por hash, un chain hash SHA-256, pruebas de las reglas de decisión y de las 169 entradas de `data/paper_numbers.json`, y un kit de diagnóstico post hoc.

## De un vistazo

| | |
| --- | --- |
| Qué es | Repositorio acompañante de una evaluación de arXiv:2610.39302, construida sobre arXiv:2611.16182; candidata a lanzamiento 1.0.0-rc1, [10.5281/zenodo.25534303](https://doi.org/10.5281/zenodo.25534303) |
| Estudios | Ocho, registrados antes de ejecutarse: 1, 2, 2b, 2c, 3, 4, 5 y 7; el Estudio 6 se diseñó y no se ejecutó ([`docs/findings.md`](docs/findings.md)) |
| Sellos de tiempo | 17 pruebas de OpenTimestamps (Bitcoin) y recibos de RFC 3161 (FreeTSA) sobre los preregistros y las cabezas del rastro de investigación ([`timestamps/README.md`](timestamps/README.md)) |
| Decisiones | 17 registros de decisión de arquitectura ([`docs/adr/`](docs/adr/README.md)) |
| Pruebas | 668 casos sobre las reglas de decisión y las 169 entradas de `data/paper_numbers.json`; 4 se omiten sin `matplotlib` |
| Reproducir | Vía 1: minutos en CPU, sin red una vez instaladas las dependencias. Vía 2: horas, y una GPU para el Estudio 4 ([`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)) |
| Entorno | Python 3.11 o 3.12; el entorno local está fijado en [`requirements.lock`](requirements.lock); el Estudio 4 se ejecutó en un entorno alojado, registrado en cada `DONE.json` de `output/study4/registered/` |
| No se distribuye | Imágenes y descripciones de Flickr30k, pesos de los codificadores y el código de origen (véase [`NOTICE`](NOTICE)) |

## Inicio rápido

Rederiva los archivos de decisión a partir de las salidas congeladas, ejecuta las pruebas, comprueba los números listados y el rastro de investigación y verifica el sello. No se repite ningún entrenamiento registrado, pero las pruebas entrenan modelos pequeños. La primera ejecución descarga las dependencias; las comprobaciones no usan la red:

```bash
uv run --project . --python 3.12 --extra dev python run_all.py
```

o, sin `uv`, instala [`requirements.txt`](requirements.txt) y ejecuta `python run_all.py`. Salida esperada, resumida (los tiempos varían; la salida está en inglés):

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

En otro sistema operativo u otra biblioteca de álgebra lineal, algunas de estas líneas dicen `bytes differ, ...` en lugar de `identical bytes`, y la línea del Estudio 2c cuenta los valores que difieren en celdas cuyo intervalo espectral está por debajo del mínimo de la banda, que ningún veredicto lee; [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) recoge lo medido en Linux y por qué ninguna decisión cambia (ADR 0014).

Las figuras se redibujan a partir de los archivos congelados con [`scripts/make_figures.py`](scripts/make_figures.py), y las imágenes de esta página con [`assets/brand/make_brand.py`](assets/brand/make_brand.py); ambos necesitan `matplotlib` 3.11 o posterior, que no forma parte del entorno congelado.

El [cuaderno de Colab](colab/replication.ipynb) apunta a la etiqueta `v1.0.0`, que aún no existe; en la primera celda de código, cambia `REF` por `v1.0.0-rc1`.

## Resultados

Cada fila se lee del archivo congelado de la última columna; [`docs/findings.md`](docs/findings.md) trae los detalles y los límites. El Estudio 6 se diseñó y no se ejecutó.

| Estudio | Pregunta | Resultado | Archivo congelado |
| --- | --- | --- | --- |
| 1 | ¿Se reproduce la teoría del artículo en el commit fijado del código de origen? | 37 de 37 casos de prueba del código de origen pasan; la mayor diferencia con las rederivaciones independientes es 5.3e-8 | `output/study1/` |
| 2 | ¿Qué minimizador elige el entrenamiento por gradiente? | Las ocho combinaciones son `faulty` (falla una celda de control) y la regla del 80% es `undecidable` | `output/study2/decision.json` |
| 2b | ¿Un óptimo en forma cerrada predice codificadores lineales con ruido de observación? | `formula_verified`: 94 de 96 celdas informativas y 36 de 36 controles negativos cumplen la regla conjunta. Solo la parte entre modalidades: 95 de 96. Celdas descriptivas, fuera del veredicto: 22 de 24 | `output/study2b/decision.json` |
| 2c | ¿Qué decide lo que aprende un codificador flexible de pares del mismo estado? | Cinco hipótesis confirmadas según sus reglas registradas (H5 en 5 de 6 mundos), sintético, una familia de codificadores; no se dice nada de modalidades reales | `output/study2c/decision.json` |
| 3 | ¿Cuál es el espectro del núcleo de pares de descripciones? (descriptivo) | 29.000 imágenes y 145.000 descripciones de Flickr30k; sin veredicto | `output/study3/results.json` |
| 4 | ¿Se replica la auditoría de lectura? (GPU, tres semillas) | D = 3,13 puntos, `inconclusive` según las bandas registradas; la auditoría de 10-NN mutuo se replica | `output/study4/decision.json` |
| 5 | ¿Los números citados en el artículo se siguen de sus propias cantidades? | 172 de 185 elementos son recalculables; 157 coinciden y 15 divergen (13 que las entradas redondeadas pueden explicar, 2 que no). Cuatro de los que coinciden usan entradas que el artículo no imprime | `output/study5/results.json` |
| 7 | ¿Codificadores distintos eligen el mismo subespacio del emparejamiento de descripciones? | `the encoder decides` en k = 32: R ,224 a ,437 entre codificadores frente a ,972 al azar | `output/study7/results.json` |

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig1-prediction-vs-measurement-es-dark.svg">
  <img src="output/figures/fig1-prediction-vs-measurement-es.svg" width="100%" alt="Figura 1: R predicho frente a R medido, en escala log-log, con la banda de tolerancia registrada; 94 de 96 celdas informativas y 36 de 36 controles confirman">
</picture></p>

Las predicciones congeladas de R cumplen la regla conjunta en 94 de 96 celdas informativas y en 36 de 36 controles negativos. De las dos celdas fuera de la banda de tolerancia, una falla en el R entre modalidades y la otra en el R entre codificadores de la misma modalidad (Estudio 2b).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig2-who-decides-es-dark.svg">
  <img src="output/figures/fig2-who-decides-es.svg" width="100%" alt="Figura 2: discordancia entre semillas frente al ruido de observación en mundos suaves y sin estructura, y predicción frente a medida entre modalidades">
</picture></p>

(a) En mundos sin estructura, la discordancia entre semillas en el extremo fiel es de ,578 a ,628; en el nivel de ruido de la mayor brecha del operador es menor que en los dos extremos de la rejilla; (b) las celdas entre modalidades de la banda coinciden con la predicción del operador en 30 de 30 (Estudio 2c, sintético).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig3-census-es-dark.svg">
  <img src="output/figures/fig3-census-es.svg" width="100%" alt="Figura 3: R entre mitades en k = 32 y 128 frente a un emparejamiento permutado, y R entre los subespacios de tres codificadores frente al azar">
</picture></p>

En k = 32 el emparejamiento de descripciones identifica un subespacio en cada uno de tres codificadores congelados (R entre mitades cerca de ,04, frente a cerca de ,72 con emparejamiento permutado), y los subespacios de codificadores distintos difieren: R ,224 a ,437 frente a ,972 al azar (Estudio 7).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/fig4-readout-es-dark.svg">
  <img src="output/figures/fig4-readout-es.svg" width="100%" alt="Figura 4: R@1 y 10-NN mutuo por semilla para la JEPA de buenas vistas y el modelo de siguiente token leído en [SEP] o por la media; D = 3,13 puntos">
</picture></p>

Leer el modelo de siguiente token en [SEP] deja D = 3,13 puntos a la JEPA de buenas vistas, no concluyente según la banda registrada de 2,0 puntos; G_s supera ,25 en cada semilla; la auditoría de 10-NN mutuo se replica (Estudio 4).

Las figuras se dibujan a partir de los archivos congelados con [`scripts/make_figures.py`](scripts/make_figures.py) en los cinco idiomas de esta página; [`tests/test_figures.py`](tests/test_figures.py) comprueba los números en que se apoyan.

## Qué se afirma y qué no

**Afirmado**

- Para codificadores lineales en los mundos sintéticos registrados, predicciones congeladas antes del entrenamiento acertaron la discordancia entre modalidades en 95 de 96 celdas informativas, y 94 cumplen la regla conjunta.
- En el emparejamiento de descripciones de un conjunto de datos, tres codificadores de texto congelados eligen subespacios distintos en k = 32 (R ,224 a ,437, frente a ,972 al azar).
- Leer el modelo de siguiente token en [SEP] reduce la distancia a la JEPA de buenas vistas a 3,13 puntos; con tres semillas la regla registrada es no concluyente.
- 157 de los 172 elementos recalculables del artículo evaluado coinciden, cuatro de ellos con entradas que no imprime; dos divergencias no se explican por redondeo.

**No afirmado**

- **Que el teorema se demuestre o se refute aquí.** El Estudio 1 repite comprobaciones numéricas de sus enunciados; no son una demostración.
- **Que los hallazgos se extiendan a modalidades reales u otras familias de codificadores.** Los Estudios 2b y 2c son sintéticos; el Estudio 2c cubre una familia de codificadores.
- **Que las descripciones identifiquen su imagen.** El censo del Estudio 7 no lo prueba y cubre el lado del texto de un conjunto de datos.
- **Que el Estudio 4 resuelva la auditoría de lectura del artículo.** En R@1, tres semillas dan una prueba de poco poder y el veredicto registrado es `inconclusive`; solo la parte de 10-NN mutuo se replica según su regla.
- **Nada del kit post hoc ni de los contrastes sobre la Tabla 7 impresa.** Están marcados como post hoc y ninguna afirmación se apoya en ellos.
- **El Estudio 6.** Se diseñó y no se ejecutó.

**Congelado, no re-ejecutable bit a bit**

- El entrenamiento en GPU del Estudio 4 (entorno A100 alojado), los propios entornos alojados y las descargas de terceros.
- Los sellos de tiempo: atestiguan fechas y no pueden regenerarse.
- Las matrices de incrustación del Estudio 7 quedan fuera del repositorio; sus hashes están en `output/study7/results.json`.

## Integridad

Un `chain_hash` SHA-256 sella los 872 archivos listados en `output/SHA256SUMS.txt`: código, pruebas, evidencia congelada y resultados congelados. El rastro público y las pruebas de OpenTimestamps se comprueban aparte, y `verify_paper_numbers.py` queda fuera del sello. El `chain_hash` de abajo es el de esta versión (leído de [`output/provenance.json`](output/provenance.json)); cambia siempre que cambia un archivo sellado.

```text
f2d7ac9280a250da463a5e69d335131ea16b0fec76b15126a8a593e5f32c3b26
```

```bash
python make_provenance.py --verify          # recalcula el sello
shasum -a 256 -c output/SHA256SUMS.txt      # cada archivo sellado, con herramientas estándar
python verify_trail.py                      # el rastro de investigación público
python verify_paper_numbers.py              # las 169 entradas de data/paper_numbers.json
```

`verify_trail.py` también lista los archivos del repositorio que cambiaron desde su último registro; esa lista es informativa, y el comando termina con `research trail verified`. El README, los documentos de `docs/` además del rastro, las imágenes y las grabaciones quedan fuera del sello. Para comprobar tú mismo un sello de tiempo (el cliente `ots` es `pip install opentimestamps-client`; `ots verify` necesita un nodo Bitcoin local; sin él, compara la raíz de Merkle que muestra `ots -v info` con un explorador de bloques público):

```bash
cd timestamps
openssl ts -verify -in preregistration.sha256.tsr -queryfile preregistration.sha256.tsq \
  -CAfile freetsa-cacert.pem -untrusted freetsa-tsa.crt    # última línea: Verification: OK
ots info preregistration.sha256.ots                        # las atestaciones se listan sin conexión con `ots info`
ots verify preregistration.sha256.ots
```

Lo que sella cada marca está en [`timestamps/README.md`](timestamps/README.md); el rastro de investigación se explica en [`docs/research-trail/README.md`](docs/research-trail/README.md).

## Documentación

| Documento | Qué responde |
| --- | --- |
| [`docs/findings.md`](docs/findings.md) | Qué halló cada estudio, con el archivo de cada número |
| [`docs/adr/`](docs/adr/README.md) | Por qué el repositorio está construido así: diecisiete registros de decisión |
| [`docs/kit.md`](docs/kit.md) | Cómo ejecutar el censo de descripciones con tus datos (post hoc) |
| [`docs/code-reference.md`](docs/code-reference.md) | Archivo por archivo: propósito, entradas y salidas del código sellado |
| [`docs/research-trail/`](docs/research-trail/README.md) | La proyección pública del rastro de investigación encadenado por hash |
| [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) | Qué se re-ejecuta, qué no, y los dos sellos |
| [`timestamps/README.md`](timestamps/README.md) | Qué sella cada sello de tiempo y cómo verificarlo |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Cómo informar de un error o proponer una corrección |
| [`SECURITY.md`](SECURITY.md) | Cómo informar de un problema de seguridad |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | Las reglas de participación, en cinco idiomas |

Los documentos de investigación de `docs/`, los preregistros y las salidas congeladas están solo en inglés: un documento fechado y un archivo congelado no se traducen.

## Estructura

```text
code/lantern/ el paquete: teoría, los estudios, el kit post hoc
scripts/      los scripts que ejecutaron cada estudio; figuras como código
tests/        reglas de decisión y los números listados, como aserciones
data/         preregistros, enmiendas, predicciones congeladas, fe de erratas
output/       resultados congelados, el sello, las figuras
timestamps/   pruebas de OpenTimestamps y de RFC 3161
bundles/      copias del código de corridas registradas, con hash previo a la corrida (el Estudio 4 no tiene)
docs/         hallazgos, el kit, la referencia del código, registros de decisión, el rastro de investigación
colab/        cuaderno de replicación (se abre en Google Colab) y los cuadernos de los Estudios 2 y 4
assets/       banner, tarjetas, figuras para páginas oscuras, la marca del laboratorio, grabaciones de terminal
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

## Cita

Cita el software como sigue. [`CITATION.cff`](CITATION.cff) trae los metadatos de cita en un formato que leen las herramientas de citación.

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

## Licencia

Código fuente bajo **Apache-2.0** ([`LICENSE`](LICENSE)); documentos, datos, figuras y salidas congeladas bajo **CC BY 4.0** ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt)). La marca del laboratorio en `assets/brand/` queda fuera de ambas licencias. El material y los términos de terceros están en [`NOTICE`](NOTICE); [`REUSE.toml`](REUSE.toml) declara la política archivo por archivo.

## Referencias ancla

- Artículo evaluado: <https://arxiv.org/abs/2610.39302>
- Corrección en la que se apoya: <https://arxiv.org/abs/2611.16182>
- Código de origen: <https://github.com/galilai-group/prh-proof>
- OpenTimestamps: <https://opentimestamps.org>
- FreeTSA (RFC 3161): <https://freetsa.org>
