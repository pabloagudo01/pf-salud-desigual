# Fuentes, licencias y correspondencia de variables

**Proyecto:** La salud desigual de la población española · Práctica final · Visualización de datos (UOC)  
**Autor:** Pablo Agudo Moreno · **Cierre:** 29 de diciembre de 2026

## 1. Fuentes de datos

| Fuente | Contenido usado | Enlace | Fecha de consulta | Licencia |
|---|---|---|---|---|
| INE y Ministerio de Sanidad, *Encuesta de Salud de España 2023* (ESdE 2023) | Microdatos de adultos (15+), hogares y menores (0–14), en parquet, con diccionarios y registro de diseño | <https://www.ine.es/ftp/microdatos/salud/datos_2023.zip> | 28-12-2026 | Reutilización de la información del INE (CC BY 4.0) |
| INE y Ministerio de Sanidad, *Encuesta de Salud de España 2025* (cuarta ola europea EHIS) | Microdatos de adultos (15+), hogares y menores (0–14), en parquet, con diccionarios y registro de diseño | <https://www.ine.es/ftp/microdatos/salud/datos_2025.zip> | 28-12-2026 | Reutilización de la información del INE (CC BY 4.0) |
| INE, nota de prensa ESdE 2023 (27-05-2025) | Cifras oficiales de contraste (buena salud de toda la población, cronicidad, depresión, tabaco, obesidad, alcohol) | <https://www.ine.es/dyngs/Prensa/ESdE2023.htm> | 28-12-2026 | CC BY 4.0 |
| INE, nota de prensa ESdE 2025 (20-10-2026) | Cifras oficiales de contraste y contexto de resultados | <https://www.ine.es/dyngs/Prensa/ESdE2025.htm> | 28-12-2026 | CC BY 4.0 |
| INE, *Encuesta de Condiciones de Vida 2025* (ECV), tabla 49145 | Renta neta media por persona y año por comunidades y ciudades autónomas (año 2025; media nacional 15.620 €) | <https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/49145?nult=1> · <https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736176952> | 28-12-2026 | CC BY 4.0 |

**Calendario de las olas (según las notas de prensa del INE):**

- **2023:** trabajo de campo de agosto de 2023 a agosto de 2024; resultados publicados el 27 de mayo de 2025.
- **2025:** cuarta ola europea de la Encuesta Europea de Salud (EHIS); trabajo de campo de abril de 2025 a marzo de 2026; resultados publicados el 20 de octubre de 2026.

**Cita recomendada:** INE, *Encuesta de Salud de España 2023 y 2025* (microdatos) e INE, *Encuesta de Condiciones de Vida 2025*, tabla 49145.

## 2. Copias locales y sumas de comprobación

Los microdatos originales no se modifican. Se guardan en:

```
data/raw/esde/2023/ESdE{adulto,hogar,menor}_2023/   md_*.parquet + dr_*.json + Leeme.txt
data/raw/esde/2025/ESdE{adulto,hogar,menor}_2025/   md_*.parquet + dr_*.json + Leeme.txt
data/raw/ine_ecv/renta_ccaa_ecv2025.json            19 territorios + total nacional
```

Los ZIP originales de descarga están en la carpeta de la PEC 2 del espacio de trabajo:

| Archivo | SHA-256 |
|---|---|
| `datos_2023.zip` | `6379d4c67dd5a6c6c53700438a54529ce174baaa5d2cd05e7ee323ac65c023d9` |
| `datos_2025.zip` | `0dbd4cfab4b8cfb9e1229f3a2e3a24d3ae080eddbb75984edb457e85defd05d1` |

## 3. Módulos y tamaños

