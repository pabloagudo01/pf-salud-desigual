# Control de entrega · Práctica final

**Fecha de cierre:** 30 de diciembre de 2026 · Pablo Agudo Moreno

## 1. Entrega en el aula virtual

El enunciado pide tres archivos con el nombre oficial (prefijo `PF_`). Los tres están en `entrega/`: los dos PDF y el vídeo, que has grabado y locutado tú (la IA no lo ha generado ni narrado).

| # | Archivo | Contenido | Estado |
|---|---|---|---|
| 1 | `entrega/PF_Memoria_Pablo_Agudo.pdf` | Portada con URL, QR y rango de páginas + memoria del proyecto (16 páginas) | Listo · 449 KB |
| 2 | `entrega/PF_Declaracion_IA_Pablo_Agudo.pdf` | Declaración de uso de IA en primera persona (2 páginas) | Generado · 52 KB · **falta tu firma** |
| 3 | `entrega/PF_Video_Pablo_Agudo.mp4` | Vídeo de presentación y narración: 5:59,1 · 1920×1080 · 60 fps · H.264 + AAC estéreo | Grabado · 49,9 MB · listo |

- **Declaración firmada:** imprime y firma a mano la última página de `entrega/PF_Declaracion_IA_Pablo_Agudo.pdf` (o fírmala digitalmente), y vuelve a guardar el PDF en la misma ruta. El script de construcción no sobrescribe esa copia si ya existe.
- **Vídeo:** `entrega/PF_Video_Pablo_Agudo.mp4` es la grabación `~/Desktop/2026-12-30 10-35-47.mp4` (guardada sin tocar en `video/PF_Video_Pablo_Agudo_original.mp4`, 6:01,5). Para no superar los 6:00 se han recortado 0,2 s de silencio inicial y se ha aplicado un 0,6 % de velocidad (atempo, tono conservado); no se ha cortado nada del discurso. Audio a −20,5 LUFS y pico verdadero −0,9 dBFS (el original llegaba a +2,8 dBTP).
- **Nombre exacto:** `PF_Memoria_Pablo_Agudo.pdf`, `PF_Declaracion_IA_Pablo_Agudo.pdf`, `PF_Video_Pablo_Agudo.mp4`. No añadas sufijos como `_final` o `_v2`.

## 2. Artefactos del proyecto

| Artefacto | Ruta | Estado |
|---|---|---|
| Microdatos originales (ESdE 2023 y 2025 + ECV) | `data/raw/` | Incluidos en el repo (9,2 MB) |
| Pipeline | `src/config.py`, `load.py`, `indicators.py`, `build_data.py`, `validate.py` | Ejecutado sin errores |
| Agregados | `data/processed/*.csv`, `story_data.json` | Regenerados |
| Datos de la web | `web/data/story_data.js` | Regenerado (~227 KB) |
| Pruebas | `tests/` | 21 superadas |
| Visualización | `web/index.html`, `assets/styles.css`, `assets/charts.js`, `assets/d3.v7.min.js` | Publicada en GitHub Pages |
| Memoria | `docs/memoria.md` → `docs/memoria.pdf` → `web/assets/memoria.pdf` | 15 páginas + portada = 16 (12 apartados; sin diseño, herramientas ni validación) |
| Declaración de IA | `docs/declaracion_ia.md` → `docs/declaracion_ia.pdf` | 2 páginas; la copia de `entrega/` se firma |
| Vídeo | `video/PF_Video_Pablo_Agudo_original.mp4` → `entrega/PF_Video_Pablo_Agudo.mp4` | 5:59,1 · 49,9 MB (ambos en `.gitignore`) |
| Fuentes y método | `docs/fuentes.md` | Revisado |
| Guion del vídeo | `docs/guion_video.md` | Texto hablado: 814 palabras · objetivo 5:35; el vídeo grabado dura 5:59 |
| Checklist | `docs/checklist_entrega.md` | Este documento |
| Imágenes de documentación | `docs/img/web_*.jpg`, `docs/entrega/qr.png` | Generadas desde la web publicada en local |
| Publicación | `.github/workflows/pages.yml` | Valida, prueba y despliega `web/` |
| Licencia | `LICENSE` (MIT + CC BY 4.0) | Incluida |
| Ejecución local | `run_all.sh`, `requirements.txt`, `README.md` | Listos |

