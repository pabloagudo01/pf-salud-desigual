# La salud desigual de la población española

**Práctica final · Visualización de datos (UOC) · Pablo Agudo Moreno · 29 de diciembre de 2026**

Pieza editorial interactiva construida con los **microdatos de la Encuesta de Salud de España (ESdE) de 2023 y 2025** (INE y Ministerio de Sanidad). A través de nueve secciones y once gráficos SVG hechos a medida con D3.js —más un mapa de fichas y un explorador de perfiles—, la historia responde a una pregunta sencilla: **¿a quién le va peor y por qué?**

**Visualización publicada:** <https://pabloagudo01.github.io/pf-salud-desigual/>  
**Repositorio:** <https://github.com/pabloagudo01/pf-salud-desigual>

## La idea principal

En 2025, una mujer de clase trabajadora declara buena o muy buena salud **29,2 puntos menos** que un hombre de clase alta (51,8 % frente a 81,0 %). Con la población de 15 y más años ponderada con el factor oficial de cada ola:

- **La salud baja con la clase y con la edad.** La buena salud pasa del 76,2 % en la clase I al 58,5 % en la clase VI, y del 81,1 % (15–29 años) al 39,8 % (75 y más). En las mujeres de 15–29 años, *mala o muy mala salud* no llega al 5 % en ninguna clase; en las de 75 y más va del 13,8 % (clase I) al 24,8 % (clase IV).
- **El género atraviesa todos los indicadores.** Las mujeres declaran menos buena salud (59,4 % frente a 71,1 %), más depresión (19,6 % frente a 12,8 %), más limitación (24,4 % frente a 17,8 %) y más barreras de acceso (espera: 39,0 % frente a 30,2 %). Además son el **57,6 % de quienes cuidan** y, entre las personas cuidadoras, dedican 20 o más horas semanales a cuidar con más frecuencia las mujeres (36,5 %) que los hombres (29,6 %).
- **Los hábitos siguen a la renta, salvo el alcohol.** Obesidad, sedentarismo y tabaco diario descienden al subir la renta; el consumo intensivo de alcohol no dibuja esa gradiente (12,7 % en la clase I frente a 8,9 % en la VI).
- **El territorio importa; la renta de la comunidad, poco.** La buena salud va de 75,3 % (Ceuta) a 59,1 % (Galicia), pero la correlación con la renta neta media de la comunidad (ECV 2025) es débil en 2025 (*r* = 0,06) y ni siquiera mantiene el signo de 2023 (*r* = −0,32). Con 19 territorios, no es una ley.
- **Entre 2023 y 2025 casi todo ha empeorado.** La buena salud cae 5,8 pp (las mujeres, 7,2 pp), la cronicidad sube 8,5 pp, la depresión 1,6 pp, la obesidad 2,1 pp, el consumo intensivo de alcohol 2,6 pp y la falta de asistencia por lista de espera **12,7 pp** (del 22,1 % al 34,8 %).
- **Las barreras no se reparten igual.** La lista de espera afecta de forma parecida a todos los tramos de renta (32,6 %–36,3 %), pero el coste de la atención dental va del 19,0 % en el tramo más bajo al 5,7 % en el más alto. En 2025, el 24,4 % de quienes necesitaron atención de salud mental no la recibió (26,4 % de las mujeres).

## Qué contiene la pieza

