---
title: "La salud desigual de la población española"
subtitle: "Memoria de la Práctica final · Visualización de datos (UOC)"
author: "Pablo Agudo Moreno"
date: "29 de diciembre de 2026"
lang: es
---

# 1. Resumen

Esta práctica final construye una pieza editorial e interactiva sobre la desigualdad en salud de la población española con los **microdatos de la Encuesta de Salud de España (ESdE) de 2023 y 2025** (INE y Ministerio de Sanidad). El resultado es una web estática, `web/index.html`, publicada en GitHub Pages, con **nueve secciones y once gráficos SVG** hechos a medida con D3.js, un selector de ola, un mapa de fichas, un explorador de perfiles, nueve tablas de datos desplegables (una por figura) y una memoria descargable.

La pregunta que ordena la historia es **¿a quién le va peor y por qué?** La respuesta es un gradiente que se repite en casi todos los indicadores: la salud, la salud mental, los hábitos y el acceso a la sanidad siguen la línea de la clase social y del género. En 2025, una mujer de clase trabajadora declara buena o muy buena salud **29,2 puntos menos** que un hombre de clase alta (51,8 % frente a 81,0 %). Las mujeres enferman más, esperan más y cuidan más; los hábitos de riesgo se concentran en los hogares con menos ingresos, salvo el consumo intensivo de alcohol; y entre 2023 y 2025 **casi todo ha empeorado**, con la lista de espera como la barrera que más crece (+12,7 puntos).

El proyecto no se queda en el dashboard: cada sección combina un titular, un texto breve y un gráfico que se puede explorar; todas las figuras tienen tabla de datos y descripción accesible; y la pieza advierte de lo que los datos no permiten decir (causalidad, cambios de cuestionario, muestras pequeñas, dos olas independientes).

# 2. Pregunta, hipótesis y qué cambió

Antes de explorar los microdatos se formularon cuatro preguntas y seis hipótesis de trabajo, que después se convirtieron en los seis bloques de la historia:

| Bloque | Pregunta | Hipótesis inicial | ¿Se sostiene? |
|---|---|---|---|
| H1 · Clase y edad | ¿La salud sigue un gradiente de clase y de edad? | La clase marca diferencias en todos los grupos de edad | **Sí**, con un matiz: entre los hombres el gradiente se rompe en la clase IV (65,5 %) y repunta en la V (68,3 %) |
| H2 · Género, salud mental y cuidados | ¿Las mujeres enferman, esperan y cuidan más? | Sí, y la brecha se ensancha en las clases bajas | **Sí**: la brecha de depresión va de 3,1 puntos en la clase I a 9,6 en la VI |
| H3 · Hábitos y renta | ¿Los factores de riesgo siguen la renta? | Sí en todos los hábitos | **No del todo**: obesidad, sedentarismo y tabaco sí; el alcohol intensivo es más frecuente en rentas altas y en hombres |
| H4 · Territorio | ¿Las comunidades más ricas tienen mejor salud? | El norte rico declara mejor salud | **No**: la correlación con la renta de la comunidad es prácticamente nula en 2025 (*r* = 0,06) y cambia de signo respecto a 2023 (*r* = −0,32) |
| H5 · Evolución | ¿La salud ha mejorado o empeorado entre olas? | Mejora ligera tras la pandemia | **No**: empeora casi todo; solo bajan la depresión mayor, el tabaquismo diario y el sedentarismo, y dos caídas más son cambios de cuestionario |
| H6 · Barreras | ¿Las barreras de acceso dependen de la renta? | Sí, sobre todo las económicas | **Sí, con matiz**: el coste va de más a menos renta; la lista de espera no distingue por ingresos |

La hipótesis H5 era una expectativa razonable y se rechazó con datos. Las hipótesis H1 y H2 se confirmaron con excepciones que se explican en la web. La H3 se corrigió en el propio proceso: el alcohol intensivo no seguía el patrón de los demás hábitos. La H4 mostró el límite del territorio como explicación.

Respecto al primer borrador (PR1) la historia también cambió de foco: pasó de una lista de indicadores por grupo a un **recorrido único** (clase y edad, género y cuidados, hábitos, territorio, evolución, barreras y explorador) con la igualdad de género como hilo, y se corrigieron las variables de salud percibida, limitación, horas de cuidado, antidepresivos y consumo intensivo de alcohol (véase la sección 5).

# 3. Datos

## 3.1. Fuentes

- **INE y Ministerio de Sanidad, Encuesta de Salud de España 2023** (resultados 27-05-2025; campo de agosto de 2023 a agosto de 2024) y **2025** (cuarta ola europea EHIS; resultados 20-10-2026; campo de abril de 2025 a marzo de 2026). Microdatos en formato parquet con diccionario y registro de diseño, descargados de <https://www.ine.es/ftp/microdatos/salud/> (`datos_2023.zip` y `datos_2025.zip`).
- **INE, Encuesta de Condiciones de Vida 2025** (tabla 49145): renta neta media por persona y año por comunidad autónoma (año 2025; media nacional 15.620 €). Se usa como variable de contexto territorial.
- **Notas de prensa del INE** de ambas olas: se usan solo como contraste externo para la conciliación.

Las fuentes, los enlaces, la fecha de consulta, las licencias y las sumas SHA-256 de los ZIP están en `docs/fuentes.md`.

## 3.2. Módulos y tamaños

| Ola | Módulo | Filas | Unidades | Variables | Peso | Población representada |
|---|---|---:|---:|---:|---|---:|
| 2023 | Adulto (15+) | 21.032 | 21.032 | 432 | `FACTORADULTO` | 41.929.276 |
| 2023 | Hogar | 47.441 | 21.077 hogares | 54 | `FACTORHOGAR` | 19.336.699 |
| 2023 | Menor (0–14) | 3.641 | 3.641 | 240 | `FACTORMENOR` | 6.399.754 |
| 2025 | Adulto (15+) | 21.641 | 21.641 | 446 | `FACTORADULTO` | 42.813.719 |
| 2025 | Hogar | 51.295 | 21.905 hogares | 54 | `FACTORHOGAR` | 19.680.160 |
| 2025 | Menor (0–14) | 4.320 | 4.320 | 239 | `FACTORMENOR` | 6.251.631 |