## 3. Comprobaciones antes de subir

- [x] `./run_all.sh` termina sin errores (agregados + validación + pruebas).
- [x] `src/validate.py`: **5.408 comprobaciones superadas**.
- [x] `pytest -q`: **21 passed**.
- [x] `src/reconciliacion` reproduce las cifras del INE con la misma base: 74,0/68,3 (buena salud, toda la población), 57,7/66,2 (crónica), 14,6/16,2 (depresión), 16,6/15,4 (tabaco diario), 15,2/17,2 (obesidad), 7,8/10,2 (alcohol intensivo, base INE).
- [x] `web/index.html` abre sin errores de consola por `file://` y por `http.server`.
- [x] Selector de ola 2023/2025: actualiza portada, cifras clave, mapa de calor, salud mental y cuidados, hábitos, mapa, dispersión, barreras y explorador.
- [x] Mapa de calor: 3 indicadores × 3 sexos × 2 olas sin huecos; celdas enfocables y tabla de datos.
- [x] Mapa: 7 indicadores × 2 olas, clic y teclado; selección sincronizada con la dispersión; aviso de anomalía visible con depresión + 2023 y oculto en 2025.
- [x] Conciliación con el INE (sección 09): tabla visible y desplegada, 8 filas por ola, diferencia máxima 0,05 pp (redondeo); se actualiza con el selector 2023/2025.
- [x] Dispersión: 4 indicadores × 2 olas; etiquetas sin colisiones; correlaciones con Pearson y Spearman.
- [x] Evolución: mancuernas de 19 indicadores + cambio por grupo (6 indicadores); † en limitación y cuidado ≥ 20 h.
- [x] Barreras: ingresos / tamaño de municipio × 2 olas; salud mental solo en 2025.
- [x] Explorador: 30 perfiles (mínimo 226 casos), nueve indicadores y media nacional; regiones `aria-live`.
- [x] Sin `NaN`, `undefined` ni «—» indebidos en ninguna combinación; sin desbordamiento horizontal a 1440, 768 y 390 px.
- [x] Tablas de datos desplegables bajo todas las figuras; textos y cifras contrastados con `story_data.json`.
- [x] Memoria: 15 páginas + portada; 12 apartados (1–8, 9 Limitaciones, 10 Conclusiones, 11 Uso de IA, 12 Enlaces); figuras 1–3 con pie; sin la viñeta de licencia en los enlaces; sin caracteres ausentes; enlaces internos y externos correctos.
- [x] `web/assets/memoria.pdf` es copia de `docs/memoria.pdf` (mismo SHA-256).
- [x] Portada con la URL publicada, QR y rango de páginas actualizado automáticamente.
- [x] Declaración de IA en primera persona, coherente con el uso real (redacción, partes del código de la web y dudas del pipeline) y con la PR1 y la PEC 3; el vídeo se declara grabado, presentado y narrado por el autor.
- [x] Memoria (§11) y README alineados con la declaración: la IA figura como ayuda parcial y el vídeo como grabado y narrado por el autor.
- [x] Vídeo grabado y locutado por el autor, revisado (sin negros, audio continuo, un solo silencio de 1,0 s en 5:14, sincronía audio/imagen) y copiado como `entrega/PF_Video_Pablo_Agudo.mp4` (5:59,1; 49,9 MB).
- [ ] **Firma de la declaración de IA** (lado del estudiante).
- [ ] **Subida de los tres `PF_*` al aula virtual** (lado del estudiante).

## 4. Cifras de control

