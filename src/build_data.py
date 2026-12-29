"""Construye todos los agregados del proyecto (CSV + datos de la web).

Uso:
    python src/build_data.py

Salidas:
    data/processed/*.csv          tablas auditables
    web/data/story_data.js        ventana `window.STORY_DATA` para la web
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from config import (
    AGE_LABELS,
    CCAA,
    CCAA_ORDER,
    CLASS_LABELS,
    CLASS_ORDER,
    CLASS_SHORT,
    HABITAT_LABELS,
    HABITAT_ORDER,
    INCOME_LABELS,
    INCOME_ORDER,
    INDICATOR_ORDER,
    INDICATORS,
    INE_REFERENCE,
    PROCESSED,
    PROJECT_DATE,
    SEX_LABELS,
    WAVES,
    WEB_DATA,
)
from indicators import add_indicators, check_indicator_columns, indicator_columns_for_wave
from load import (
    load_adult,
    load_children,
    load_households,
    load_renta_ccaa,
    weighted_mean,
    weighted_share,
)

WEIGHT = "weight"

# Agrupación de clase social para el explorador (3 bloques con celdas robustas)
CLASS_GROUPS = {"I-II": ["I", "II"], "III-IV": ["III", "IV"], "V-VI": ["V", "VI"]}
CLASS_GROUP_LABELS = {"I-II": "Clases I–II", "III-IV": "Clases III–IV", "V–VI": "Clases V–VI"}

# Indicadores que se muestran en el explorador de perfiles
PROFILE_INDICATORS = [
    "good_health",
    "bad_health",
    "limited",
    "depression",
    "obesity",
    "daily_smoker",
    "inactive",
    "caregiver",
    "waiting",
]
# Indicadores destacados en cada bloque de la historia
CARE_INDICATORS = ["caregiver", "care20", "depression", "antidep", "wellbeing"]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def r2(x):
    if x is None:
        return None
    try:
        if np.isnan(x):
            return None
    except TypeError:
        pass
    return round(float(x), 2)


def estimate(df: pd.DataFrame, cols: list[str], weight: str = WEIGHT) -> dict:
    """Estima los indicadores pedidos sobre un subconjunto de adultos."""
    out: dict[str, float | None] = {}
    for k in cols:
        if k not in df.columns:
            out[k] = None
            continue
        v = df[k]
        if INDICATORS[k]["unit"] == "mean":
            val, _ = weighted_mean(v, df[weight])
        else:
            val, _ = weighted_share(v, v.notna(), df[weight])
        out[k] = r2(val)
    return out


def row_stats(df: pd.DataFrame) -> dict:
    return {"n": int(len(df)), "pop": int(round(df[WEIGHT].sum())) if len(df) else 0}


def grouped_table(
    df: pd.DataFrame,
    by: list[str],
    cols: list[str],
    weight: str = WEIGHT,
    min_n: int = 1,
) -> pd.DataFrame:
    rows = []
    grouper = by[0] if len(by) == 1 else by
    for key, g in df.groupby(grouper, observed=True, dropna=False):
        if len(g) < min_n:
            continue
        key = key if isinstance(key, tuple) else (key,)
        row = dict(zip(by, key))
        row.update(row_stats(g))
        row.update(estimate(g, cols, weight))
        rows.append(row)
    return pd.DataFrame(rows)


def add_wave_suffix(df23: pd.DataFrame, df25: pd.DataFrame) -> pd.DataFrame:
    """Une dos tablas por sus claves comunes y calcula el delta 2023→2025."""
    keys = [c for c in df23.columns if c not in ("n", "pop") and c not in INDICATOR_ORDER]
    m = df23.merge(df25, on=keys, suffixes=("_2023", "_2025"), how="outer")
    return m


# ---------------------------------------------------------------------------
# Construcción de tablas
# ---------------------------------------------------------------------------
def build_sample_table() -> pd.DataFrame:
    rows = []
    for w in WAVES:
        for kind in ("adulto", "hogar", "menor"):
            from load import read_raw

            raw = read_raw(w, kind)
            if kind == "hogar":
                hh = load_households(w)
                rows.append(
                    {
                        "wave": w,
                        "module": "hogar",
                        "title": "Hogar",
                        "records": int(len(raw)),
                        "units": int(raw["IDENTHOGAR"].nunique()),
                        "variables": int(raw.shape[1]),
                        "weighted_population": int(round(hh["FACTORHOGAR"].sum())),
                        "weight_variable": "FACTORHOGAR",
                    }
                )
            elif kind == "adulto":
                a = add_indicators(load_adult(w), w)
                rows.append(
                    {
                        "wave": w,
                        "module": "adulto",
                        "title": "Adulto (15+)",
                        "records": int(len(raw)),
                        "units": int(len(raw)),
                        "variables": int(raw.shape[1]),
                        "weighted_population": int(round(a[WEIGHT].sum())),
                        "weight_variable": "FACTORADULTO",
                    }
                )
            else:
                m = load_children(w)
                rows.append(
                    {
                        "wave": w,
                        "module": "menor",
                        "title": "Menor (0–14)",
                        "records": int(len(raw)),
                        "units": int(len(raw)),
                        "variables": int(raw.shape[1]),
                        "weighted_population": int(round(m["weight"].sum())),
                        "weight_variable": "FACTORMENOR",
                    }
                )
    return pd.DataFrame(rows)


def build_all_ages_good_health() -> dict:
    """Reconciliación con la cifra oficial: buena salud de TODA la población
    (adultos 15+ y menores de 0–14, con su factor propio)."""
    out = {}
    for w in WAVES:
        a = load_adult(w)
        m = load_children(w)
        good_a = a["C1"].isin(["1", "2"])
        good_m = m["B1m"].isin(["1", "2"])
        valid_m = m["B1m"].isin(list("12345"))
        wa, wm = a[WEIGHT], m["weight"]
        pct = 100.0 * (
            np.average(good_a, weights=wa) * wa.sum()
            + np.average(good_m[valid_m].astype(float), weights=wm[valid_m]) * wm[valid_m].sum()
        ) / (wa.sum() + wm[valid_m].sum())
        by_sex = {}
        for code, lab in (("1", "men"), ("2", "women")):
            sa = a["sex"] == lab
            sm = valid_m & (m["SEXOm"].astype(str) == code)
            w_a, w_m = wa[sa], wm[sm]
            by_sex[lab] = r2(
                100.0
                * (
                    np.average(good_a[sa], weights=w_a) * w_a.sum()
                    + np.average(good_m[sm].astype(float), weights=w_m) * w_m.sum()
                )
                / (w_a.sum() + w_m.sum())
            )
        out[w] = {
            "all_ages_good_health": r2(pct),
            "all_ages_by_sex": by_sex,
            "adult_good_health_by_sex": {
                lab: r2(100.0 * np.average(good_a[a["sex"] == lab], weights=wa[a["sex"] == lab]))
                for lab in ("men", "women")
            },
            "adult_pop": int(round(wa.sum())),
            "minor_pop": int(round(wm[valid_m].sum())),
        }
    return out


def build_tables():
    ind_all = INDICATOR_ORDER
    adult = {}
    for w in WAVES:
        d = add_indicators(load_adult(w), w)
        check_indicator_columns(d)
        adult[w] = d

    # --- 1. Nacional por ola y sexo -----------------------------------------
    nat_rows = []
    for w, d in adult.items():
        for sx in ("all", "men", "women"):
            sub = d if sx == "all" else d[d["sex"] == sx]
            row = {"wave": w, "sex": sx, "sex_label": SEX_LABELS[sx]}
            row.update(row_stats(sub))
            row.update(estimate(sub, ind_all))
            nat_rows.append(row)
    national = pd.DataFrame(nat_rows)

    # --- 2. Por clase social (total y por sexo) ------------------------------
    def class_table(d, by_sex=False):
        cols = ind_all
        if by_sex:
            rows = []
            for (sx, cl), g in d.dropna(subset=["class"]).groupby(["sex", "class"], observed=True):
                r = {"sex": sx, "class": cl}
                r.update(row_stats(g))
                r.update(estimate(g, cols))
                rows.append(r)
            return pd.DataFrame(rows)
        dc = d.dropna(subset=["class"])
        return grouped_table(dc, ["class"], cols)

    by_class = {w: class_table(d) for w, d in adult.items()}
    by_class_sex = {w: class_table(d, by_sex=True) for w, d in adult.items()}

    # --- 3. Por ingresos del hogar -------------------------------------------
    by_income = {
        w: grouped_table(d.dropna(subset=["income"]), ["income"], ind_all)
        for w, d in adult.items()
    }

    # --- 4. Por hábitat -------------------------------------------------------
    by_habitat = {
        w: grouped_table(d.dropna(subset=["habitat"]), ["habitat"], ind_all)
        for w, d in adult.items()
    }

    # --- 5. Por sexo y grupo de edad -----------------------------------------
    by_age_sex = {
        w: grouped_table(d, ["sex", "age5"], ind_all) for w, d in adult.items()
    }
    # Total por edad (para evolución por edad)
    by_age = {w: grouped_table(d, ["age5"], ind_all) for w, d in adult.items()}
    # Clase × edad × sexo (mapa de calor de H1)
    by_age_sex_class = {
        w: grouped_table(d.dropna(subset=["class"]), ["sex", "age5", "class"], ind_all)
        for w, d in adult.items()
    }
    # Clase × edad para ambos sexos (vista «Todos» del mapa de calor)
    by_age_class = {
        w: grouped_table(d.dropna(subset=["class"]), ["age5", "class"], ind_all)
        for w, d in adult.items()
    }

    # --- 6. Por CCAA (+ renta ECV) -------------------------------------------
    renta = load_renta_ccaa()
    by_ccaa = {}
    for w, d in adult.items():
        t = grouped_table(d.dropna(subset=["ccaa"]), ["ccaa"], ind_all)
        t = t.merge(renta[["ccaa", "renta_media_persona", "renta_anio"]], on="ccaa", how="left")
        by_ccaa[w] = t

    # --- 7. Perfiles para el explorador (sexo × edad × clase agrupada) -------
    def profile_table(d):
        dd = d.dropna(subset=["class"]).copy()
        inv = {v: k for k, vs in CLASS_GROUPS.items() for v in vs}
        dd["class_group"] = dd["class"].map(inv)
        rows = []
        for (sx, ag, cg), g in dd.groupby(["sex", "age5", "class_group"], observed=True):
            r = {"sex": sx, "age": str(ag), "class_group": cg}
            r.update(row_stats(g))
            r.update(estimate(g, PROFILE_INDICATORS))
            rows.append(r)
        return pd.DataFrame(rows)

    by_profile = {w: profile_table(d) for w, d in adult.items()}

    # --- 8. Cuidados: carga por sexo y clase ---------------------------------
    def care_table(d):
        rows = []
        for sx in ("all", "men", "women"):
            for cl in ["all"] + CLASS_ORDER:
                sub = d if sx == "all" else d[d["sex"] == sx]
                sub = sub if cl == "all" else sub[sub["class"] == cl]
                if len(sub) == 0:
                    continue
                wgt = sub[WEIGHT]
                caregivers = sub[sub["caregiver"] == 1]
                care20 = caregivers[caregivers["care20"] == 1]
                cg_pct, _ = weighted_share(sub["caregiver"], sub["caregiver"].notna(), wgt)
                c20_pct, n20 = weighted_share(caregivers["care20"], caregivers["care20"].notna(), caregivers[WEIGHT])
                if d["wave"].iloc[0] == "2025":
                    c40_pct, _ = weighted_share(
                        caregivers["T3"].astype("string").isin(["5", "6"]),
                        caregivers["care20"].notna(),
                        caregivers[WEIGHT],
                    )
                else:
                    c40_pct = float("nan")
                rows.append(
                    {
                        "sex": sx,
                        "class": cl,
                        "n": int(len(sub)),
                        "pop": int(round(wgt.sum())),
                        "caregiver_pct": r2(cg_pct),
                        "care20_pct": r2(c20_pct),
                        "caregivers_pop": int(round(caregivers[WEIGHT].sum())),
                        "care20_pop": int(round(care20[WEIGHT].sum())),
                        "care40_pct": r2(c40_pct),
                        "n_caregivers": int(len(caregivers)),
                        "n_care20": int(n20),
                    }
                )
        return pd.DataFrame(rows)

    care = {w: care_table(d) for w, d in adult.items()}

    # --- 9. Evolución 2023→2025 por indicador y colectivo --------------------
    def evo_block(t23: pd.DataFrame, t25: pd.DataFrame, group_cols: list[str]) -> dict:
        m = t23.merge(t25, on=group_cols, suffixes=("_2023", "_2025"), how="outer")
        out = {}
        for _, row in m.iterrows():
            key = row[group_cols[0]] if len(group_cols) == 1 else "|".join(str(row[c]) for c in group_cols)
            block = {"y2023": None, "y2025": None, "delta": None, "n2023": int(row.get("n_2023", 0) or 0), "n2025": int(row.get("n_2025", 0) or 0)}
            for ind in INDICATOR_ORDER:
                c23, c25 = f"{ind}_2023", f"{ind}_2025"
                if c23 in row and c25 in row and pd.notna(row[c23]) and pd.notna(row[c25]):
                    block[ind] = {
                        "y2023": r2(row[c23]),
                        "y2025": r2(row[c25]),
                        "delta": r2(row[c25] - row[c23]),
                        "n2023": int(row.get("n_2023", 0) or 0),
                        "n2025": int(row.get("n_2025", 0) or 0),
                    }
            out[key] = block
        return out

    evo_rows = []
    evolution = {}
    for ind in INDICATOR_ORDER:
        if "2023" not in INDICATORS[ind]["waves"] or "2025" not in INDICATORS[ind]["waves"]:
            continue
        n23, n25 = national[national["wave"] == "2023"], national[national["wave"] == "2025"]
        blocks = {
            "total": evo_block(n23[n23["sex"] == "all"], n25[n25["sex"] == "all"], ["sex"])["all"][ind],
            "sex": {
                k: v[ind]
                for k, v in evo_block(
                    n23[n23["sex"] != "all"], n25[n25["sex"] != "all"], ["sex"]
                ).items()
            },
            "age5": {k: v[ind] for k, v in evo_block(by_age["2023"], by_age["2025"], ["age5"]).items()},
            "class": {k: v[ind] for k, v in evo_block(by_class["2023"], by_class["2025"], ["class"]).items()},
            "income": {k: v[ind] for k, v in evo_block(by_income["2023"], by_income["2025"], ["income"]).items()},
            "habitat": {k: v[ind] for k, v in evo_block(by_habitat["2023"], by_habitat["2025"], ["habitat"]).items()},
            "ccaa": {k: v[ind] for k, v in evo_block(by_ccaa["2023"], by_ccaa["2025"], ["ccaa"]).items()},
        }
        evolution[ind] = blocks
        for gtype, gblock in blocks.items():
            if gtype == "total":
                evo_rows.append({"indicator": ind, "group_type": "total", "group": "all", "y2023": gblock["y2023"], "y2025": gblock["y2025"], "delta": gblock["delta"], "n2023": gblock["n2023"], "n2025": gblock["n2025"]})
            else:
                for g, b in gblock.items():
                    evo_rows.append({"indicator": ind, "group_type": gtype, "group": g, "y2023": b["y2023"], "y2025": b["y2025"], "delta": b["delta"], "n2023": b["n2023"], "n2025": b["n2025"]})
    evolution_long = pd.DataFrame(evo_rows)

    # --- 10. Calidad / no respuesta ------------------------------------------
    q_rows = []
    for w, d in adult.items():
        for ind in INDICATOR_ORDER:
            if w not in INDICATORS[ind]["waves"]:
                continue
            v = d[ind]
            n_total = int(len(d))
            n_valid = int(v.notna().sum())
            q_rows.append(
                {
                    "wave": w,
                    "indicator": ind,
                    "n_total": n_total,
                    "n_valid": n_valid,
                    "n_excluded": n_total - n_valid,
                    "pct_excluded": r2(100 * (n_total - n_valid) / n_total),
                    "base": INDICATORS[ind]["base"],
                }
            )
    quality = pd.DataFrame(q_rows)

    # --- 11. Reconciliación con cifras oficiales -----------------------------
    rec_rows = []
    all_ages = build_all_ages_good_health()
    for w in WAVES:
        ref = INE_REFERENCE[w]
        nat = national[(national["wave"] == w) & (national["sex"] == "all")].iloc[0]
        # R3 con la base que usa el INE (todos los adultos, incluidos los NC)
        d = adult[w]
        r3 = d["R3"].fillna("").astype(str)
        binge_ine, _ = weighted_share(r3.isin([f"0{i}" for i in range(1, 7)]).astype(float), pd.Series(True, index=d.index), d[WEIGHT])
        rec_rows += [
            {"wave": w, "metric": "Buena o muy buena salud · 15+ (microdatos, FACTORADULTO)", "microdatos": nat["good_health"], "ine": None, "nota": "Indicador de este proyecto (población de 15 y más años)"},
            {"wave": w, "metric": "Buena o muy buena salud · toda la población (15+ y 0–14)", "microdatos": all_ages[w]["all_ages_good_health"], "ine": ref["all_ages_good_health"], "nota": "Cifra oficial de la nota de prensa; incluye menores (B1m y FACTORMENOR)"},
            {"wave": w, "metric": "Enfermedad crónica · 15+", "microdatos": nat["chronic"], "ine": ref["chronic"], "nota": "C2"},
            {"wave": w, "metric": "Cuadro depresivo activo · 15+", "microdatos": nat["depression"], "ine": ref["depression"], "nota": "CUADROS_DEPRESIVOS"},
            {"wave": w, "metric": "Fuma a diario · 15+", "microdatos": nat["daily_smoker"], "ine": ref["daily_smoker"], "nota": "Q1"},
            {"wave": w, "metric": "Obesidad · 18+", "microdatos": nat["obesity"], "ine": ref["obesity_18"], "nota": "IMC (T_IMC); base 18+"},
            {"wave": w, "metric": "Consumo intensivo de alcohol · 15+ (base INE: incluye NC)", "microdatos": r2(binge_ine), "ine": ref["binge"], "nota": "R3 con el denominador oficial (todos los adultos)"},
            {"wave": w, "metric": "Consumo intensivo de alcohol · 15+ (nuestra base: excluye NC)", "microdatos": nat["binge"], "ine": None, "nota": "Mismo numerador; se excluyen 417 NC (2023) y 655 NC (2025)"},
        ]
    reconciliation = pd.DataFrame(rec_rows)

    # --- 12. Correlaciones territoriales (H4) --------------------------------
    corr = []
    for w in WAVES:
        t = by_ccaa[w].copy()
        for y in ["good_health", "bad_health", "obesity", "waiting", "depression", "chronic"]:
            sub = t[["renta_media_persona", y]].dropna()
            r = float(np.corrcoef(sub["renta_media_persona"], sub[y])[0, 1])
            rho = float(sub["renta_media_persona"].rank().corr(sub[y].rank()))
            corr.append({"wave": w, "x": "renta_media_persona", "y": y, "pearson_r": r2(r), "spearman_rho": r2(rho), "n_ccaa": int(len(sub))})
    correlations = pd.DataFrame(corr)

    return {
        "adult": adult,
        "national": national,
        "by_class": by_class,
        "by_class_sex": by_class_sex,
        "by_income": by_income,
        "by_habitat": by_habitat,
        "by_age_sex": by_age_sex,
        "by_age": by_age,
        "by_age_sex_class": by_age_sex_class,
        "by_age_class": by_age_class,
        "by_ccaa": by_ccaa,
        "by_profile": by_profile,
        "care": care,
        "evolution": evolution,
        "evolution_long": evolution_long,
        "quality": quality,
        "reconciliation": reconciliation,
        "correlations": correlations,
        "all_ages": all_ages,
    }


# ---------------------------------------------------------------------------
# Datos de la web
# ---------------------------------------------------------------------------
def records(df: pd.DataFrame, extra_keep: list[str] | None = None) -> list[dict]:
    return df.replace({np.nan: None}).to_dict(orient="records")


def build_story(tb: dict) -> dict:
    adult = tb["adult"]
    meta = {
        "title": "La salud desigual de la población española",
        "subtitle": "Encuesta de Salud de España (ESdE) 2023 y 2025 · microdatos del INE",
        "author": "Pablo Agudo Moreno",
        "course": "Visualización de datos · UOC · Práctica final",
        "date": PROJECT_DATE,
        "waves": list(WAVES),
        "n_adultos": {w: int(len(adult[w])) for w in WAVES},
        "pop_adultos": {w: int(round(adult[w][WEIGHT].sum())) for w in WAVES},
        "n_households": {w: int(load_households(w).shape[0]) for w in WAVES},
        "note_15plus": "Todas las cifras se refieren a población de 15 y más años salvo la obesidad (18+) y la renta (ECV 2025, todos los hogares).",
        "ine_reference": INE_REFERENCE,
    }

    story = {
        "meta": meta,
        "indicators": INDICATORS,
        "indicatorOrder": INDICATOR_ORDER,
        "national": {
            w: {
                r["sex"]: {k: v for k, v in r.items() if k in INDICATORS and w in INDICATORS[k]["waves"] and pd.notna(v)}
                for r in records(tb["national"][tb["national"]["wave"] == w])
            }
            for w in WAVES
        },
        "byClass": {
            w: [
                {**{"class": r["class"], "n": r["n"], "pop": r["pop"]}, "values": {k: r[k] for k in INDICATOR_ORDER if k in r and pd.notna(r[k])}}
                for r in records(tb["by_class"][w])
            ]
            for w in WAVES
        },
        "byClassSex": {
            w: [
                {"sex": r["sex"], "class": r["class"], "n": r["n"], "pop": r["pop"], "values": {k: r[k] for k in INDICATOR_ORDER if k in r and pd.notna(r[k])}}
                for r in records(tb["by_class_sex"][w])
            ]
            for w in WAVES
        },
        "byIncome": {
            w: [
                {"key": r["income"], "label": INCOME_LABELS[r["income"]], "short": INCOME_LABELS[r["income"]], "n": r["n"], "pop": r["pop"], "values": {k: r[k] for k in INDICATOR_ORDER if k in r and pd.notna(r[k])}}
                for r in records(tb["by_income"][w])
            ]
            for w in WAVES
        },
        "byHabitat": {
            w: [
                {"key": r["habitat"], "label": HABITAT_LABELS[r["habitat"]], "short": HABITAT_LABELS[r["habitat"]], "n": r["n"], "pop": r["pop"], "values": {k: r[k] for k in INDICATOR_ORDER if k in r and pd.notna(r[k])}}
                for r in records(tb["by_habitat"][w])
            ]
            for w in WAVES
        },
        "byAgeSex": {
            w: [
                {"sex": r["sex"], "age": r["age5"], "n": r["n"], "pop": r["pop"], "values": {k: r[k] for k in INDICATOR_ORDER if k in r and pd.notna(r[k])}}
                for r in records(tb["by_age_sex"][w])
            ]
            for w in WAVES
        },
        "byAgeSexClass": {
            w: [
                {"sex": r["sex"], "age": r["age5"], "class": r["class"], "n": r["n"], "pop": r["pop"], "values": {k: r[k] for k in INDICATOR_ORDER if k in r and pd.notna(r[k])}}
                for r in records(tb["by_age_sex_class"][w])
            ]
            for w in WAVES
        },
        "byAgeClass": {
            w: [
                {"age": r["age5"], "class": r["class"], "n": r["n"], "pop": r["pop"], "values": {k: r[k] for k in INDICATOR_ORDER if k in r and pd.notna(r[k])}}
                for r in records(tb["by_age_class"][w])
            ]
            for w in WAVES
        },
        # Avisos territoriales detectados al validar los datos (se muestran en la web).
        "territorialCaveats": {
            "depression": {
                "2023": "En los microdatos de 2023, Comunitat Valenciana (27,3 %) y Melilla (2,2 %) presentan valores de cuadros depresivos que no se reproducen en 2025 (14,8 % y 15,4 %). No podemos auditar la causa con los ficheros disponibles: la depresión por comunidad solo se lee con seguridad en 2025.",
            }
        },
        "byCcaa": {
            w: [
                {
                    "code": r["ccaa"],
                    "name": CCAA[r["ccaa"]]["name"],
                    "short": CCAA[r["ccaa"]]["short"],
                    "abbr": CCAA[r["ccaa"]]["abbr"],
                    "tile": list(CCAA[r["ccaa"]]["tile"]),
                    "n": r["n"],
                    "pop": r["pop"],
                    "renta": r["renta_media_persona"],
                    "values": {k: r[k] for k in INDICATOR_ORDER if k in r and pd.notna(r[k])},
                }
                for r in records(tb["by_ccaa"][w])
            ]
            for w in WAVES
        },
        "byProfile": {
            w: [
                {"sex": r["sex"], "age": r["age"], "class": r["class_group"], "n": r["n"], "pop": r["pop"], "values": {k: r[k] for k in PROFILE_INDICATORS if k in r and pd.notna(r[k])}}
                for r in records(tb["by_profile"][w])
            ]
            for w in WAVES
        },
        "care": {w: [r for r in records(tb["care"][w])] for w in WAVES},
        "evolution": tb["evolution"],
        "quality": records(tb["quality"]),
        "correlations": records(tb["correlations"]),
        "sample": records(build_sample_table()),
        "reconciliation": records(tb["reconciliation"]),
        "allAges": tb["all_ages"],
        "labels": {
            "sex": SEX_LABELS,
            "class": CLASS_SHORT,
            "classLong": CLASS_LABELS,
            "classGroups": CLASS_GROUP_LABELS,
            "age": AGE_LABELS,
            "income": INCOME_LABELS,
            "habitat": HABITAT_LABELS,
            "ccaaOrder": CCAA_ORDER,
        },
    }
    return story


def write_outputs(tb: dict, story: dict) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    WEB_DATA.mkdir(parents=True, exist_ok=True)

    tb["national"].to_csv(PROCESSED / "nacional.csv", index=False)
    for w in WAVES:
        tb["by_class"][w].to_csv(PROCESSED / f"por_clase_{w}.csv", index=False)
        tb["by_class_sex"][w].to_csv(PROCESSED / f"por_clase_sexo_{w}.csv", index=False)
        tb["by_income"][w].to_csv(PROCESSED / f"por_ingresos_{w}.csv", index=False)
        tb["by_habitat"][w].to_csv(PROCESSED / f"por_habitat_{w}.csv", index=False)
        tb["by_age_sex"][w].to_csv(PROCESSED / f"por_edad_sexo_{w}.csv", index=False)
        tb["by_age_sex_class"][w].to_csv(PROCESSED / f"por_edad_sexo_clase_{w}.csv", index=False)
        tb["by_age_class"][w].to_csv(PROCESSED / f"por_edad_clase_{w}.csv", index=False)
        tb["by_ccaa"][w].to_csv(PROCESSED / f"por_ccaa_{w}.csv", index=False)
        tb["by_profile"][w].to_csv(PROCESSED / f"por_perfil_{w}.csv", index=False)
        tb["care"][w].to_csv(PROCESSED / f"cuidados_{w}.csv", index=False)
    tb["by_age"]["2023"].to_csv(PROCESSED / "por_edad_2023.csv", index=False)
    tb["by_age"]["2025"].to_csv(PROCESSED / "por_edad_2025.csv", index=False)
    tb["evolution_long"].to_csv(PROCESSED / "evolucion.csv", index=False)
    tb["quality"].to_csv(PROCESSED / "calidad.csv", index=False)
    tb["reconciliation"].to_csv(PROCESSED / "reconciliacion.csv", index=False)
    tb["correlations"].to_csv(PROCESSED / "correlaciones_ccaa.csv", index=False)
    build_sample_table().to_csv(PROCESSED / "muestra.csv", index=False)
    (PROCESSED / "story_data.json").write_text(
        json.dumps(story, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    js = "/* Generado por src/build_data.py — no editar a mano. */\nwindow.STORY_DATA = " + json.dumps(
        story, ensure_ascii=False, separators=(",", ":")
    ) + ";\n"
    (WEB_DATA / "story_data.js").write_text(js, encoding="utf-8")


def main() -> None:
    tb = build_tables()
    story = build_story(tb)
    write_outputs(tb, story)
    print("OK · agregados en data/processed y web/data/story_data.js")
    print("   adultos:", {w: len(tb["adult"][w]) for w in WAVES})
    print("   Tamaño story_data.js:", (WEB_DATA / "story_data.js").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