El fichero de adultos tiene un adulto seleccionado por hogar. El fichero de hogar repite el hogar por miembro: se deduplica por `IDENTHOGAR` tras comprobar que las variables de hogar son constantes dentro del hogar. Todos los adultos enlazan con un hogar y la comunidad autónoma coincide entre adulto y hogar en el 100 % de los casos en ambas olas. Los menores solo se usan para reconciliar la cifra oficial de «toda la población»; el análisis principal es de **15 y más años** (obesidad, 18 y más).

## 3.3. Dimensiones de análisis

Sexo (`SEXOa`), edad en cinco grupos (15–29, 30–44, 45–59, 60–74, 75+), clase social (`CLASE_PR`, I–VI; se excluye el código 9), ingresos mensuales del hogar (`INGRESOS`, cinco tramos de menos de 1.100 € a 3.800 € o más; se excluye el 99), tamaño de municipio (`ESTRATO`, agrupado en cuatro hábitats: ≥100.000 habitantes y capitales, 20.000–100.000, 10.000–20.000 y menos de 10.000) y comunidad autónoma (`CCAA`, 17 comunidades y 2 ciudades autónomas). Clase, ingresos y hábitat se toman del fichero de hogar y se enlazan por `IDENTHOGAR`.

## 3.4. Indicadores

Se construyen **21 indicadores** (19 comparables entre olas; 2 solo de 2025) con ponderación por el factor oficial y sin imputación. La definición completa, los códigos y las bases están en `src/config.py`, `src/indicators.py` y `docs/fuentes.md`; el resumen es:

| Bloque | Indicadores | Base |
|---|---|---|
| Salud percibida y enfermedad | Buena salud (`C1` 1–2), mala salud (`C1` 4–5), cronicidad (`C2` = 1), limitación ≥ 6 meses | 15+ |
| Salud mental | Cuadro depresivo activo (`CUADROS_DEPRESIVOS` 1–2), depresión mayor (1), bienestar (índice 0–100), antidepresivos (`K1`, `K3_14a`) | 15+ |
| Hábitos | Obesidad (`IMC` = 4) | 18+ |
| | Tabaco diario (`Q1` = 1), sedentarismo (`O2` = 1), consumo intensivo de alcohol (`R3` 01–06) | 15+ |
| Cuidados | Cuida ≥ 1 vez/semana (`T1` = 1) | 15+ |
| | Dedica ≥ 20 h semanales a cuidar (`T3`) | Personas cuidadoras con horas declaradas |
| Acceso | Sin asistencia médica por lista de espera (`M1` = 1), por transporte (`M2` = 1), sin atención médica/dental/medicación por coste (`M3_1`, `M3_2`, `M3_3` = 1) | Personas que necesitaron esa atención |
| | Necesitó atención de salud mental y no la recibió (`M4` = 2), necesidad de atención de salud mental (`M4` = 1 o 2) | Personas que necesitaron atención de salud mental / 15+ (solo 2025) |

# 4. Método

El pipeline está en `src/` y se ejecuta con `./run_all.sh` (unos 15 segundos):

1. **Carga** (`src/load.py`): lee los parquet originales sin modificarlos, deduplica hogares, valida que las variables de hogar son constantes, enlaza adulto y hogar por `IDENTHOGAR` y construye las dimensiones (sexo, edad, clase, ingresos, hábitat, CCAA, pesos).
2. **Indicadores** (`src/indicators.py`): construye las variables derivadas (0/1 o valor continuo) con las reglas de bases y no respuesta. No se imputa nada.
3. **Agregados** (`src/build_data.py`): calcula proporciones y medias ponderadas para el total, por sexo, clase, sexo × clase, ingresos, hábitat, edad × sexo, edad × clase, edad × sexo × clase, comunidad autónoma, perfiles del explorador (sexo × edad × clase agrupada), evolución 2023–2025 por sexo, edad, clase e ingresos, correlaciones territoriales con la renta y la tabla de conciliación. Escribe los CSV en `data/processed/`, `story_data.json` y `web/data/story_data.js` (el mismo contenido que consume la web, sin peticiones al servidor).
4. **Validación** (`src/validate.py`): recalcula desde los microdatos una selección de indicadores y los contrasta con los agregados y con las cifras oficiales.
5. **Pruebas** (`tests/`): 21 pruebas unitarias y de integración sobre los indicadores y los archivos publicados.

**Reglas de cálculo.** Los porcentajes son proporciones ponderadas `100 × Σ(w·y) / Σ(w·válidos)` y las medias (bienestar) medias ponderadas. El tamaño muestral `n` es el número de casos válidos sin ponderar. Las correlaciones territoriales usan los 19 valores por comunidad sin ponderar (cada punto es una comunidad) y se calculan con Pearson y Spearman. La edad no se estandariza: las diferencias por clase o sexo pueden reflejar en parte composiciones de edad distintas, aunque el mapa de calor controla por grupo de edad.

# 5. Decisiones metodológicas y correcciones respecto al primer borrador (PR1)

El primer borrador de la práctica (PR1) cometió algunos errores de variable y de tratamiento que se han corregido. Estas son las decisiones que cambian cifras y que se documentan en la web, en `src/indicators.py` y en `data/processed/reconciliacion.csv`:

1. **Salud percibida: variable `C1`.** La buena o muy buena salud son los códigos 1 y 2 de `C1` (estado de salud percibido en los últimos 12 meses). La mala o muy mala salud son los códigos 4 y 5. En el PR1 se había usado otra variable; las cifras de referencia son ahora 70,9 % (2023) y 65,1 % (2025) de buena salud en 15+.
2. **Horas de cuidado: no se promedian códigos ordinales.** La variable `T3` cambia de tres tramos en 2023 (`<10 h`, `10–20 h`, `≥20 h`) a seis en 2025 (`<5`, `5–10`, `10–20`, `20–30`, `30–40`, `≥40 h`). Promediar códigos no es comparable entre olas. Se informa del **% de personas cuidadoras que dedican 20 o más horas semanales** (`care20`; 2023: código 3; 2025: códigos 4–6), que sí es comparable, y solo en 2025 se añade el % de 40 o más horas (26,2 % de los cuidadores). La base es las personas cuidadoras con horas declaradas: 2.091 casos en 2023 y 2.786 en 2025.
3. **Limitación por problema de salud: cambio de cuestionario.** En 2023 se preguntaba con `C3a` (grado de limitación grave o no grave durante al menos 6 meses). En 2025 la pregunta se desdobla: `C3a1` (grado) y `C3a2` (duración de al menos 6 meses). Para que la definición sea la misma se exige `C3a1` igual a 1 o 2 **y** `C3a2` = 1. Resultado: 27,30 % (2023) y 21,16 % (2025), −6,1 puntos. Como el cuestionario cambió, el indicador se marca con **†** en la evolución, nunca se presenta como mejora y no se usa como titular. La decisión es conservadora: se prefiere una serie comparable a una más larga pero engañosa.
4. **Antidepresivos: pregunta filtrada.** `K3_14a` solo se pregunta si se han tomado medicamentos recetados en las dos últimas semanas (`K1` = 1). Quienes declaran no haber tomado medicamentos (`K1` = 2) cuentan como «no»; quienes tomaron medicamentos y no contestan a `K3_14a` (`K1` = 1 y `K3_14a` = 9) se excluyen. Se obtiene 6,31 % (2023) y 7,59 % (2025) de la población de 15+.
5. **Consumo intensivo de alcohol: dos bases.** `R3` de 01 a 06 indica al menos una vez al mes cinco o seis bebidas estándar o más en una misma ocasión. Los blancos significan que no se bebió en los últimos 12 meses y cuentan como «no». El código 99 (no contesta: 417 casos en 2023 y 655 en 2025) se excluye de la base del proyecto, lo que da 7,98 % (2023) y 10,53 % (2025). La base que usa el INE incluye esos «no consta» en el denominador y da 7,80 % y 10,21 %, que es lo publicado (7,8 y 10,2). En la web y en la conciliación se informan ambas cifras y se explica la diferencia; el indicador de la web usa la base del proyecto.
6. **Ingresos del hogar: variable `INGRESOS` del fichero de hogar.** Cinco tramos mensuales (01–05) y código 99 excluido. Los tramos son categorías oficiales y no reparten a la población en grupos iguales (en 2025, el tramo de 1.650–2.299 € tiene 6.524 adultos en la muestra frente a 2.685 en el de 3.800 € o más), lo que se advierte en la nota de la figura.
7. **Variables exclusivas de 2025.** `I12a` (cuidados no remunerados a otros hogares), `M4` (necesidad y recepción de atención de salud mental) y `M5` (motivos) solo existen en 2025. `M4` se usa para dos indicadores solo-2025 (`mh_need` y `unmet_mh`); `M5` se documenta pero no se usa como indicador; `I12a` no se usa, porque la variable de cuidados comparables entre olas es `T1`/`T3`.
8. **Territorio: anomalía de la depresión en 2023.** Al cruzar depresión por comunidad en 2023 aparecen valores atípicos: Comunitat Valenciana 27,3 % (25 % entre quienes responden «mayor») y Melilla 2,2 %, que no se reproducen en 2025 (14,8 % y 15,4 %). La web carga un aviso al seleccionar depresión en la ola 2023 y el proyecto **no construye conclusiones territoriales con la depresión de 2023**. El resto de indicadores territoriales de 2023 se muestran con la cautela habitual de muestras pequeñas.
9. **Renta territorial: ECV 2025 en lugar del Atlas de renta.** Se usa la renta neta media por persona de la ECV 2025 por comunidad (tabla 49145) porque ofrece la desagregación y el año exactos que necesita el cruce. La misma renta de 2025 se usa en los diagramas de dispersión de ambas olas: es contexto territorial, no una serie temporal. Eurostat (EHIS) no se usa porque el ámbito es España.
10. **Obesidad solo en 18+.** La variable derivada `IMC` (`T_IMC`) se calcula sobre población adulta; se restringe a 18 y más años y se indica en todas las tablas y figuras.

# 6. Conciliación con las cifras del INE

Los microdatos reproducen las cifras oficiales cuando se usa la misma base. La web (sección 09) muestra la conciliación de la ola activa, 2023 o 2025; la tabla siguiente resume la de 2025:

| Indicador | Microdatos (nuestra base) | Cifra INE | Coincidencia |
|---|---:|---:|---|
| Buena o muy buena salud · **toda la población** (15+ y 0–14) | 68,26 % | 68,3 % | Sí (incluye menores) |
| Buena o muy buena salud · 15+ (nuestra base) | 65,11 % | — | Indicador del proyecto |
| Enfermedad crónica · 15+ | 66,24 % | 66,2 % | Sí |
| Cuadro depresivo activo · 15+ | 16,24 % | 16,2 % | Sí |
| Fuma a diario · 15+ | 15,43 % | 15,4 % | Sí |
| Obesidad · 18+ | 17,20 % | 17,2 % | Sí |
| Consumo intensivo de alcohol · base INE (incluye NC) | 10,21 % | 10,2 % | Sí |
| Consumo intensivo de alcohol · base del proyecto (excluye NC) | 10,53 % | — | Diferencia de base documentada |

En 2023 las cifras equivalentes son 74,01 % (frente a 74,0 % de toda la población; 70,92 % en 15+), 57,71 % de cronicidad (57,7 %), 14,62 % de depresión (14,6 %), 16,64 % de tabaco diario (16,6 %), 15,15 % de obesidad (15,2 %) y 7,80 % de consumo intensivo en base INE (7,8 %; 7,98 % en nuestra base).