| Sección | Contenido | Interacción |
|---|---|---|
| Portada | Titular, entradilla y cuatro cifras clave de la ola activa | Selector de ola **2023 / 2025** en la barra superior |
| 01 · Contexto | Qué mide la ESdE, ponderación, clase e ingresos, cómo leer las olas, ficha de muestra | Tabla desplegable |
| 02 · Clase y edad | Mapa de calor edad × clase (mala salud, limitación y depresión) | Selector de indicador y de sexo; celdas enfocables con ficha |
| 03 · Género y salud mental | Dos mancuernas mujer/hombre por clase: depresión y 20+ h de cuidado | Ficha emergente y tablas |
| 04 · Hábitos | Cuatro mini-múltiplos por tramo de renta: obesidad, sedentarismo, tabaco, alcohol | Fichas y tablas |
| 05 · Territorio | Mapa de fichas por comunidad autónoma y dispersión renta × indicador | Selector de indicador, clic o teclado sobre el mapa, sincronizado con la dispersión; aviso de la anomalía de depresión de 2023 |
| 06 · Evolución | 19 indicadores 2023 → 2025 y desglose por sexo, edad, clase e ingresos | Selector de indicador; indicadores marcados con † por cambio de cuestionario |
| 07 · Barreras | Cinco barreras de acceso por ingresos o por tamaño de municipio | Segmento **Ingresos / Tamaño de municipio** |
| 08 · Explorador | Nueve indicadores para cualquier perfil sexo × edad × clase | Tres selectores; la celda más pequeña tiene 226 casos (el código avisa si bajara de 100) |
| 09 · Método | Conciliación con las cifras del INE (según la ola activa) y enlaces a la memoria y al código | Tabla desplegable y enlaces |

Toda la pieza funciona sin servidor: abriendo `web/index.html` con `file://` o sirviendo la carpeta `web/` con cualquier servidor estático. D3 v7 y los datos (`web/data/story_data.js`, generado por el pipeline) van en local.

## Estructura del proyecto

```
data/raw/esde/{2023,2025}/   Microdatos originales de la ESdE (adulto, hogar, menor) + diccionarios
data/raw/ine_ecv/             Renta neta media por persona por CCAA (ECV 2025, tabla 49145)
data/processed/               Agregados en CSV, reconciliación, calidad y story_data.json
src/config.py                 Dimensiones, etiquetas, indicadores y cifras oficiales de referencia
src/load.py                   Carga de microdatos y utilidades ponderadas
src/indicators.py             Construcción de los 21 indicadores y de las variables derivadas
src/build_data.py             Pipeline completo: microdatos → CSV → web/data/story_data.js
src/validate.py               Validación: recálculo, conciliación con el INE, coherencia y archivos
tests/                        Pruebas unitarias de indicadores y de integración de salidas (21)
web/                          Sitio estático: index.html, assets/ (CSS, JS, D3, memoria.pdf) y data/
docs/                         Memoria, guion del vídeo, declaración de IA, fuentes y checklist
docs/entrega/                 Portada LaTeX y QR del PDF de entrega
scripts/build_pdf_entrega.sh  Genera los PDF de memoria y declaración de IA
entrega/                      Copias con el nombre oficial para el aula virtual (en .gitignore)
video/                        Grabación original del vídeo, sin editar (en .gitignore)
run_all.sh                    Agregados + validación + pruebas
requirements.txt              Dependencias de Python
LICENSE                       MIT para el código; CC BY 4.0 para datos derivados y textos
```

## Ejecutar en local

Requisitos: Python 3.11 o superior (`pandas`, `numpy`, `pyarrow`, `scipy`, `pytest`; `pymupdf` solo para regenerar los PDF). Ver `requirements.txt`.

```bash
# 1. (Opcional) entorno virtual e instalación
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Regenerar agregados, validar cifras y pasar las pruebas (~15 s)
./run_all.sh
#    equivale a: python3 src/build_data.py && python3 src/validate.py && python3 -m pytest -q

# 3. Ver la visualización
python3 -m http.server 8000 --directory web
#    abrir http://localhost:8000/   (o abrir web/index.html directamente)
```

El pipeline lee los microdatos de `data/raw/esde/` (incluidos en el repositorio, 9 MB) y la renta de `data/raw/ine_ecv/renta_ccaa_ecv2025.json`, y escribe `data/processed/*.csv`, `data/processed/story_data.json` y `web/data/story_data.js`. No necesita conexión a internet.

### Regenerar los PDF

```bash
./scripts/build_pdf_entrega.sh
```

Requiere `pandoc`, `xelatex` (probado con TinyTeX y las fuentes Iowan Old Style, Avenir Next y Menlo) y `pymupdf`. Genera `docs/memoria.pdf` (copia en `web/assets/memoria.pdf`), `docs/declaracion_ia.pdf`, `entrega/PF_Memoria_Pablo_Agudo.pdf` (portada + memoria) y, si aún no existe, `entrega/PF_Declaracion_IA_Pablo_Agudo.pdf`. Si esa copia ya está firmada, el script no la sobrescribe.

