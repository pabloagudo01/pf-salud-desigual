# Declaración de uso de inteligencia artificial

**Actividad:** Práctica final · Visualización de datos (UOC)  
**Autor:** Pablo Agudo Moreno  
**Fecha:** 30 de diciembre de 2026

## 1. Herramientas utilizadas

Para esta práctica he utilizado un asistente de IA generativa (un modelo de lenguaje) como herramienta de apoyo en tres frentes concretos:

- **Redacción:** me ha ayudado a ordenar y pulir la memoria y algunos textos de la web.
- **Código de la web:** me ha ayudado a escribir y revisar partes de la implementación del frontend (HTML, CSS y D3) y a revisar la accesibilidad.
- **Dudas del pipeline en Python:** me ha servido de apoyo puntual para resolver dudas de lectura de datos, agregación ponderada y comprobaciones.

No he utilizado IA para generar el vídeo: la grabación, la presentación y la narración son mías. Tampoco es autoría de la IA la idea de la historia, la selección de indicadores, las decisiones metodológicas ni las conclusiones.

En las entregas anteriores de la asignatura ya declaré el uso de IA como apoyo de redacción y de código; esta declaración es coherente con aquellas. Todas las aportaciones las he revisado, adaptado y comprobado con los datos antes de incorporarlas.

## 2. Interacciones significativas

| Fase de trabajo | Para qué la consulté | Qué me aportó la IA | Qué hice yo y cómo lo comprobé |
|:--------------|:---------------------------|:---------------------|:-----------------------------------|
| Exploración y carga de datos | Cómo leer los parquet de la ESdE 2023 y 2025 y enlazar los ficheros de adulto y hogar por `IDENTHOGAR`. | Orientación sobre la lectura con diccionario y el enlace de ficheros. | Ejecuté el pipeline, comprobé que las variables de hogar son constantes y que la comunidad coincide entre adulto y hogar en el 100 % de los casos, y contrasté las sumas de pesos con la población representada. |
| Construcción de indicadores | Dudas sobre la limitación de 2025 (`C3a1` + `C3a2`), el consumo intensivo de alcohol (`R3`, blancos y 99), los antidepresivos (`K1`, `K3_14a`) y el cuidado ≥ 20 h con tramos distintos. | Propuestas de definición y de casos límite para contrastar. | Revisé los códigos en los diccionarios del INE, decidí las bases (excluir el 99 en alcohol y documentar la base INE; `K1` = 2 cuenta como no), contrasté los resultados con las notas de prensa y las pruebas. |
| Cálculo y conciliación | Cómo calcular proporciones y medias ponderadas con `FACTORADULTO` y las correlaciones por comunidad. | Esquemas de agregación con pandas y NumPy y estructura de la tabla de conciliación. | Recalculé y validé las cifras con `validate.py` y las notas del INE. Vi que el 73,6 % / 63,1 % oficial incluye a los menores: en adultos es 71,1 % / 59,4 %, y lo corregí en los textos y en la web. |
| Frontend y accesibilidad | Ayuda con partes del código de la página: el mapa de fichas con teclado, la dispersión sincronizada, el explorador, las leyendas y las tablas. | Fragmentos de código y sugerencias de estructura, estilos y accesibilidad (contraste, foco, etiquetas). | Fijé el diseño y los gráficos, revisé y adapté el código, y probé la página en Chromium (1440, 768 y 390 px) sin errores de consola ni desbordamiento. |
| Redacción y documentación | Ordenar y pulir la memoria y otros textos del proyecto. | Estructura, estilo y detección de frases poco claras. | Comprobé que cada cifra coincide con `story_data.json`, corregí afirmaciones (por ejemplo, la variación de visitas al médico de familia) y asumí el texto final. |
| Publicación | Cómo publicar la web y comprobar que funcionaba en línea. | Indicaciones para alojar la página y revisar el resultado. | Comprobé que la web publicada carga, que el selector de ola y los controles responden y que la memoria se descarga. |

## 3. Qué comprobé

- Ejecuté `./run_all.sh`: regenera los agregados y supera **5.408 comprobaciones** de `src/validate.py` y **21 pruebas** de `pytest`.
- **Conciliación con el INE:** con la misma base, los microdatos reproducen las cifras publicadas de 2023 y 2025 (74,0/68,3; 57,7/66,2; 14,6/16,2; 16,6/15,4; 15,2/17,2; 7,8/10,2). La única diferencia es la base del consumo intensivo de alcohol (10,53 % frente a 10,21 % en 2025), que documento.
- **Revisión en el navegador:** sin errores de consola; los 11 gráficos y todas las combinaciones de ola × indicador × sexo, sin huecos ni valores improbables; sin desbordamiento horizontal a 1440, 768 y 390 px.
- **Revisión editorial:** contrasté todas las cifras de los textos con `data/processed/story_data.json` y los CSV.
- **Vídeo:** lo grabé, lo presenté y lo narré yo; la IA solo me ayudó a preparar el guion como texto de apoyo.

## 4. Qué descarté o corregí

1. **Leer el 73,6 % / 63,1 % de buena salud como si fueran adultos.** Es la cifra de toda la población, incluidos los menores; en 15+ es 71,1 % / 59,4 %. Lo corregí en la web, la memoria y el guion, y lo explico en la sección 01 y en la conciliación.
2. **Presentar la caída de la limitación (−6,1 puntos) como una mejora.** Era la lectura fácil; al comprobar el cuestionario (2023 `C3a`; 2025 `C3a1` + `C3a2`) la descarté como titular y la marqué con †.
3. **Promediar los códigos ordinales de horas de cuidado.** `T3` pasa de tres a seis tramos; lo sustituí por el umbral comparable «≥ 20 h» (`care20`), marcado con †.
4. **Construir un mapa de depresión por comunidades en 2023.** Los valores de Comunitat Valenciana (27,3 %) y Melilla (2,2 %) no se reproducen en 2025; añadí un aviso visible y no saco conclusiones territoriales de ese cruce.
5. **Un titular de mejora en 2025.** Lo descarté: solo bajan la depresión mayor, el tabaquismo diario y el sedentarismo, y las otras dos caídas son cambios de cuestionario o de tramos. La historia dice que «casi todo ha empeorado».
6. **Atribuir a la lista de espera un sesgo por renta.** Los datos muestran lo contrario (32,6 %–36,3 % en todos los tramos); la desigualdad económica aparece en el coste (dental, medicación, médica) y en el transporte. Reescribí el mensaje.
7. **Lenguaje causal.** Revisé todos los textos para hablar de asociación y no de causa: son dos olas transversales independientes y datos autoinformados.

## 5. Responsabilidad

Asumo la autoría de la formulación de las preguntas e hipótesis, las decisiones metodológicas (población, bases, tratamiento de la no respuesta, cambios de cuestionario, anomalía de 2023), la selección de indicadores y gráficos, la interpretación de los resultados, las conclusiones y la grabación y narración del vídeo. La IA ha sido una ayuda de redacción, de código y de revisión, nunca un sustituto del análisis ni de la comprobación.

**Firma:** ______________________________  
**Nombre:** Pablo Agudo Moreno  
**Fecha:** 30 de diciembre de 2026