| Indicador (15+, salvo obesidad 18+) | 2023 | 2025 | Cambio |
|---|---:|---:|---:|
| Buena o muy buena salud | 70,9 % | 65,1 % | −5,8 pp |
| Mala o muy mala salud | 7,3 % | 8,9 % | +1,6 pp |
| Enfermedad crónica | 57,7 % | 66,2 % | +8,5 pp |
| Limitación ≥ 6 meses † | 27,3 % | 21,2 % | −6,1 pp |
| Cuadro depresivo activo | 14,6 % | 16,2 % | +1,6 pp |
| Bienestar (0–100) | 73,4 | 67,5 | −5,8 |
| Obesidad (18+) | 15,2 % | 17,2 % | +2,1 pp |
| Fuma a diario | 16,6 % | 15,4 % | −1,2 pp |
| Sedentarismo | 30,5 % | 25,7 % | −4,9 pp |
| Consumo intensivo de alcohol (base proyecto) | 8,0 % | 10,5 % | +2,6 pp |
| Cuida ≥ 1 vez/semana | 10,6 % | 13,8 % | +3,2 pp |
| Cuida ≥ 20 h (entre cuidadores) † | 39,9 % | 33,6 % | −6,3 pp |
| Antidepresivos | 6,3 % | 7,6 % | +1,3 pp |
| Sin asistencia médica por lista de espera | 22,1 % | 34,8 % | +12,7 pp |
| Atendida de salud mental no recibida (solo 2025) | — | 24,4 % | — |

Brechas de control (2025): buena salud 81,0 % (hombre, clase I) frente a 51,8 % (mujer, clase VI); depresión 19,6 % mujeres / 12,8 % hombres; brecha de depresión por clase 3,1 pp (I) a 9,6 pp (VI); 5.833.285 personas cuidadoras, 57,6 % mujeres; coste dental 19,0 % (<1.100 €) frente a 5,7 % (≥3.800 €); lista de espera 32,6 %–36,3 % en todos los tramos de renta; correlación renta–buena salud *r* = 0,06 (2025) y −0,32 (2023).

## 5. Publicación

- **Sitio:** <https://pabloagudo01.github.io/pf-salud-desigual/>
- **Repositorio:** <https://github.com/pabloagudo01/pf-salud-desigual> (público, licencia MIT + CC BY 4.0)
- **Contenido publicado:** solo la carpeta `web/` (HTML, CSS, D3, datos embebidos, imagen de la memoria y `assets/memoria.pdf`).
- **Flujo:** cada push a `main` ejecuta `validate.py`, `pytest` y despliega `web/` con GitHub Pages (`.github/workflows/pages.yml`).
- **Comprobado en producción (29 de diciembre de 2026, Chromium):**
  - el flujo de Actions ejecuta `src/validate.py` (5.408 comprobaciones) y `pytest` (21 superadas) antes de desplegar;
  - portada, `styles.css`, `charts.js`, `d3.v7.min.js`, `story_data.js`, `memoria.pdf` y `.nojekyll` responden 200 por HTTPS;
  - los 11 gráficos SVG se dibujan sin errores de consola ni recursos fallidos; el selector de ola, el mapa con su aviso de anomalía (visible con depresión + 2023, oculto en 2025) y el explorador funcionan;
  - sin desbordamiento horizontal a 1440, 768 y 390 px y sin `NaN` ni `undefined` en ninguna combinación de ola × indicador × sexo;
  - `LICENSE`, `README.md` y `docs/` son visibles en el repositorio público, con la URL del sitio como *homepage*.

## 6. Reconstruir los PDF de entrega

```bash
./scripts/build_pdf_entrega.sh
```

El script compila la memoria, sincroniza el rango de páginas de la portada, compila la portada, construye la declaración desde `docs/declaracion_ia.md`, une portada + memoria en `entrega/PF_Memoria_Pablo_Agudo.pdf`, copia la memoria a `web/assets/memoria.pdf` y crea `entrega/PF_Declaracion_IA_Pablo_Agudo.pdf` solo si no existe (para no pisar la copia firmada). Requiere `pandoc`, `xelatex` y `python3` con `pymupdf`.