**Por qué la web dice 65,1 % y no 68,3 %.** Las notas de prensa del INE publican la buena salud de **toda la población**, incluidos los menores de 15 años (el 89,8 % de 0–14 declara buena salud en 2025). Esta historia se centra en 15+ para poder cruzar salud con clase, ingresos y cuidados. Con la población completa, los microdatos dan 68,26 %, exactamente la cifra oficial. Lo mismo ocurre con la brecha de sexo: el 73,6 % / 63,1 % que publica el INE incluye a los menores; entre adultos es **71,1 % / 59,4 %**. El PR1 citaba 63,1 / 73,6 como si fueran adultos: era una lectura incorrecta de la nota de prensa, y se explica en la web (aviso de la sección 01) y en esta memoria.

**Otras cifras oficiales de contraste (2025, población de 15 y más años salvo indicación):** el cuadro depresivo severo baja 0,8 puntos y «otros cuadros» sube 2,5, en línea con nuestro −0,83 en depresión mayor; el sobrepeso más la obesidad afecta al 54,4 % de los adultos (18+); el 35,1 % consumió alcohol todas las semanas; y la visita al médico de familia en las cuatro semanas previas sube del 22,6 % (2023) al 26,5 % (2025). Estas cifras no se usan como indicadores de la web, pero confirman la dirección general de los resultados.

# 7. Hallazgos

## 7.1. La clase y la edad (sección 02)

La buena salud baja con la clase y con la edad, y los dos ejes se acumulan:

| Grupo (2025) | Clase I | Clase VI | Diferencia |
|---|---:|---:|---:|
| Todos, buena salud | 76,2 % | 58,5 % | 17,7 pp |
| Mujeres, buena salud | 71,1 % | 51,8 % | 19,3 pp |
| Hombres, buena salud | 81,0 % | 67,2 % | 13,7 pp |
| Mujeres, cuadro depresivo activo | 12,2 % | 23,3 % | 11,1 pp |
| Hombres, cuadro depresivo activo | 9,2 % | 13,8 % | 4,6 pp |

Por edad, la buena salud pasa del 81,1 % (15–29) al 39,8 % (75+). La mala o muy mala salud entre hombres de 45–59 años va del 2,9 % en la clase I al 8,9 % en la VI; entre las mujeres de esa edad, del 5,3 % al 14,4 %. En las mujeres de 15–29 años no llega al 5 % en ninguna clase; en las de 75 y más va del 13,8 % (clase I) al 24,8 % (clase IV). El gradiente existe en cada grupo de edad, pero no es perfecto: entre los hombres la buena salud toca suelo en la clase IV (65,5 %) y repunta en la V y la VI (68,3 % y 67,2 %).

El **mapa de calor edad × clase** permite cambiar entre mala salud, limitación y depresión, y entre todos, hombres y mujeres; cada una de las 30 celdas es enfocable y muestra su valor, su número de casos y un asterisco si tiene menos de 100.

![Mapa de calor edad × clase (sección 02) con el selector de indicador y sexo.](img/web_calor.jpg){width=100%}

## 7.2. Género, salud mental y cuidados (sección 03)

- **Depresión:** 19,6 % en mujeres frente a 12,8 % en hombres (2025). La brecha crece con la clase: 3,1 puntos en la I (12,2 % / 9,2 %) y 9,6 en la VI (23,3 % / 13,8 %).
- **Bienestar:** las mujeres puntúan 64,2 y los hombres 71,0 (escala 0–100). También caen más que los hombres entre olas (−6,6 frente a −5,1).
- **Espera y limitación:** el 39,0 % de las mujeres que necesitaron asistencia médica no la recibió por lista de espera, frente al 30,2 % de los hombres; la limitación afecta al 24,4 % de ellas y al 17,8 % de ellos.
- **Cuidados:** el 15,5 % de las mujeres cuida de alguien mayor o con enfermedad crónica al menos una vez por semana (12,1 % de los hombres). Ellas son el **57,6 % de las 5,8 millones de personas cuidadoras**. Entre quienes cuidan, dedican 20 o más horas semanales el 36,5 % de las mujeres y el 29,6 % de los hombres. Por clase, el 47,2 % de las cuidadoras de clase VI y el 46,7 % de la V frente al 23,2 % de la I; entre los hombres cuidadores, del 17,5 % (I) al 39,8 % (V).

Dos gráficos de puntos y líneas (mancuernas) comparan mujeres y hombres en cada clase; las filas son enfocables y la línea entre los puntos marca la brecha.

## 7.3. Hábitos y renta (sección 04)

| Indicador (2025) | <1.100 € | 1.100–1.649 | 1.650–2.299 | 2.300–3.799 | ≥3.800 € |
|---|---:|---:|---:|---:|---:|
| Obesidad (18+) | 20,7 % | 19,5 % | 18,4 % | 16,2 % | 11,5 % |
| Sedentarismo | 36,1 % | 32,0 % | 28,2 % | 19,5 % | 13,7 % |
| Fuma a diario | 19,5 % | 18,2 % | 16,9 % | 13,3 % | 10,0 % |
| Consumo intensivo de alcohol | 9,2 % | 8,3 % | 10,7 % | 12,2 % | 12,0 % |

Obesidad, sedentarismo y tabaco descienden al subir la renta. El alcohol intensivo rompe el patrón: es más frecuente en hombres (14,4 %) que en mujeres (6,9 %) y en la clase I (12,7 %) que en la VI (8,9 %). La lectura es incómoda: la prevención del tabaco, la obesidad y el sedentarismo tiene una dimensión de clase; la del consumo intensivo de alcohol es sobre todo una cuestión de género y de ocio.

## 7.4. Territorio y renta (sección 05)

| Indicador (2025) | Comunidades que encabezan | Comunidades que cierran |
|---|---|---|
| Buena salud | Ceuta 75,3 %, C. Valenciana 67,8 %, Extremadura 67,7 % | Galicia 59,1 %, Canarias 60,8 %, Castilla-La Mancha 61,7 % |
| Renta neta por persona (ECV 2025) | País Vasco 19.923 €, Navarra 18.349 €, Madrid 18.169 € | Extremadura 12.995 €, Melilla 12.696 €, Murcia 12.554 € |