| Ola | Módulo | Fichero | Filas | Unidades | Variables | Peso | Población representada |
|---|---|---|---:|---:|---:|---|---:|
| 2023 | Adulto (15+) | `md_ESdEadulto_2023.parquet` | 21.032 | 21.032 | 432 | `FACTORADULTO` | 41.929.276 |
| 2023 | Hogar | `md_ESdEhogar_2023.parquet` | 47.441 | 21.077 hogares | 54 | `FACTORHOGAR` | 19.336.699 |
| 2023 | Menor (0–14) | `md_ESdEmenor_2023.parquet` | 3.641 | 3.641 | 240 | `FACTORMENOR` | 6.399.754 |
| 2025 | Adulto (15+) | `md_ESdEadulto_2025.parquet` | 21.641 | 21.641 | 446 | `FACTORADULTO` | 42.813.719 |
| 2025 | Hogar | `md_ESdEhogar_2025.parquet` | 51.295 | 21.905 hogares | 54 | `FACTORHOGAR` | 19.680.160 |
| 2025 | Menor (0–14) | `md_ESdEmenor_2025.parquet` | 4.320 | 4.320 | 239 | `FACTORMENOR` | 6.251.631 |

- El fichero de adultos tiene **un adulto seleccionado por hogar** (no hay `IDENTHOGAR` duplicados). El fichero de hogar repite el hogar por miembro: se deduplica por `IDENTHOGAR` tras comprobar que las variables de hogar son constantes dentro del hogar.
- Todos los adultos enlazan con un hogar por `IDENTHOGAR` (100 %) y la comunidad autónoma de adulto y hogar coincide en el 100 % de los casos en ambas olas.
- Los menores solo se usan para reconciliar la cifra oficial de buena salud de **toda la población** (`B1m` y `FACTORMENOR`). El resto de indicadores se calcula sobre 15+ (obesidad, 18+).

## 4. Dimensiones y variables

| Dimensión | Fichero | Variable | Codificación usada | Categorías |
|---|---|---|---|---|
| Sexo | Adulto | `SEXOa` | 1 Hombre, 2 Mujer | Hombres / Mujeres |
| Edad | Adulto | `EDADa` | años cumplidos | 15–29, 30–44, 45–59, 60–74, 75+ |
| Clase social | Hogar | `CLASE_PR` | 1–6; 9 (no consta) excluido | I–VI (I = directivos y profesionales universitarios; VI = trabajadores no cualificados) |
| Ingresos del hogar | Hogar | `INGRESOS` | 01 `<1.100 €`; 02 `1.100–1.649`; 03 `1.650–2.299`; 04 `2.300–3.799`; 05 `≥3.800`; 99 excluido | 5 tramos de renta mensual del hogar |
| Tamaño de municipio | Hogar | `ESTRATO` | 0–2 → metro (≥100.000 hab. y capitales); 3–4 → medio; 5 → pequeño (10.000–20.000); 6 → rural (<10.000) | 4 hábitats |
| Comunidad autónoma | Hogar / Adulto | `CCAA` | 01–19 | 17 CCAA + Ceuta y Melilla |
| Hogar | Adulto y hogar | `IDENTHOGAR` | enlace 1:1 | — |
| Peso | Adulto | `FACTORADULTO` | factor oficial de la ola | — |

## 5. Indicadores

Todos se calculan en `src/indicators.py` con ponderación por `FACTORADULTO` y sin imputación. La base de cada uno es el conjunto de personas a las que se aplica la pregunta (no siempre toda la población).

