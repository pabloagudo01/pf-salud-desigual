"""Definición operativa de los indicadores (capa de transformación).

Cada indicador se construye como una columna numérica nueva:
- 1.0 / 0.0 en porcentajes (con NaN cuando el caso no es válido o no aplica);
- valor continuo en medias (índice de bienestar).
Los valores originales no se modifican.

Decisiones documentadas:
- C3a (2023) y C3a1 + C3a2 (2025) miden la misma idea («limitación durante
  al menos 6 meses por un problema de salud»); se unifican en `limited`
  (gravemente + no gravemente limitado/a). En 2025 se exige C3a1 ∈ {1,2} y
  C3a2 = 1 (duración ≥ 6 meses). Es un indicador con cambio de cuestionario
  entre olas: se muestra, pero no se usa como titular de evolución.
- La obesidad se calcula sobre 18+ para ser comparable con la cifra oficial
  del INE (el IMC también existe para 15–17, pero el INE no lo incluye).
- T3 (horas de cuidado) es ordinal y cambia de tramos entre olas (3 tramos en
  2023; 6 en 2025). No se promedian códigos: se usa el umbral común ≥20 h.
- R3 (consumo intensivo) incluye como «no» a quienes no bebieron en los
  últimos 12 meses (blancos de la variable); el código 99 se excluye.
- M1, M2 y M3_* excluyen a quienes declaran «no he necesitado» asistencia.
- M4 y M5 solo existen en 2025.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from config import INDICATORS

YES = {"1"}
NO = {"2"}
YES_NO = {"1", "2"}
FIVE = {"1", "2", "3", "4", "5"}
LIMIT = {"1", "2", "3"}
IMC_VALID = {"1", "2", "3", "4"}
SMOKE_VALID = {"1", "2", "3", "4"}
O2_VALID = {"1", "2", "3", "4"}
R3_NONBINGE = {"", "07", "08", "09"}
R3_BINGE = {"01", "02", "03", "04", "05", "06"}
T3_HIGH = {"2023": {"3"}, "2025": {"4", "5", "6"}}
T3_VALID = {"2023": {"1", "2", "3"}, "2025": {"1", "2", "3", "4", "5", "6"}}


def _pct(num: pd.Series, valid: pd.Series) -> pd.Series:
    """Convierte una máscara booleana en 1.0/0.0/NaN según validez."""
    valid = valid.fillna(False).astype(bool)
    out = pd.Series(np.nan, index=num.index, dtype="float64")
    out.loc[valid] = num.loc[valid].astype(float)
    return out


def _in(series: pd.Series, codes) -> pd.Series:
    return series.astype("string").isin(list(codes)).fillna(False)


def add_indicators(df: pd.DataFrame, wave: str) -> pd.DataFrame:
    """Devuelve una copia del fichero de adulto con las columnas de indicadores."""
    d = df.copy()
    c1, c2 = d["C1"].astype("string"), d["C2"].astype("string")
    lim = d["C3a1"].astype("string") if wave == "2025" else d["C3a"].astype("string")
    cdp = d["CUADROS_DEPRESIVOS"].astype("string")
    imc = d["IMC"].astype("string")
    q1 = d["Q1"].astype("string")
    o2 = d["O2"].astype("string")
    r3 = d["R3"].fillna("").astype("string")
    t1 = d["T1"].astype("string")
    t3 = d["T3"].fillna("").astype("string")
    m1 = d["M1"].astype("string")
    m2 = d["M2"].astype("string")
    k314 = d["K3_14a"].astype("string")
    k1 = d["K1"].astype("string")

    # Salud general y cronicidad
    d["good_health"] = _pct(_in(c1, {"1", "2"}), _in(c1, FIVE))
    d["bad_health"] = _pct(_in(c1, {"4", "5"}), _in(c1, FIVE))
    d["chronic"] = _pct(_in(c2, YES), _in(c2, YES_NO))
    if wave == "2025":
        # En 2025 la limitación se pregunta en dos pasos: grado (C3a1) y
        # duración de al menos 6 meses (C3a2, que solo se pregunta si C3a1 = 1 o 2).
        # Para que sea comparable con C3a de 2023 hay que exigir ambas cosas.
        c3a2 = d["C3a2"].astype("string")
        lim = d["C3a1"].astype("string")
        limit_valid = _in(lim, {"1", "2", "3"}) & (~_in(lim, {"1", "2"}) | _in(c3a2, YES_NO))
        limit_num = _in(lim, {"1", "2"}) & _in(c3a2, YES)
    else:
        limit_valid = _in(lim, LIMIT)
        limit_num = _in(lim, {"1", "2"})
    d["limited"] = _pct(limit_num, limit_valid)

    # Salud mental
    d["depression"] = _pct(_in(cdp, {"1", "2"}), _in(cdp, {"1", "2", "3"}))
    d["dep_major"] = _pct(_in(cdp, {"1"}), _in(cdp, {"1", "2", "3"}))
    wb = pd.to_numeric(d["INDICE_BIENESTAR"], errors="coerce")
    d["wellbeing"] = wb.where(wb.between(0, 100))
    # K3_14a solo se pregunta si K1 = 1 (tomó medicamentos recetados en las
    # dos últimas semanas). Quien no tomó ninguno (K1 = 2) cuenta como 0;
    # K1 = 1 con K3_14a = 9 queda fuera. Así la base es toda la población 15+.
    antidep_valid = (k1 == "2") | ((k1 == "1") & _in(k314, {"1", "2"}))
    antidep_num = (k1 == "1") & _in(k314, {"1"})
    d["antidep"] = _pct(antidep_num, antidep_valid)

    # Factores de riesgo
    ob_valid = (d["age"] >= 18) & _in(imc, IMC_VALID)
    d["obesity"] = _pct(_in(imc, {"4"}), ob_valid)
    d["daily_smoker"] = _pct(_in(q1, {"1"}), _in(q1, SMOKE_VALID))
    d["inactive"] = _pct(_in(o2, {"1"}), _in(o2, O2_VALID))
    # R3: los blancos (no bebió en los últimos 12 meses) cuentan como 0;
    # el 99 (no contesta) queda fuera del denominador.
    d["binge"] = _pct(_in(r3, R3_BINGE), r3.ne("99"))

    # Cuidados informales
    d["caregiver"] = _pct(_in(t1, YES), _in(t1, YES_NO))
    care20_valid = _in(t1, YES) & t3.isin(list(T3_VALID[wave]))
    d["care20"] = _pct(t3.isin(list(T3_HIGH[wave])), care20_valid)

    # Barreras de acceso
    d["waiting"] = _pct(_in(m1, YES), _in(m1, YES_NO))
    d["transport"] = _pct(_in(m2, YES), _in(m2, YES_NO))
    for idx, name in (("1", "cost_med"), ("2", "cost_dent"), ("3", "cost_meds")):
        col = d[f"M3_{idx}"].astype("string")
        d[name] = _pct(_in(col, YES), _in(col, YES_NO))

    # Salud mental: necesidad y necesidad no cubierta (solo 2025)
    if wave == "2025" and "M4" in d.columns:
        m4 = d["M4"].astype("string")
        d["unmet_mh"] = _pct(_in(m4, {"2"}), _in(m4, YES_NO))
        d["mh_need"] = _pct(_in(m4, {"1", "2"}), _in(m4, {"1", "2", "3"}))
    else:
        d["unmet_mh"] = np.nan
        d["mh_need"] = np.nan

    return d


def check_indicator_columns(d: pd.DataFrame) -> None:
    missing = [k for k in INDICATORS if k not in d.columns]
    if missing:
        raise KeyError(f"Faltan columnas de indicadores: {missing}")


def indicator_columns_for_wave(wave: str) -> list[str]:
    return [k for k, v in INDICATORS.items() if wave in v["waves"]]