El mapa de la buena salud no dibuja un norte rico y un sur pobre. La correlación entre la renta media de la comunidad y la buena salud es 0,06 en 2025 (Spearman 0,16) y −0,32 en 2023 (Spearman −0,38). Con obesidad y depresión sí hay relación negativa en 2025 (*r* = −0,38 y −0,45; Spearman −0,31 y −0,42); con la lista de espera es −0,18 y con la cronicidad −0,08. En 2023 las correlaciones eran distintas (cronicidad +0,43; espera +0,29; depresión +0,18), lo que refuerza que con 19 territorios y muestras desiguales son **indicios, no leyes**. Ceuta y Melilla tienen 188 y 173 adultos en 2025 (203 y 226 en 2023): sus valores, y los de las comunidades con menos de 700 casos, tienen márgenes amplios.

La web ofrece un **mapa de fichas** por comunidad (posición esquemática, no cartográfica) con ficha detallada de nueve indicadores y diferencias frente a la media, y una **dispersión** renta × indicador sincronizada con el mapa: al seleccionar una comunidad en cualquiera de las dos vistas, la otra se actualiza. El mapa se maneja con ratón, toque y teclado (Tab, flechas, Inicio/Fin, Enter/Espacio). La anomalía de depresión de 2023 dispara un aviso visible.

![Mapa de fichas y dispersión renta × salud sincronizados (sección 05), con la ficha de una comunidad abierta.](img/web_mapa.jpg){width=100%}

## 7.5. Evolución 2023–2025 (sección 06)

| Indicador (15+, salvo obesidad 18+) | 2023 | 2025 | Cambio | Lectura |
|---|---:|---:|---:|---|
| Lista de espera | 22,1 % | 34,8 % | +12,7 pp | Empeora |
| Enfermedad crónica | 57,7 % | 66,2 % | +8,5 pp | Empeora |
| Bienestar (0–100) | 73,4 | 67,5 | −5,8 | Empeora |
| Buena salud | 70,9 % | 65,1 % | −5,8 pp | Empeora |
| Consumo intensivo de alcohol | 8,0 % | 10,5 % | +2,6 pp | Empeora |
| Obesidad (18+) | 15,2 % | 17,2 % | +2,1 pp | Empeora |
| Coste dental | 10,6 % | 12,4 % | +1,8 pp | Empeora |
| Mala salud | 7,3 % | 8,9 % | +1,6 pp | Empeora |
| Cuadro depresivo activo | 14,6 % | 16,2 % | +1,6 pp | Empeora |
| Transporte | 2,6 % | 4,0 % | +1,4 pp | Empeora |
| Coste médico | 3,8 % | 4,9 % | +1,1 pp | Empeora |
| Coste de medicinas | 2,8 % | 3,8 % | +1,0 pp | Empeora |
| Persona cuidadora | 10,6 % | 13,8 % | +3,2 pp | Sin dirección clara |
| Antidepresivos | 6,3 % | 7,6 % | +1,3 pp | Sin dirección clara |
| Depresión mayor | 8,0 % | 7,2 % | −0,8 pp | Mejora |
| Fuma a diario | 16,6 % | 15,4 % | −1,2 pp | Mejora |
| Sedentarismo | 30,5 % | 25,7 % | −4,9 pp | Mejora |
| Limitación ≥ 6 meses † | 27,3 % | 21,2 % | −6,1 pp | No comparable |
| Cuidado ≥ 20 h † | 39,9 % | 33,6 % | −6,3 pp | No comparable |

El deterioro no es simétrico: la buena salud cae 7,2 puntos entre las mujeres y 4,4 entre los hombres; 7,1 en la clase VI y 4,1 en la I; 8,2 en el grupo de 15–29 años y prácticamente nada en 75+ (−0,1). La espera crece 14,8 puntos entre ellas y 10,5 entre ellos. El consumo intensivo sube sobre todo en hombres (+4,2, frente a +1,0 en mujeres). Fumar baja en todos los grupos salvo en 60–74 (+2,0) y 75+ (+0,3). La **limitación** y el **cuidado ≥ 20 h** se marcan con † porque cambiaron el cuestionario o los tramos: se muestran, pero no se leen como mejora.

Dos gráficos acompañan la sección: un diagrama de mancuernas con los 19 indicadores (punto claro = 2023, punto oscuro = 2025; color según empeora, mejora o sin dirección clara; ordenado por cambio) y barras de cambio por grupo (Total, sexo, edad, clase e ingresos) con un selector de indicador.

![Evolución 2023–2025: mancuernas ordenadas por cambio y barras de cambio por grupo.](img/web_evolucion.jpg){width=100%}

## 7.6. Barreras de acceso (sección 07)

| Barrera (2025) | Total | <1.100 € | ≥3.800 € | Diferencia |
|---|---:|---:|---:|---:|
| Lista de espera | 34,8 % | 32,6 % | 33,8 % | −1,2 pp |
| Coste dental | 12,4 % | 19,0 % | 5,7 % | 13,3 pp |
| Coste de medicinas | 3,8 % | 6,4 % | 2,1 % | 4,3 pp |
| Coste de atención médica | 4,9 % | 6,2 % | 3,5 % | 2,6 pp |
| Transporte | 4,0 % | 6,2 % | 2,6 % | 3,6 pp |

La lista de espera es la primera barrera y no distingue por ingresos (32,6 %–36,3 % en todos los tramos). Las barreras económicas crecen al bajar la renta, sobre todo en atención dental (19,0 % frente a 5,7 %, más del triple) y medicación (6,4 % frente a 2,1 %). El transporte pesa menos, pero es casi el doble en municipios rurales (5,2 %) que en grandes ciudades y capitales (3,6 %); la lista de espera es algo menor en el medio rural (31,5 %) que en las grandes ciudades (36,1 %). En salud mental (solo 2025) la necesitó el 15,2 % de los adultos y el **24,4 %** de ellos no la recibió al menos una vez; 26,4 % en mujeres y 20,9 % en hombres; por clase, 26,8 % en la III y 26,8 % en la IV frente al 19,3 % de la I; en los hogares de 1.100–1.649 € llega al 29,0 %, frente al 17,4 % de los de 3.800 € o más.

# 8. Storytelling

## 8.1. Idea principal (big idea)

**Formulación inicial:** «La sanidad pública no llega igual a todos por lista de espera y por dinero.»