| Clave | Indicador | Variable(s) | Códigos que cuentan | Base | Olas | Dirección |
|---|---|---|---|---|---|---|
| `good_health` | Buena o muy buena salud percibida | `C1` | 1 Muy bueno, 2 Bueno | 15+ | 2023, 2025 | más es mejor |
| `bad_health` | Mala o muy mala salud percibida | `C1` | 4 Malo, 5 Muy malo | 15+ | 2023, 2025 | menos es mejor |
| `chronic` | Enfermedad o problema crónico | `C2` | 1 Sí | 15+ | 2023, 2025 | menos es mejor |
| `limited` | Limitación por un problema de salud (≥ 6 meses) | 2023: `C3a`; 2025: `C3a1` y `C3a2` | 2023: `C3a` ∈ {1,2}; 2025: `C3a1` ∈ {1,2} **y** `C3a2` = 1 | 15+ | 2023, 2025 (†) | menos es mejor |
| `depression` | Cuadro depresivo activo | `CUADROS_DEPRESIVOS` | 1 Mayor/severo, 2 Otros | 15+ | 2023, 2025 | menos es mejor |
| `dep_major` | Cuadro depresivo mayor | `CUADROS_DEPRESIVOS` | 1 Mayor/severo | 15+ | 2023, 2025 | menos es mejor |
| `wellbeing` | Índice de bienestar general (0–100) | `INDICE_BIENESTAR` | media ponderada | 15+ | 2023, 2025 | más es mejor |
| `obesity` | Obesidad | `IMC` (`T_IMC`) | 4 Obesidad (IMC ≥ 30) | 18+ | 2023, 2025 | menos es mejor |
| `daily_smoker` | Fuma a diario | `Q1` | 1 Diario | 15+ | 2023, 2025 | menos es mejor |
| `inactive` | Sedentarismo en el tiempo libre | `O2` | 1 Sedentario | 15+ | 2023, 2025 | menos es mejor |
| `binge` | Consumo intensivo de alcohol mensual | `R3` | 01–06 (al menos una vez al mes) | 15+, blancos = 0, 99 excluido | 2023, 2025 | menos es mejor |
| `caregiver` | Cuida al menos una vez por semana | `T1` | 1 Sí | 15+ | 2023, 2025 | neutra |
| `care20` | Dedica ≥ 20 h semanales a cuidar | `T3` | 2023: 3 (≥20 h); 2025: 4–6 (≥20 h) | Personas cuidadoras (`T1` = 1) con `T3` válido | 2023, 2025 (†) | neutra |
| `antidep` | Antidepresivos o estimulantes (últimas 2 semanas) | `K1`, `K3_14a` | `K1` = 2 → 0; `K1` = 1 y `K3_14a` = 1 → 1; `K1` = 1 y `K3_14a` = 9 → ausente | 15+ | 2023, 2025 | neutra |
| `waiting` | Sin asistencia médica por lista de espera | `M1` | 1 Sí | `M1` ∈ {1,2} (necesitó asistencia médica) | 2023, 2025 | menos es mejor |
| `transport` | Sin asistencia médica por transporte | `M2` | 1 Sí | `M2` ∈ {1,2} | 2023, 2025 | menos es mejor |
| `cost_med` | Sin atención médica por problemas económicos | `M3_1` | 1 Sí | `M3_1` ∈ {1,2} (lo necesitó) | 2023, 2025 | menos es mejor |
| `cost_dent` | Sin atención dental por problemas económicos | `M3_2` | 1 Sí | `M3_2` ∈ {1,2} | 2023, 2025 | menos es mejor |
| `cost_meds` | Sin medicación recetada por problemas económicos | `M3_3` | 1 Sí | `M3_3` ∈ {1,2} | 2023, 2025 | menos es mejor |
| `unmet_mh` | Necesitó atención de salud mental y no la recibió | `M4` | 2 Sí, al menos en una ocasión no la recibió | `M4` ∈ {1,2} (la necesitó) | 2025 | menos es mejor |
| `mh_need` | Necesitó atención de salud mental | `M4` | 1 o 2 | 15+ | 2025 | neutra |

**Notas de codificación:**

