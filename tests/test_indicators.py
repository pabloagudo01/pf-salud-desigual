"""Pruebas unitarias de las reglas de construcción de indicadores."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from indicators import add_indicators  # noqa: E402
from load import weighted_mean, weighted_share  # noqa: E402


def frame(**cols):
    """DataFrame mínimo con las columnas que necesita `add_indicators`."""
    n = len(next(iter(cols.values())))
    base = {k: pd.Series([""] * n, dtype="object") for k in (
        "C1", "C2", "C3a", "C3a1", "C3a2", "CUADROS_DEPRESIVOS", "IMC", "Q1", "O2", "R3",
        "T1", "T3", "M1", "M2", "M3_1", "M3_2", "M3_3", "M4", "K3_14a", "K1",
    )}
    base["age"] = pd.Series([40] * n)
    base["INDICE_BIENESTAR"] = pd.Series([70.0] * n)
    base["weight"] = pd.Series([1.0] * n)
    for k, v in cols.items():
        base[k] = pd.Series(v)
    return pd.DataFrame(base)


def test_weighted_share_ignores_missing_and_zero_weights():
    num = pd.Series([1.0, 0.0, np.nan, 1.0, 1.0])
    valid = pd.Series([True, True, False, True, True])
    w = pd.Series([1.0, 1.0, 5.0, 0.0, 2.0])
    pct, n = weighted_share(num, valid, w)
    # Quedan fuera el NaN (aunque sea válido) y el peso 0: 3 casos, peso 4.
    assert n == 3
    assert pct == pytest.approx(100 * 3 / 4)


def test_weighted_mean_ignores_missing():
    x = pd.Series([10.0, 20.0, np.nan, 30.0])
    w = pd.Series([1.0, 3.0, 9.0, 1.0])
    m, n = weighted_mean(x, w)
    assert n == 3
    assert m == pytest.approx((10 + 60 + 30) / 5)


def test_limited_2025_requires_degree_and_duration():
    d = frame(
        C3a1=["1", "2", "1", "2", "3", "9", "2", "1"],
        C3a2=["1", "1", "2", "9", "", "", "2", "1"],
    )
    out = add_indicators(d, "2025")["limited"]
    assert list(out[[0, 1, 2, 4, 6, 7]]) == [1.0, 1.0, 0.0, 0.0, 0.0, 1.0]
    assert np.isnan(out.iloc[3])  # C3a1 = 2 con duración "no consta"
    assert np.isnan(out.iloc[5])  # C3a1 = 9


def test_limited_2023_uses_c3a_only():
    d = frame(C3a=["1", "2", "3", "9"])
    out = add_indicators(d, "2023")["limited"]
    assert out.iloc[0] == 1.0 and out.iloc[1] == 1.0  # grave y no grave cuentan como limitación
    assert out.iloc[2] == 0.0  # nada limitado
    assert np.isnan(out.iloc[3])  # no contesta


def test_limited_2023_both_limitation_levels_count():
    d = frame(C3a=["2", "1"])
    assert list(add_indicators(d, "2023")["limited"]) == [1.0, 1.0]


def test_binge_blank_is_zero_and_99_is_missing():
    d = frame(R3=["", "01", "06", "07", "09", "99"])
    out = add_indicators(d, "2025")["binge"]
    assert list(out[:5]) == [0.0, 1.0, 1.0, 0.0, 0.0]
    assert np.isnan(out.iloc[5])


def test_antidep_uses_k1_filter():
    d = frame(K1=["2", "2", "1", "1", "1"], K3_14a=["2", "9", "1", "2", "9"])
    out = add_indicators(d, "2025")["antidep"]
    assert list(out[:4]) == [0.0, 0.0, 1.0, 0.0]
    assert np.isnan(out.iloc[4])


def test_obesity_excludes_under_18_and_missing():
    d = frame(IMC=["4", "4", "3", "9", "4"])
    d["age"] = pd.Series([17, 18, 40, 40, 65])
    out = add_indicators(d, "2025")["obesity"]
    assert np.isnan(out.iloc[0])
    assert out.iloc[1] == 1.0
    assert out.iloc[2] == 0.0
    assert np.isnan(out.iloc[3])
    assert out.iloc[4] == 1.0


def test_care20_threshold_differs_by_wave():
    # 2023: T3 = 3 significa "20 h o más"; 2025: 4, 5, 6 significan "20 h o más"
    d23 = frame(T1=["1", "1", "1", "2"], T3=["3", "2", "1", "3"])
    out23 = add_indicators(d23, "2023")["care20"]
    assert out23.iloc[0] == 1.0 and out23.iloc[1] == 0.0 and out23.iloc[2] == 0.0
    assert np.isnan(out23.iloc[3])

    d25 = frame(T1=["1", "1", "1", "1", "1", "2"], T3=["4", "5", "6", "3", "1", "6"])
    out25 = add_indicators(d25, "2025")["care20"]
    assert list(out25[:5]) == [1.0, 1.0, 1.0, 0.0, 0.0]
    assert np.isnan(out25.iloc[5])


def test_barriers_only_among_those_in_need():
    d = frame(M1=["1", "2", "3", "9"], M3_2=["1", "2", "3", "9"])
    out = add_indicators(d, "2025")
    assert list(out["waiting"])[:2] == [1.0, 0.0]
    assert np.isnan(out["waiting"].iloc[2]) and np.isnan(out["waiting"].iloc[3])
    assert list(out["cost_dent"])[:2] == [1.0, 0.0]
    assert np.isnan(out["cost_dent"].iloc[2]) and np.isnan(out["cost_dent"].iloc[3])


def test_unmet_mental_health_only_2025():
    d = frame(M4=["1", "2", "3", "9"])
    out25 = add_indicators(d, "2025")
    assert list(out25["unmet_mh"][:2]) == [0.0, 1.0]
    assert np.isnan(out25["unmet_mh"].iloc[2]) and np.isnan(out25["unmet_mh"].iloc[3])
    assert list(out25["mh_need"][:3]) == [1.0, 1.0, 0.0]
    assert np.isnan(out25["mh_need"].iloc[3])

    out23 = add_indicators(frame(M4=["1", "2"]), "2023")
    assert out23["unmet_mh"].isna().all()
    assert out23["mh_need"].isna().all()


def test_bad_health_and_wellbeing_range():
    d = frame(C1=["1", "3", "4", "5", "9"])
    d["INDICE_BIENESTAR"] = pd.Series([80.0, 60.0, np.nan, 150.0, -3.0])
    out = add_indicators(d, "2025")
    assert list(out["bad_health"][:4]) == [0.0, 0.0, 1.0, 1.0]
    assert np.isnan(out["bad_health"].iloc[4])
    assert out["wellbeing"].iloc[0] == 80.0
    assert np.isnan(out["wellbeing"].iloc[2])
    assert np.isnan(out["wellbeing"].iloc[3]) and np.isnan(out["wellbeing"].iloc[4])