**Formulación final:** «La salud de la población española es desigual antes de llegar al médico: sigue la línea de la clase y del género, se deteriora entre 2023 y 2025, y las barreras de acceso —lista de espera para todos, coste para los hogares con menos recursos— la hacen aún más desigual.»

El cambio se produjo al explorar los microdatos: la clase y el género aparecían en todos los bloques, y la evolución entre olas mostraba un deterioro generalizado que no estaba en la hipótesis inicial. La lista de espera es la barrera más grande, pero no la que discrimina por renta: esa es el coste, sobre todo dental.

## 8.2. Público y objetivo

El público principal es cualquier lector interesado en salud pública o desigualdad, sin formación técnica: puede leer la historia de arriba abajo en unos minutos o usar el explorador. El público secundario son estudiantes de visualización y personas que quieran auditar el análisis: tienen el código, los datos y la memoria para reproducirlo. El objetivo es que el lector entienda **que la desigualdad en salud es estructural (clase, género, edad), que se ha agravado entre olas y que el acceso a la sanidad es parte del problema**, sin confundir asociación con causalidad.

## 8.3. Guion gráfico

| Escena | Mensaje | Gráfico | Interacción |
|---|---|---|---|
| Portada | 29,2 puntos de diferencia entre una mujer trabajadora y un hombre de clase alta | Titular, entradilla y cuatro cifras clave | Selector de ola 2023 / 2025 |
| 01 · Contexto | Dos retratos del mismo país; por qué 15+ y no toda la población | Reglas de lectura, ficha de muestra | Tabla desplegable |
| 02 · Clase y edad | La salud baja con la clase y con la edad | Mapa de calor edad × clase | Selector de indicador y sexo; celdas enfocables |
| 03 · Género, salud mental y cuidados | Ellas enferman más, esperan más y cuidan más | Dos mancuernas mujer/hombre por clase + tres cifras | Filas enfocables, tablas |
| 04 · Hábitos y renta | Los hábitos siguen a la renta; el alcohol, no | Cuatro mini-múltiplos de barras por ingresos | Fichas por punto, tabla |
| 05 · Territorio | El mapa importa; la renta de tu comunidad, menos | Mapa de fichas + dispersión renta × indicador | Selector de indicador, selección sincronizada, teclado, aviso de 2023 |
| 06 · Evolución | Entre 2023 y 2025 casi todo ha empeorado | Mancuernas de 19 indicadores + barras de cambio por grupo | Selector de indicador; † en cambios de cuestionario |
| 07 · Barreras | La lista de espera no mira la renta; el coste, sí | Líneas de cinco barreras | Segmento ingresos / tamaño de municipio |
| 08 · Explorador | Tu perfil frente a la media | Nueve barras con la media nacional | Tres selectores sexo × edad × clase; aviso de muestra pequeña |
| 09 · Método | Los datos reproducen las cifras del INE con la misma base | Conciliación (según la ola activa) y enlaces a la memoria y al código | Tabla desplegable, descarga de la memoria y enlace al repositorio |

## 8.4. Decisiones narrativas

- **Abrir con la brecha más grande y más comprensible** (hombre de clase alta frente a mujer de clase trabajadora) y no con definiciones metodológicas.
- **Un solo hilo por sección:** cada escena tiene un titular que es una afirmación, un texto que la sostiene y un gráfico que la demuestra. El lector que solo lea titulares obtiene la historia completa.
- **La evolución como bisagra:** la historia no se queda en el retrato de 2025; la sección 06 muestra que el país ha empeorado y que el deterioro castiga más a quien ya estaba peor.
- **Jerarquía de la anomalía:** los cambios de cuestionario (†) y la anomalía territorial de 2023 tienen avisos visibles y no se usan como titulares. La honestidad metodológica es parte de la historia, no una nota al pie.
- **El explorador como cierre participativo:** traduce la historia general en una consulta personal («¿cómo le va a alguien como yo?»), con celdas de al menos 226 casos para no estimar con cuatro personas.

# 9. Diseño visual, interacción y accesibilidad

## 9.1. Identidad visual

Se mantiene la identidad de la PEC 3 para que el curso y las prácticas compartan lenguaje: fondo papel (`#F6F2EA`), tinta (`#1B1A17`), terracota (`#B4472F`) para lo que empeora, el riesgo o las mujeres; verde azulado (`#24655F`) para lo que mejora o los hombres; oro (`#A6772A`) para un coste concreto; gris (`#6F675C`) para lo neutro o no comparable. Tipografía serif editorial (Iowan Old Style) en titulares, sans (Avenir Next) en cuerpo y controles, mono (Menlo) en códigos y etiquetas técnicas. Ancho máximo de 1120 px, barra superior fija con progreso de lectura y selector de ola.

El color tiene un **significado estable y documentado en las leyendas**: terracota = mujeres / empeora / riesgo / menos es mejor; verde azulado = hombres / mejora / más es mejor; gris = neutro, sin dirección clara o no comparable. Cuando un indicador es neutro (cuidar, antidepresivos, necesidad de salud mental) no se colorea como mejora o empeoramiento: se muestra en gris y con el texto «Sin dirección clara».

## 9.2. Elección de gráficos

- **Mapa de calor** para la interacción edad × clase: muestra 30 celdas de un vistazo y la intensidad crece con el porcentaje; una escala lineal con leyenda y cifra en cada celda.
- **Mancuernas** para comparar mujeres y hombres dentro de cada clase: dos posiciones en la misma fila, con la línea que marca la brecha; se leen mejor que barras agrupadas.
- **Mini-múltiplos de barras** para los hábitos por tramo de renta: cada panel tiene su propia escala, línea de media nacional y valor impreso, para evitar comparaciones falsas entre indicadores con niveles distintos.
- **Mapa de fichas (cartograma esquemático)** y no un mapa geográfico: evita el ruido de las fronteras y los tamaños despoblados, y hace comparables comunidades y ciudades autónomas; la posición es explícitamente esquemática.
- **Dispersión con burbujas** para renta × salud: el tamaño es la población (escala raíz cuadrada), el color la posición respecto a la media, la recta discontinua el ajuste lineal y la raya de puntos la media nacional. Las etiquetas se colocan con un algoritmo sencillo que evita colisiones entre textos y burbujas.
- **Mancuernas de evolución** (punto claro 2023, oscuro 2025) y **barras divergentes** para el cambio por grupo: el color indica la dirección y el signo del cambio se lee en el eje.