## Datos y método en una página

- **Fuente:** INE y Ministerio de Sanidad, *Encuesta de Salud de España 2023* (resultados 27-05-2025; campo de agosto de 2023 a agosto de 2024) y *Encuesta de Salud de España 2025* (cuarta ola europea EHIS; resultados 20-10-2026; campo de abril de 2025 a marzo de 2026). Microdatos descargados de <https://www.ine.es/ftp/microdatos/salud/datos_2023.zip> y `datos_2025.zip`. Renta por comunidad: INE, *Encuesta de Condiciones de Vida 2025*, tabla 49145 (renta neta media por persona, año 2025).
- **Población de estudio:** personas de 15 y más años (módulo de adultos), ponderadas con `FACTORADULTO`. La obesidad se restringe a 18 y más años. Las variables de clase social (`CLASE_PR`) e ingresos del hogar (`INGRESOS`) y el tamaño de municipio (`ESTRATO`) se toman del fichero de hogar y se enlazan por `IDENTHOGAR`.
- **Tamaño muestral:** 21.032 adultos en 2023 (41,9 millones representados) y 21.641 en 2025 (42,8 millones); 21.077 y 21.905 hogares; 3.641 y 4.320 menores (usados solo en la conciliación con cifras de toda la población).
- **Indicadores:** 21 (19 comparables entre olas y 2 solo de 2025: necesidad y falta de atención de salud mental). Cada uno tiene una base explícita (población que necesitó la atención, personas cuidadoras, etc.), se define en `src/config.py` y se calcula en `src/indicators.py`.
- **Sin imputación:** los «no contesta» / «no consta» quedan fuera del indicador; las bases de cada figura se muestran en las notas y en `data/processed/calidad.csv`.
- **Ponderación:** porcentajes y medias ponderadas con el factor oficial de cada ola. Las correlaciones territoriales se calculan sin ponderar por comunidad (19 puntos).
- **Conciliación con el INE:** los datos reproducen las cifras oficiales cuando se usa su misma base. La única diferencia sistemática es la población de referencia: las notas de prensa del INE dan la buena salud de **toda** la población (68,3 % en 2025; 74,0 % en 2023), que incluye a los menores de 15 años. Con toda la población nuestros microdatos dan 68,26 % y 74,01 %. Esta historia usa 15+ (65,1 % y 70,9 %) para poder cruzar salud con clase, ingresos y cuidados. La tabla completa está en `data/processed/reconciliacion.csv`, en la sección 09 de la web (que sigue la ola activa) y en la memoria.

### Decisiones que cambian cifras respecto al primer borrador (PR1)

1. **Horas de cuidado:** no se promedian códigos ordinales. Los tramos de la variable `T3` cambian entre olas (3 tramos en 2023; 6 en 2025); se informa del **% de personas cuidadoras que dedican 20 o más horas semanales** (2023: código 3; 2025: códigos 4–6), que es comparable, y solo en 2025 se añade el % de 40 o más horas.
2. **Limitación por problema de salud:** en 2023 se usa `C3a` (limitación grave o no grave); en 2025, `C3a1` (grado) **y** `C3a2 = 1` (duración ≥ 6 meses). La prevalencia pasa de 27,30 % a 21,16 % (−6,1 pp) y se marca con **†** porque el cuestionario cambió: no se lee como mejora.
3. **Antidepresivos:** `K3_14a` solo se pregunta si se han tomado medicamentos recetados en las dos semanas previas (`K1 = 1`). Quienes no tomaban medicamentos (`K1 = 2`) cuentan como «no»; `K1 = 1` y `K3_14a = 9` se excluyen. Resultado: 6,31 % (2023) y 7,59 % (2025).
4. **Consumo intensivo de alcohol:** `R3` de 01 a 06 (al menos una vez al mes); los blancos cuentan como «no» y el código 99 se excluye de nuestra base (7,98 % / 10,53 %). La base del INE incluye los «no consta» y da 7,80 % / 10,21 %, que es lo publicado (7,8 / 10,2). Ambas cifras se muestran en la conciliación.
5. **Salud percibida:** la variable correcta es `C1` (no el primer borrador); buena salud = códigos 1–2 de cinco.
6. **Anomalía territorial de 2023:** la depresión por comunidad en 2023 muestra valores atípicos en Comunitat Valenciana (27,3 % bruto) y Melilla (2,2 %) que no aparecen en 2025. La web carga un aviso al seleccionar depresión en 2023 y no se construyen conclusiones territoriales con esa ola.
7. **Renta:** se usa la renta neta media por persona de la ECV 2025 por comunidad (tabla 49145, 15.620 € de media nacional) en lugar del Atlas de renta; Eurostat EHIS no se usa (el ámbito es España).