- `CUADROS_DEPRESIVOS`: 1 Mayor/severo, 2 Otros, 3 Sin, 9 No consta → 9 excluido.
- `IMC` (`T_IMC`): 1 Peso insuficiente, 2 Normopeso, 3 Sobrepeso, 4 Obesidad, 9 No consta → 9 excluido; denominador 18+.
- `Q1`: 1 Diario, 2 Ocasional, 3 Exfumador, 4 Nunca, 9 No consta → 9 excluido.
- `O2`: 1 Sedentario, 2–4 alguna actividad, 9 No consta → 9 excluido.
- `R3`: 01–09 y 99 (No contesta). Los blancos significan que no bebió en los últimos 12 meses y cuentan como 0. El 99 se excluye de la base del proyecto y cuenta como no en la base oficial del INE (véase la conciliación).
- `T3`: 2023 → 1 `<10 h`, 2 `10–20 h`, 3 `≥20 h`; 2025 → 1 `<5 h`, 2 `5–10 h`, 3 `10–20 h`, 4 `20–30 h`, 5 `30–40 h`, 6 `≥40 h`. Por eso no se promedian códigos: se usa el umbral ≥ 20 h, presente en ambas olas. Solo en 2025 se informa del % ≥ 40 h.
- `M4`: 1 Sí, lo he necesitado y lo he recibido siempre; 2 Sí, lo he necesitado pero al menos en una ocasión no lo recibí; 3 No he necesitado atención sanitaria mental; 9 No contesta.
- `M5`: motivos de no recibir atención de salud mental (01–09, 99); se documenta pero no se usa como indicador principal.

## 6. Tratamiento de la no respuesta y de los pesos

- Los códigos 9 / 99 y los blancos quedan fuera del indicador, salvo en `binge` (el blanco es un «no» estructural) y `antidep` (`K1` = 2 cuenta como no porque la pregunta filtrada no se realiza).
- No se imputa ningún valor. La base de cada indicador y el número de casos excluidos están en `data/processed/calidad.csv` y en la nota de cada figura.
- Las estimaciones son proporciones ponderadas: `100 × Σ(w·y) / Σ(w·válidos)`, y medias ponderadas para el índice de bienestar. El tamaño de muestra que se muestra en las tablas (`n`) es el número de casos válidos sin ponderar.
- Las correlaciones territoriales usan los 19 valores por comunidad sin ponderar (cada punto es una comunidad) y se calculan con `scipy.stats.pearsonr` y `spearmanr`.

## 7. Renta por comunidad (ECV 2025)

`data/raw/ine_ecv/renta_ccaa_ecv2025.json` guarda la descarga de la tabla 49145 del INE (renta neta media por persona y año, año 2025). Se usan los 19 territorios; el total nacional (15.620 €) solo se muestra como referencia. La misma renta de 2025 se usa para los diagramas de dispersión de ambas olas: es una variable de contexto territorial, no una serie temporal.

## 8. Otras fuentes consultadas y no usadas

- **Atlas de renta de los hogares del INE:** se descartó porque la ECV ofrece la renta neta media por persona por comunidad con la desagregación y el año exactos que necesita el cruce territorial.
- **Eurostat (EHIS):** no se usa porque el ámbito de la práctica es España y los microdatos nacionales del INE ya incorporan la armonización europea de 2025.
- **Notas de prensa del INE (cifras por comunidad, edad y sexo):** se usan solo como contraste externo en la memoria y en la conciliación; ninguna cifra de la web se teclea a mano.

## 9. Referencias bibliográficas

- INE (2025). *Encuesta de Salud de España 2023. Nota de prensa*. 27 de mayo de 2025. <https://www.ine.es/dyngs/Prensa/ESdE2023.htm>
- INE (2026). *Encuesta de Salud de España 2025. Nota de prensa*. 20 de octubre de 2026. <https://www.ine.es/dyngs/Prensa/ESdE2025.htm>
- INE (2026). *Encuesta de Condiciones de Vida 2025. Renta por persona y unidad de consumo por comunidades autónomas* (tabla 49145). <https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/49145?nult=1>
- Ministerio de Sanidad e INE (2025, 2026). *Encuesta de Salud de España: microdatos y registro de diseño*. <https://www.ine.es/ftp/microdatos/salud/>