## 9.3. Interactividad

- **Selector de ola 2023 / 2025** en la barra superior: actualiza portada, cifras clave, mapa de calor, salud mental y cuidados, hábitos, mapa, dispersión, barreras y explorador. La sección 06 compara siempre las dos olas. Los textos comentan 2025 (regla visible en la sección 01).
- **Controles propios por figura:** indicador y sexo en el mapa de calor; indicador en el mapa y en la dispersión; indicador en las barras de evolución; ingresos / tamaño de municipio en barreras; tres selects en el explorador.
- **Selección sincronizada mapa y dispersión:** al pulsar una comunidad en el mapa se actualiza la ficha, se marca en la dispersión y viceversa. El mapa tiene tabindex errante (roving tabindex) y navegación con flechas, Inicio y Fin.
- **Fichas emergentes** en todos los gráficos con valor, casos y contexto; se ocultan al salir.
- **Tablas de datos** desplegables (`<details>`) bajo cada figura: los mismos datos del gráfico en HTML accesible, también legibles sin JavaScript.
- **Explorador de perfiles:** 30 combinaciones (2 sexos × 5 edades × 3 bloques de clase) con nueve indicadores y media nacional como raya vertical; la celda más pequeña tiene 226 casos (el código avisa si alguna bajara de 100).

![Explorador de perfiles (sección 08): nueve barras frente a la media nacional.](img/web_explorador.jpg){width=100%}

## 9.4. Accesibilidad

- Estructura semántica: un solo `h1`, secciones con `aria-labelledby`, títulos jerárquicos, `main`, `nav`, `footer`, enlace «Saltar al contenido».
- Los gráficos son SVG con `aria-hidden="true"` y contenedores con `role="group"` y `aria-label` descriptivo; los elementos interactivos (celdas, filas, puntos, barras) son enfocables y tienen etiqueta propia. Las tablas de datos son la alternativa textual completa.
- Controles nativos (`select`, `button`) con `aria-pressed` en los segmentados; foco visible; zonas táctiles de al menos 38 px de alto.
- El resultado del explorador y la ficha del mapa son regiones `aria-live`; el tooltip tiene `role="status"`.
- `prefers-reduced-motion`: se desactivan animaciones de aparición y transiciones. La página no tiene animaciones imprescindibles.
- Contraste comprobado en los pares de texto principales; el color nunca es el único canal: hay forma, texto, signo y posición.
- Sin dependencias externas: D3 y los datos van en local; la web funciona sin conexión y sin servidor (`file://`).
- Diseño responsivo revisado a 1440, 768 y 390 px; los gráficos anchos tienen desplazamiento horizontal propio con sombra y sin desbordar la página.

# 10. Herramientas y reproducibilidad

- **Python 3.11 + pandas 2.3, NumPy, SciPy, PyArrow** para la carga, el cálculo de los indicadores, los agregados, la conciliación y las pruebas (`pytest`). El pipeline completo tarda unos 10 segundos.
- **HTML, CSS y D3.js v7** (en local) para la pieza. Se eligió D3 frente a una librería de gráficos empaquetados porque los gráficos son específicos (mapa de fichas con teclado, dispersión sincronizada, mancuernas con †) y se quería control fino de accesibilidad y del tamaño del paquete.
- **GitHub Pages** para publicar: el flujo de trabajo `.github/workflows/pages.yml` ejecuta la validación y las pruebas y despliega la carpeta `web/` en cada push a `main`.
- **Pandoc + XeLaTeX (TinyTeX)** para la memoria y la declaración; **PyMuPDF** para unir los PDF de entrega; un script (`scripts/build_pdf_entrega.sh`) los regenera.
- **IA generativa** como apoyo para la redacción, el frontend (HTML/CSS/D3) y dudas técnicas del pipeline, con verificación de todas las cifras (ver sección 14 y `docs/declaracion_ia.md`).

Estructura del repositorio:

```
data/raw/         microdatos ESdE 2023 y 2025 (INE) y renta ECV 2025
data/processed/   agregados CSV, reconciliación, calidad y story_data.json
src/              pipeline (config, load, indicators, build_data, validate)
tests/            21 pruebas
web/              index.html, assets/ (CSS, JS, D3, memoria.pdf) y data/story_data.js
docs/             memoria, guion del vídeo, declaración de IA, fuentes, checklist e imágenes
docs/entrega/     portada LaTeX y QR
scripts/          build_pdf_entrega.sh
entrega/          copias con el nombre oficial
run_all.sh        agregados + validación + pruebas
```

Cualquier persona puede reproducir la pieza: `pip install -r requirements.txt`, `./run_all.sh` y `python3 -m http.server 8000 --directory web` (o abrir `web/index.html` directamente).

# 11. Validación

- **Recálculo desde los microdatos:** `src/validate.py` recalcula todos los indicadores nacionales y una selección por sexo desde los parquet originales y los compara con los agregados (tolerancia 0,011 puntos). Comprueba también la conciliación con las cifras del INE, la coherencia interna de todas las tablas de la web, la evolución (los deltas deben cuadrar con la resta), la presencia de los avisos metodológicos y la existencia de los archivos publicados. Resultado: **5.408 comprobaciones superadas**.
- **Pruebas automáticas:** 21 pruebas en `tests/` (funciones de indicadores con casos límite: limitación 2023/2025, alcohol con blancos y 99, antidepresivos con `K1`, obesidad solo 18+, cuidado ≥20 h por olas, bases de barreras, salud mental solo 2025; e integración de los archivos publicados).
- **Auditoría en navegador (Chromium):** sin errores de consola; 11 gráficos SVG y 19 fichas de comunidad dibujados; selector de ola, mapa de calor (3 indicadores × 3 sexos × 2 olas), mapa (7 indicadores × 2 olas, clic y teclado), dispersión (4 indicadores × 2 olas, sincronización con el mapa), evolución (6 indicadores), barreras (2 agrupaciones × 2 olas), explorador (30 perfiles) y tabla de conciliación con el INE (8 filas por ola, diferencia máxima 0,05 pp) revisados sin valores `NaN`, `undefined` ni huecos; sin desbordamiento horizontal a 1440, 768 y 390 px.
- **Revisión editorial:** todas las cifras citadas en los textos fijos de la web se contrastaron con `story_data.json`; las tablas desplegables salen del mismo pipeline.

