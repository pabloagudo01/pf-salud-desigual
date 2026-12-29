"""Validación de los resultados antes de publicar.

Uso:
    python src/validate.py

Comprueba, sin generar nada nuevo:
1. Que los agregados de `data/processed/` y `web/data/story_data.js` son
   coherentes con los microdatos (se recalcula una selección desde cero).
2. Que las cifras clave coinciden con las publicadas por el INE (notas de
   prensa) dentro del margen esperado.
3. Que no hay valores imposibles, celdas vacías ni territorios perdidos.
4. Que los avisos metodológicos (cambio de cuestionario, anomalía de 2023)
   están presentes en los datos que consume la web.

Sale con código 1 si algo falla.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (  # noqa: E402
    CCAA_ORDER,
    INDICATOR_ORDER,
    INDICATORS,
    INE_REFERENCE,
    PROCESSED,
    WAVES,
    WEB_DATA,
)
from indicators import add_indicators  # noqa: E402
from load import load_adult, load_children, weighted_mean, weighted_share  # noqa: E402

FAILS: list[str] = []
CHECKS = 0


def check(cond: bool, msg: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("  FALLO ·", msg)


def approx(a: float, b: float, tol: float) -> bool:
    if a is None or b is None or (isinstance(a, float) and np.isnan(a)):
        return False
    return abs(float(a) - float(b)) <= tol


def main() -> int:  # noqa: C901
    story = json.loads((PROCESSED / "story_data.json").read_text(encoding="utf-8"))
    nac = pd.read_csv(PROCESSED / "nacional.csv", dtype={"wave": str})
    rec = pd.read_csv(PROCESSED / "reconciliacion.csv", dtype={"wave": str})
    muestra = pd.read_csv(PROCESSED / "muestra.csv", dtype={"wave": str})
    calidad = pd.read_csv(PROCESSED / "calidad.csv", dtype={"wave": str})
    corr = pd.read_csv(PROCESSED / "correlaciones_ccaa.csv", dtype={"wave": str})

    # ------------------------------------------------------------------
    print("1 · Tamaño de muestra y población representada")
    # ------------------------------------------------------------------
    esperado = {("2023", "adulto"): 21032, ("2025", "adulto"): 21641, ("2023", "hogar"): 21077, ("2025", "hogar"): 21905}
    for (w, mod), n in esperado.items():
        row = muestra[(muestra["wave"] == w) & (muestra["module"] == mod)]
        check(len(row) == 1, f"muestra: falta {mod} {w}")
        if len(row):
            check(int(row["units"].iloc[0]) == n, f"muestra: {mod} {w} unidades {row['units'].iloc[0]} != {n}")
    for w in WAVES:
        pop = story["meta"]["pop_adultos"][w]
        check(41_000_000 < pop < 44_000_000, f"población adulta {w} fuera de rango: {pop}")

    # ------------------------------------------------------------------
    print("2 · Recálculo desde los microdatos (independiente de los CSV)")
    # ------------------------------------------------------------------
    for w in WAVES:
        d = add_indicators(load_adult(w), w)
        nat = nac[(nac["wave"] == w) & (nac["sex"] == "all")].iloc[0]
        for k in INDICATOR_ORDER:
            if w not in INDICATORS[k]["waves"]:
                continue
            v = d[k]
            if INDICATORS[k]["unit"] == "mean":
                val, _ = weighted_mean(v, d["weight"])
            else:
                val, _ = weighted_share(v, v.notna(), d["weight"])
            check(approx(val, nat[k], 0.011), f"{w} {k}: recalculado {val:.2f} vs tabla {nat[k]:.2f}")
        # Por sexo
        for sx in ("men", "women"):
            sub = d[d["sex"] == sx]
            ns = nac[(nac["wave"] == w) & (nac["sex"] == sx)].iloc[0]
            for k in ("good_health", "depression", "obesity", "waiting", "caregiver"):
                v = sub[k]
                val, _ = weighted_share(v, v.notna(), sub["weight"])
                check(approx(val, ns[k], 0.011), f"{w} {sx} {k}: {val:.2f} vs {ns[k]:.2f}")

    # ------------------------------------------------------------------
    print("3 · Reconciliación con las cifras oficiales del INE")
    # ------------------------------------------------------------------
    for w in WAVES:
        ref = INE_REFERENCE[w]
        r = rec[rec["wave"] == w]

        def micros(metric_start: str) -> float:
            m = r[r["metric"].str.startswith(metric_start)]
            check(len(m) == 1, f"reconciliación: no encuentro «{metric_start}» en {w}")
            return float(m["microdatos"].iloc[0])

        check(approx(micros("Buena o muy buena salud · toda la población"), ref["all_ages_good_health"], 0.06),
              f"{w}: buena salud todas las edades no coincide con INE")
        check(approx(micros("Enfermedad crónica"), ref["chronic"], 0.06), f"{w}: cronicidad no coincide con INE")
        check(approx(micros("Cuadro depresivo activo"), ref["depression"], 0.06), f"{w}: depresión no coincide con INE")
        check(approx(micros("Fuma a diario"), ref["daily_smoker"], 0.06), f"{w}: tabaco no coincide con INE")
        check(approx(micros("Obesidad"), ref["obesity_18"], 0.06), f"{w}: obesidad no coincide con INE")
        check(approx(micros("Consumo intensivo de alcohol · 15+ (base INE"), ref["binge"], 0.06),
              f"{w}: consumo intensivo (base INE) no coincide con INE")
        # La salud de 15+ debe ser MENOR que la de todas las edades (los menores
        # declaran mejor salud), y la brecha debe ser coherente.
        g15 = micros("Buena o muy buena salud · 15+")
        gall = float(r[r["metric"].str.startswith("Buena o muy buena salud · toda")]["microdatos"].iloc[0])
        check(g15 < gall, f"{w}: la buena salud 15+ ({g15}) debería ser menor que la de todas las edades ({gall})")
        # Por sexo, todas las edades: 2025 debe reproducir 73,6 / 63,1
        if w == "2025":
            aa = story["allAges"][w]["all_ages_by_sex"]
            check(approx(aa["men"], 73.6, 0.06) and approx(aa["women"], 63.1, 0.06),
                  f"2025: buena salud todas las edades por sexo {aa} no reproduce 73,6/63,1")
            ad = story["allAges"][w]["adult_good_health_by_sex"]
            check(ad["men"] < aa["men"] and ad["women"] < aa["women"],
                  "2025: los adultos 15+ deben tener peor salud que el total con menores en ambos sexos")

    # ------------------------------------------------------------------
    print("4 · Coherencia interna de tablas y datos de la web")
    # ------------------------------------------------------------------
    for w in WAVES:
        for key in ("byClass", "byClassSex", "byIncome", "byHabitat", "byAgeSex", "byAgeSexClass", "byCcaa", "byProfile"):
            rows = story[key][w]
            check(len(rows) > 0, f"story.{key}.{w} vacío")
            for r in rows:
                for k, val in r["values"].items():
                    if INDICATORS[k]["unit"] == "pct":
                        check(-0.001 <= val <= 100.001, f"{key} {w} {k} fuera de 0–100: {val}")
                    else:
                        check(0 <= val <= 100, f"{key} {w} {k} media fuera de rango: {val}")
        # CCAA
        cc = story["byCcaa"][w]
        check(sorted(r["code"] for r in cc) == sorted(CCAA_ORDER), f"CCAA {w}: territorios incompletos")
        check(all(r.get("renta") and r["renta"] > 5000 for r in cc), f"CCAA {w}: falta renta ECV")
        # Clase
        check([r["class"] for r in story["byClass"][w]] == ["I", "II", "III", "IV", "V", "VI"], f"clase {w}: orden o categorías")
        # Ingresos
        check([r["key"] for r in story["byIncome"][w]] == ["01", "02", "03", "04", "05"], f"ingresos {w}: categorías")
        # Hábitat
        check(len(story["byHabitat"][w]) == 4, f"hábitat {w}: deberían ser 4 grupos")
        # Indicadores por ola
        for k in INDICATOR_ORDER:
            tiene = (w in INDICATORS[k]["waves"])
            check((k in story["national"][w]["all"]) == tiene, f"nacional {w} {k}: presencia inesperada")
        # Pesos de clase: la población por clase debe sumar ~ población adulta con clase válida
        pop_cls = sum(r["pop"] for r in story["byClass"][w])
        check(0.9 * story["meta"]["pop_adultos"][w] < pop_cls <= story["meta"]["pop_adultos"][w],
              f"clase {w}: población con clase válida fuera de rango ({pop_cls})")

    # Calidad: sin 'n_valid' > n_total ni exclusiones negativas
    check((calidad["n_valid"] <= calidad["n_total"]).all(), "calidad: n_valid > n_total")
    check((calidad["n_excluded"] >= 0).all(), "calidad: exclusiones negativas")
    for k in ("binge", "waiting", "care20", "unmet_mh"):
        q = calidad[(calidad["wave"] == "2025") & (calidad["indicator"] == k)]
        check(len(q) == 1 and q["n_total"].iloc[0] > 0, f"calidad: falta {k} 2025")

    # Correlaciones: r en [-1, 1], 19 territorios
    check(corr["pearson_r"].abs().max() <= 1, "correlaciones: |r| > 1")
    check((corr["n_ccaa"] == 19).all(), "correlaciones: no son 19 territorios")

    # Evolución: 2023→2025 debe cuadrar con la resta
    story_evo = story["evolution"]
    for k, blocks in story_evo.items():
        t = blocks["total"]
        check(approx(t["delta"], t["y2025"] - t["y2023"], 0.011), f"evolución {k}: delta no cuadra")
        check(len(blocks["class"]) == 6 and len(blocks["income"]) == 5 and len(blocks["age5"]) == 5,
              f"evolución {k}: grupos incompletos")
    # Indicadores 2025 sin 2023 no deben tener bloque de evolución
    check("unmet_mh" not in story_evo and "mh_need" not in story_evo, "evolución: indicadores solo-2025 no deberían aparecer")
    # Indicadores con cambio de cuestionario deben estar en la evolución con aviso
    check("limited" in story_evo and "care20" in story_evo, "evolución: faltan limited o care20")
    check("cambio de cuestionario" in INDICATORS["limited"]["note"].lower(), "limited: falta la nota de cambio de cuestionario")

    # Aviso territorial de depresión 2023
    cav = story.get("territorialCaveats", {}).get("depression", {}).get("2023", "")
    check("Valenciana" in cav and "Melilla" in cav, "falta el aviso territorial de depresión 2023")

    # ------------------------------------------------------------------
    print("5 · Archivos publicados")
    # ------------------------------------------------------------------
    js = (WEB_DATA / "story_data.js").read_text(encoding="utf-8")
    check(js.startswith("/*") and "window.STORY_DATA = " in js, "story_data.js: formato inesperado")
    payload = js.split("window.STORY_DATA = ", 1)[1].rsplit(";", 1)[0]
    check(json.loads(payload) == story, "story_data.js y story_data.json no coinciden")
    for f in ("LICENSE", "README.md", "index.html", "assets/styles.css", "assets/charts.js", "assets/d3.v7.min.js"):
        p = (WEB_DATA.parent.parent / f) if f in ("LICENSE", "README.md") else (WEB_DATA.parent / f)
        check(p.exists(), f"falta {p}")

    # ------------------------------------------------------------------
    print()
    if FAILS:
        print(f"✗ {len(FAILS)} fallos de {CHECKS} comprobaciones")
        for f in FAILS:
            print("  -", f)
        return 1
    print(f"✓ {CHECKS} comprobaciones superadas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