## Verificación

- `python3 src/build_data.py`: regenera todos los agregados (~10 s).
- `python3 src/validate.py`: **5.408 comprobaciones** (tamaño de muestra, recálculo independiente de todos los indicadores nacionales y por sexo desde los microdatos, conciliación con las cifras del INE, coherencia interna de las tablas, evolución, avisos metodológicos y archivos publicados).
- `python3 -m pytest -q`: 21 pruebas unitarias y de integración.
- La página se ha revisado en Chromium a 1440, 768 y 390 px: sin errores de consola, sin desbordamiento horizontal, con el selector de ola, los selectores, el mapa (clic y teclado), la dispersión sincronizada, el explorador, las tablas desplegables, la conciliación con el INE y `prefers-reduced-motion` funcionando.
- El flujo de publicación (`.github/workflows/pages.yml`) ejecuta la validación y las pruebas antes de desplegar `web/` en GitHub Pages.

## Publicación

El repositorio es público e incluye todo lo necesario para reproducir la pieza: microdatos originales, pipeline, pruebas, web, documentación y licencia. GitHub Pages sirve la carpeta `web/` mediante la acción `actions/deploy-pages` (rama `main`).

- Sitio: <https://pabloagudo01.github.io/pf-salud-desigual/>
- Repositorio: <https://github.com/pabloagudo01/pf-salud-desigual>
- Memoria: <https://pabloagudo01.github.io/pf-salud-desigual/assets/memoria.pdf>

Para actualizar el sitio basta con hacer *push* a `main`; el flujo de trabajo valida, prueba y despliega.

## Licencia y cita

- **Código** (`src/`, `tests/`, `web/assets/charts.js`, `scripts/`): licencia MIT (ver `LICENSE`).
- **Agregados, textos y documentación**: CC BY 4.0, con atribución a Pablo Agudo Moreno.
- **Microdatos y cifras originales**: © INE y Ministerio de Sanidad, reutilizables con la licencia de reutilización de la información (CC BY 4.0). Cita: INE, *Encuesta de Salud de España 2023 y 2025* (microdatos) e INE, *Encuesta de Condiciones de Vida 2025*, tabla 49145.

## Documentación

- `docs/memoria.md` / `docs/memoria.pdf` — memoria del proyecto (metodología, decisiones, conciliación con el INE, hallazgos, storytelling, límites, conclusiones y uso de IA).
- `docs/guion_video.md` — guion del vídeo de 4–6 minutos, con el mapa respecto a la rúbrica y la ruta de demostración.
- `docs/declaracion_ia.md` / `docs/declaracion_ia.pdf` — declaración de uso de inteligencia artificial.
- `docs/fuentes.md` — fuentes, licencias y tabla de correspondencia de variables.
- `docs/checklist_entrega.md` — control de entrega y cifras de referencia.

## Uso de inteligencia artificial

He utilizado un asistente de IA generativa como ayuda parcial para la redacción y la claridad de los textos, para partes del código de la web (HTML, CSS y D3) y para resolver dudas técnicas del pipeline en Python. Todas las cifras se calcularon y se validaron con el pipeline del repositorio; la idea, las preguntas, la selección de indicadores, las decisiones metodológicas, el diseño, la interpretación y las conclusiones son míos. El vídeo lo he grabado, presentado y narrado yo, sin intervención de IA. El detalle está en `docs/declaracion_ia.md`.
