"""Pruebas de integración sobre los agregados publicados.

No recalculan desde los microdatos (eso lo hace `src/validate.py`): comprueban
que los archivos que consume la web y las tablas de `data/processed/` son
coherentes entre sí y con las cifras oficiales de referencia.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from config import CCAA_ORDER, INDICATORS, INE_REFERENCE, PROCESSED  # noqa: E402

STORY = json.loads((PROCESSED / "story_data.json").read_text(encoding="utf-8"))
NAC = pd.read_csv(PROCESSED / "nacional.csv", dtype={"wave": str})
REC = pd.read_csv(PROCESSED / "reconciliacion.csv", dtype={"wave": str})


@pytest.mark.parametrize("wave", ["2023", "2025"])
def test_national_all_sexes_and_indicators(wave):
    row = NAC[(NAC["wave"] == wave) & (NAC["sex"] == "all")].iloc[0]
    for k, meta in INDICATORS.items():
        if wave not in meta["waves"]:
            assert pd.isna(row[k]), f"{k} no debería existir en {wave}"
            continue
        val = row[k]
        assert pd.notna(val)
        if meta["unit"] == "pct":
            assert 0 <= val <= 100
    assert row["good_health"] < 80


def test_known_national_values():
    def v(wave, key, sex="all"):
        return float(NAC[(NAC["wave"] == wave) & (NAC["sex"] == sex)][key].iloc[0])

    assert v("2023", "good_health") == pytest.approx(70.92, abs=0.05)
    assert v("2025", "good_health") == pytest.approx(65.11, abs=0.05)
    assert v("2025", "good_health", "men") == pytest.approx(71.10, abs=0.05)
    assert v("2025", "good_health", "women") == pytest.approx(59.41, abs=0.05)
    assert v("2025", "depression") == pytest.approx(16.24, abs=0.05)
    assert v("2025", "waiting") == pytest.approx(34.78, abs=0.05)
    assert v("2025", "caregiver") == pytest.approx(13.83, abs=0.05)
    assert v("2025", "limited") == pytest.approx(21.16, abs=0.05)


def test_reconciliation_against_ine():
    for wave, ref in INE_REFERENCE.items():
        r = REC[REC["wave"] == wave].set_index("metric")["microdatos"]
        assert r["Enfermedad crónica · 15+"] == pytest.approx(ref["chronic"], abs=0.06)
        assert r["Cuadro depresivo activo · 15+"] == pytest.approx(ref["depression"], abs=0.06)
        assert r["Fuma a diario · 15+"] == pytest.approx(ref["daily_smoker"], abs=0.06)
        assert r["Obesidad · 18+"] == pytest.approx(ref["obesity_18"], abs=0.06)
        a = [k for k in r.index if k.startswith("Buena o muy buena salud · toda la población")][0]
        assert r[a] == pytest.approx(ref["all_ages_good_health"], abs=0.06)
        b = [k for k in r.index if k.startswith("Consumo intensivo de alcohol · 15+ (base INE")][0]
        assert r[b] == pytest.approx(ref["binge"], abs=0.06)


def test_story_matches_processed_tables():
    for wave in ("2023", "2025"):
        cls = STORY["byClass"][wave]
        csv = pd.read_csv(PROCESSED / f"por_clase_{wave}.csv")
        assert [r["class"] for r in cls] == list(csv["class"])
        for r, (_, c) in zip(cls, csv.iterrows()):
            assert r["values"]["good_health"] == pytest.approx(c["good_health"], abs=0.011)
            assert r["n"] == int(c["n"])


def test_ccaa_complete_and_renta_present():
    for wave in ("2023", "2025"):
        rows = STORY["byCcaa"][wave]
        assert sorted(r["code"] for r in rows) == sorted(CCAA_ORDER)
        for r in rows:
            assert 10_000 < r["renta"] < 25_000
            assert r["values"]["good_health"] > 0


def test_care_indicators_consistent():
    care = STORY["care"]["2025"]
    tot = [r for r in care if r["sex"] == "all" and r["class"] == "all"][0]
    assert tot["caregiver_pct"] == pytest.approx(13.83, abs=0.05)
    assert tot["care20_pct"] == pytest.approx(33.60, abs=0.05)
    women = [r for r in care if r["sex"] == "women" and r["class"] == "all"][0]
    men = [r for r in care if r["sex"] == "men" and r["class"] == "all"][0]
    share_women = women["caregivers_pop"] / (women["caregivers_pop"] + men["caregivers_pop"])
    assert share_women == pytest.approx(0.576, abs=0.01)


def test_evolution_present_for_shared_indicators():
    evo = STORY["evolution"]
    for k, meta in INDICATORS.items():
        if set(meta["waves"]) == {"2023", "2025"}:
            assert k in evo
            assert evo[k]["total"]["y2023"] is not None
            assert evo[k]["total"]["y2025"] is not None


def test_story_js_is_valid_and_equal_to_json():
    js = (ROOT / "web" / "data" / "story_data.js").read_text(encoding="utf-8")
    payload = js.split("window.STORY_DATA = ", 1)[1].rsplit(";", 1)[0]
    assert json.loads(payload) == STORY