# 12. Limitaciones

1. **Datos autoinformados y población que vive en hogares:** la ESdE excluye residencias y otras instituciones; las personas más enfermas o institucionalizadas pueden estar infrarrepresentadas.
2. **Dos olas transversales e independientes:** no se sigue a las mismas personas; las diferencias entre 2023 y 2025 son cambios agregados, no trayectorias individuales, y no permiten hablar de causa y efecto.
3. **Cambios de cuestionario:** la limitación (2023 `C3a`; 2025 `C3a1` + `C3a2`) y los tramos de horas de cuidado (`T3`) cambian entre olas. Se documentan y se marcan con †; la comparación de esos dos indicadores es solo indicativa.
4. **Muestras pequeñas:** Ceuta y Melilla tienen unos 180 adultos en 2025; algunas celdas del mapa de calor tienen menos de 100 casos (se marcan). Los intervalos de confianza no se calculan en la web; las diferencias de 1–2 puntos entre territorios no deben interpretarse.
5. **Anomalía de la depresión de 2023:** valores atípicos en Comunitat Valenciana (27,3 %) y Melilla (2,2 %) que no se reproducen en 2025. No se construyen conclusiones territoriales con la depresión de 2023.
6. **Sin estandarización por edad:** las comparaciones por clase, sexo o territorio pueden reflejar en parte composiciones de edad distintas. El mapa de calor controla por edad, pero las medias por clase o comunidad no.
7. **Renta territorial de 2025 aplicada a ambas olas:** el diagrama de dispersión de 2023 usa la renta de 2025 como contexto; no es una serie temporal.
8. **Categorías oficiales desiguales:** los tramos de ingresos y el tamaño de municipio no reparten a la población en grupos iguales; las categorías con pocos casos (renta alta, medio rural) tienen más variabilidad.
9. **Correlaciones con 19 puntos:** con 19 territorios, una correlación de 0,4 puede cambiar con un solo valor extremo; se informan Pearson y Spearman y se leen como indicios.
10. **Sin desagregación provincial ni por distrito:** la ESdE no llega a ese nivel; el territorio se analiza por comunidad autónoma.
11. **Selección de indicadores:** se usan 21 indicadores definidos a partir del cuestionario; no se han explorado todas las variables de la encuesta ni se ha corregido por comparaciones múltiples.

# 13. Conclusiones y reflexión

La conclusión de la práctica es triple:

1. **La desigualdad en salud es estructural.** Clase, género y edad se acumulan: la brecha entre un hombre de clase alta y una mujer de clase trabajadora es de 29,2 puntos en buena salud, y la de género en depresión crece al bajar en la escala social.
2. **Entre 2023 y 2025 casi todo ha empeorado.** La salud percibida cae 5,8 puntos, la cronicidad sube 8,5, la depresión 1,6, el alcohol intensivo 2,6 y la lista de espera 12,7. Las mejoras son pocas (tabaquismo, sedentarismo) y el deterioro castiga más a quien ya estaba peor.
3. **El acceso a la sanidad es parte del problema, pero no de la misma manera para todos.** La lista de espera es la primera barrera y no distingue por renta; el coste —sobre todo dental y de medicación— sí, y el transporte pesa el doble en el medio rural.

El proceso cambió mi forma de trabajar. Empecé con la idea de hacer un dashboard con muchos indicadores; la exploración de los microdatos y la revisión del PR1 me obligaron a corregir variables, a renunciar a medias de horas de cuidado que no eran comparables y a convertir los cambios de cuestionario en advertencias en lugar de titulares. La decisión más difícil fue **no usar la caída de la limitación (−6,1 puntos) como una buena noticia**: era un cambio de pregunta. También fue importante no presentar la depresión de 2023 por comunidades como un mapa de desigualdad: los datos tenían una anomalía que no se repetía en 2025. Aprender a distinguir una señal de un artefacto, y a documentar el artefacto, ha sido la parte más valiosa del trabajo.

# 14. Uso de inteligencia artificial

He utilizado un asistente de IA generativa como ayuda parcial en tres frentes: (a) la redacción y la claridad de los textos de la web y de esta memoria; (b) partes del código de la web (HTML, CSS y D3), con sugerencias de estructura, estilos y accesibilidad; y (c) dudas técnicas del pipeline en Python (carga de parquet, validación con pandas). **El vídeo lo he grabado, presentado y narrado yo, sin intervención de IA.**

Todas las cifras se calcularon con el pipeline del repositorio y se validaron contra los microdatos y las notas del INE; la idea, las preguntas e hipótesis, la selección de indicadores, las decisiones metodológicas (bases, cambios de cuestionario, anomalía de 2023), el diseño, la interpretación de los resultados y las conclusiones son míos. He revisado, adaptado y comprobado las aportaciones de la IA y he descartado o corregido las que no se sostenían con los datos (por ejemplo, tratar el cambio de la limitación como una mejora o buscar un titular de «mejora» en 2025). El detalle está en `docs/declaracion_ia.md`.

# 15. Enlaces de la entrega

- **Visualización publicada:** <https://pabloagudo01.github.io/pf-salud-desigual/>
- **Repositorio público (código, datos, licencia y documentación):** <https://github.com/pabloagudo01/pf-salud-desigual>
- **Memoria en PDF:** <https://pabloagudo01.github.io/pf-salud-desigual/assets/memoria.pdf>
- **Licencia:** MIT para el código; CC BY 4.0 para los agregados, los textos y la documentación; microdatos del INE reutilizables con atribución (CC BY 4.0). Ver `LICENSE`.
