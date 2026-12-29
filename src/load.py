"""Carga y preparación de los microdatos de la ESdE (INE) y de la renta de la ECV.

Reglas:
- Los ficheros originales de `data/raw/` no se modifican.
- Las variables derivadas se construyen en una capa aparte (`indicators.py`).
- Nunca se imputan valores: los códigos «No contesta» / «No consta» se
  convierten en ausentes en el indicador correspondiente.
"""
from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
import pandas as pd

from config import (
    AGE_BINS,
    AGE_LABELS,
    CCAA,
    CCAA_ECV_NAME,
    CLASS_FROM_CODE,
    HABITAT_FROM_CODE,
    INCOME_LABELS,
    RAW_ECV,
    RAW_ESDE,
    SEX_FROM_CODE,
    WAVES,
)

MODULE_TITLES = {"adulto": "Adulto (15+)", "hogar": "Hogar", "menor": "Menor (0–14)"}


def esde_dir(wave: str, module: str):
    return RAW_ESDE / wave / f"ESdE{module}_{wave}"


def design(wave: str, module: str) -> dict:
    """Diseño de registro oficial (descripciones y catálogos de valores)."""
    path = esde_dir(wave, module) / f"dr_ESdE{module}_{wave}.json"
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def read_raw(wave: str, module: str) -> pd.DataFrame:
    path = esde_dir(wave, module) / f"md_ESdE{module}_{wave}.parquet"
    return pd.read_parquet(path)


def load_households(wave: str) -> pd.DataFrame:
    """Una fila por hogar (el fichero de hogar repite el hogar por miembro)."""
    raw = read_raw(wave, "hogar")
    # Comprobación: las variables de hogar deben ser constantes dentro del hogar.
    check_cols = ["CCAA", "ESTRATO", "INGRESOS", "FACTORHOGAR", "NADULTOS", "NMENORES"]
    nun = raw.groupby("IDENTHOGAR", sort=False)[check_cols].nunique(dropna=False)
    bad = (nun > 1).any()
    if bad.any():
        raise ValueError(f"Variables de hogar no constantes en {wave}: {list(bad[bad].index)}")
    hh = raw.drop_duplicates("IDENTHOGAR").copy()
    hh["ccaa"] = hh["CCAA"].astype(str).str.zfill(2)
    hh["income"] = hh["INGRESOS"].where(hh["INGRESOS"].isin(INCOME_LABELS))
    hh["habitat"] = hh["ESTRATO"].astype(str).map(HABITAT_FROM_CODE)
    hh["personas"] = pd.to_numeric(hh["NADULTOS"], errors="coerce") + pd.to_numeric(
        hh["NMENORES"], errors="coerce"
    )
    return hh


def load_adult(wave: str) -> pd.DataFrame:
    """Adulto seleccionado (15+) enriquecido con variables del hogar y derivadas."""
    a = read_raw(wave, "adulto").copy()
    hh = load_households(wave)

    # El fichero de adulto tiene exactamente un adulto seleccionado por hogar.
    if a["IDENTHOGAR"].duplicated().any():
        raise ValueError(f"IDENTHOGAR duplicado en el fichero de adulto {wave}")

    hh_cols = hh[
        ["IDENTHOGAR", "ccaa", "income", "habitat", "FACTORHOGAR", "ESTRATO", "INGRESOS"]
    ].rename(columns={"ccaa": "ccaa_hogar"})
    a = a.merge(hh_cols, on="IDENTHOGAR", how="left", validate="one_to_one")
    if a["ccaa_hogar"].isna().any():
        raise ValueError(f"Adultos sin hogar enlazado en {wave}")

    a["wave"] = wave
    a["sex"] = a["SEXOa"].astype(str).map(SEX_FROM_CODE)
    a["age"] = pd.to_numeric(a["EDADa"], errors="coerce")
    a["age5"] = pd.cut(a["age"], bins=AGE_BINS, labels=AGE_LABELS, right=True)
    a["ccaa"] = a["CCAA"].astype(str).str.zfill(2)
    a["class"] = a["CLASE_PR"].astype(str).map(CLASS_FROM_CODE)
    a["weight"] = pd.to_numeric(a["FACTORADULTO"], errors="coerce")
    a["ccaa_name"] = a["ccaa"].map({k: v["name"] for k, v in CCAA.items()})
    return a


def load_children(wave: str) -> pd.DataFrame:
    """Menores de 0–14 años: solo se usa para reconciliar la cifra oficial de
    salud percibida de «toda la población» (el INE la publica con menores)."""
    m = read_raw(wave, "menor").copy()
    m["wave"] = wave
    m["weight"] = pd.to_numeric(m["FACTORMENOR"], errors="coerce")
    return m


@lru_cache(maxsize=1)
def load_renta_ccaa() -> pd.DataFrame:
    """Renta neta media por persona y año (ECV 2025) por comunidad autónoma."""
    path = RAW_ECV / "renta_ccaa_ecv2025.json"
    with open(path, encoding="utf-8") as fh:
        blob = json.load(fh)
    rows = []
    for r in blob["valores"]:
        code = CCAA_ECV_NAME.get(r["territorio_ine"])
        if code is None:  # Total Nacional u otro territorio no desagregable
            continue
        rows.append(
            {
                "ccaa": code,
                "renta_media_persona": float(r["renta_neta_media_persona_eur"]),
                "renta_anio": int(r["anyo"]),
            }
        )
    df = pd.DataFrame(rows)
    if len(df) != 19:
        raise ValueError(f"Se esperaban 19 territorios con renta y hay {len(df)}")
    return df


def weighted_share(num: pd.Series, valid: pd.Series, weight: pd.Series) -> tuple[float, int]:
    """Porcentaje ponderado (0–100) y número de casos válidos."""
    m = valid.fillna(False).astype(bool) & num.notna() & weight.notna() & (weight > 0)
    if not m.any():
        return float("nan"), 0
    return float(100.0 * np.average(num[m].astype(float), weights=weight[m])), int(m.sum())


def weighted_mean(x: pd.Series, weight: pd.Series) -> tuple[float, int]:
    m = x.notna() & weight.notna() & (weight > 0)
    if not m.any():
        return float("nan"), 0
    return float(np.average(x[m].astype(float), weights=weight[m])), int(m.sum())


if __name__ == "__main__":
    for w in WAVES:
        a = load_adult(w)
        print(
            w,
            "adultos:",
            len(a),
            "| peso total:",
            round(a["weight"].sum()),
            "| clase válida:",
            a["class"].notna().sum(),
            "| ingresos válidos:",
            a["income"].notna().sum(),
            "| ccaa:",
            a["ccaa"].nunique(),
        )
