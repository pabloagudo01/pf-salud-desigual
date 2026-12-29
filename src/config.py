"""Configuración del proyecto: rutas, etiquetas, dimensiones e indicadores.

Todo lo que define «qué se mide y cómo se etiqueta» vive aquí para que la
web, las tablas de `data/processed/` y la memoria compartan la misma fuente.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
WEB_DATA = ROOT / "web" / "data"
RAW_ESDE = RAW / "esde"
RAW_ECV = RAW / "ine_ecv"

WAVES = ("2023", "2025")
MODULES = ("adulto", "hogar", "menor")

# Fecha de corte editorial del proyecto (día de consulta/cierre).
PROJECT_DATE = "2026-12-29"

# ---------------------------------------------------------------------------
# Dimensiones
# ---------------------------------------------------------------------------
SEX_LABELS = {"all": "Todos", "men": "Hombres", "women": "Mujeres"}
SEX_FROM_CODE = {"1": "men", "2": "women"}

AGE_BINS = [14, 29, 44, 59, 74, 200]
AGE_LABELS = ["15-29", "30-44", "45-59", "60-74", "75+"]
AGE_MID = [22, 37, 52, 67, 82]

# Clase social (CLASE_PR, T_CLASE). El código 9 (no contesta) queda fuera.
CLASS_LABELS = {
    "I": "I · Directivos y profesionales universitarios",
    "II": "II · Directivos pequeños y profesionales de apoyo",
    "III": "III · Ocupaciones intermedias y autónomos",
    "IV": "IV · Supervisores y técnicos cualificados",
    "V": "V · Cualificados del sector primario y semicualificados",
    "VI": "VI · Trabajadores no cualificados",
}
CLASS_SHORT = {
    "I": "I",
    "II": "II",
    "III": "III",
    "IV": "IV",
    "V": "V",
    "VI": "VI",
}
CLASS_ORDER = ["I", "II", "III", "IV", "V", "VI"]
CLASS_FROM_CODE = {"1": "I", "2": "II", "3": "III", "4": "IV", "5": "V", "6": "VI"}

# Ingresos mensuales del hogar (INGRESOS, TINGRES). El código 99 queda fuera.
INCOME_LABELS = {
    "01": "Menos de 1.100 €",
    "02": "1.100–1.649 €",
    "03": "1.650–2.299 €",
    "04": "2.300–3.799 €",
    "05": "3.800 € o más",
}
INCOME_SHORT = {
    "01": "<1.100 €",
    "02": "1.100–1.649 €",
    "03": "1.650–2.299 €",
    "04": "2.300–3.799 €",
    "05": "≥3.800 €",
}
INCOME_ORDER = ["01", "02", "03", "04", "05"]

# Tamaño de municipio (ESTRATO, TESTRAT). Se agrupa en cuatro hábitats.
HABITAT_FROM_CODE = {
    "0": "metro",  # > 500.000 hab.
    "1": "metro",  # capital de provincia
    "2": "metro",  # 100.000–500.000 hab.
    "3": "medio",  # 50.000–100.000 hab.
    "4": "medio",  # 20.000–50.000 hab.
    "5": "pequeno",  # 10.000–20.000 hab.
    "6": "rural",  # < 10.000 hab.
}
HABITAT_ORDER = ["metro", "medio", "pequeno", "rural"]
HABITAT_LABELS = {
    "metro": "Grandes ciudades y capitales (≥100.000 hab.)",
    "medio": "Ciudades medianas (20.000–100.000 hab.)",
    "pequeno": "Municipios pequeños (10.000–20.000 hab.)",
    "rural": "Municipios rurales (<10.000 hab.)",
}
HABITAT_SHORT = {
    "metro": "≥100.000 hab.",
    "medio": "20.000–100.000",
    "pequeno": "10.000–20.000",
    "rural": "<10.000 hab.",
}

# Comunidades y ciudades autónomas (CCAA, TCCAA). `tile` = (fila, columna)
# en el mapa de fichas de la web; es una posición esquemática, no cartográfica.
CCAA = {
    "01": {"name": "Andalucía", "short": "Andalucía", "abbr": "AN", "tile": (4, 2)},
    "02": {"name": "Aragón", "short": "Aragón", "abbr": "AR", "tile": (2, 4)},
    "03": {"name": "Asturias", "short": "Asturias", "abbr": "AS", "tile": (1, 3)},
    "04": {"name": "Illes Balears", "short": "Illes Balears", "abbr": "IB", "tile": (3, 5)},
    "05": {"name": "Canarias", "short": "Canarias", "abbr": "CN", "tile": (5, 1)},
    "06": {"name": "Cantabria", "short": "Cantabria", "abbr": "CB", "tile": (1, 4)},
    "07": {"name": "Castilla y León", "short": "Castilla y León", "abbr": "CL", "tile": (2, 2)},
    "08": {"name": "Castilla-La Mancha", "short": "C-La Mancha", "abbr": "CM", "tile": (3, 3)},
    "09": {"name": "Cataluña", "short": "Cataluña", "abbr": "CT", "tile": (2, 5)},
    "10": {"name": "Comunitat Valenciana", "short": "C. Valenciana", "abbr": "VC", "tile": (3, 4)},
    "11": {"name": "Extremadura", "short": "Extremadura", "abbr": "EX", "tile": (3, 1)},
    "12": {"name": "Galicia", "short": "Galicia", "abbr": "GA", "tile": (1, 2)},
    "13": {"name": "Comunidad de Madrid", "short": "C. de Madrid", "abbr": "MD", "tile": (3, 2)},
    "14": {"name": "Región de Murcia", "short": "R. de Murcia", "abbr": "MC", "tile": (4, 3)},
    "15": {"name": "Comunidad Foral de Navarra", "short": "Navarra", "abbr": "NC", "tile": (1, 6)},
    "16": {"name": "País Vasco", "short": "País Vasco", "abbr": "PV", "tile": (1, 5)},
    "17": {"name": "La Rioja", "short": "La Rioja", "abbr": "RI", "tile": (2, 3)},
    "18": {"name": "Ceuta", "short": "Ceuta", "abbr": "CE", "tile": (5, 3)},
    "19": {"name": "Melilla", "short": "Melilla", "abbr": "ML", "tile": (5, 4)},
}
CCAA_ORDER = list(CCAA.keys())
# Nombres del Atlas/ECV del INE → código CCAA de la ESdE.
CCAA_ECV_NAME = {
    "Andalucía": "01",
    "Aragón": "02",
    "Asturias, Principado de": "03",
    "Balears, Illes": "04",
    "Canarias": "05",
    "Cantabria": "06",
    "Castilla y León": "07",
    "Castilla - La Mancha": "08",
    "Cataluña": "09",
    "Comunitat Valenciana": "10",
    "Extremadura": "11",
    "Galicia": "12",
    "Madrid, Comunidad de": "13",
    "Murcia, Región de": "14",
    "Navarra, Comunidad Foral de": "15",
    "País Vasco": "16",
    "Rioja, La": "17",
    "Ceuta": "18",
    "Melilla": "19",
}

# ---------------------------------------------------------------------------
# Indicadores
# ---------------------------------------------------------------------------
# `direction`: qué sentido de la variación es «mejor» (para colorear deltas).
#   down = menos es mejor · up = más es mejor · neutral = sin juicio
# `waves`: olas en las que existe el indicador.
INDICATORS = {
    "good_health": {
        "label": "Buena o muy buena salud percibida",
        "short": "Buena salud",
        "unit": "pct",
        "base": "Población de 15 y más años (C1 = muy bueno o bueno)",
        "note": "Valoración del estado de salud en los últimos 12 meses.",
        "direction": "up",
        "waves": ("2023", "2025"),
    },
    "bad_health": {
        "label": "Mala o muy mala salud percibida",
        "short": "Mala salud",
        "unit": "pct",
        "base": "Población de 15 y más años (C1 = malo o muy malo)",
        "note": "Valoración del estado de salud en los últimos 12 meses.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "chronic": {
        "label": "Enfermedad o problema crónico",
        "short": "Cronicidad",
        "unit": "pct",
        "base": "Población de 15 y más años (C2 = sí)",
        "note": "Enfermedad o problema de salud crónico o de larga duración.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "limited": {
        "label": "Limitación por un problema de salud",
        "short": "Limitación",
        "unit": "pct",
        "base": "Población de 15 y más años (limitación grave o no grave durante ≥6 meses)",
        "note": "Limitación durante al menos 6 meses (gravemente o no gravemente limitado/a). En 2023 es la variable C3a; en 2025, C3a1 (grado) y C3a2 (duración). Cambio de cuestionario: precaución al comparar.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "depression": {
        "label": "Cuadro depresivo activo",
        "short": "Depresión",
        "unit": "pct",
        "base": "Población de 15 y más años (CUADROS_DEPRESIVOS = mayor u otros)",
        "note": "Prevalencia de cuadros depresivos activos en las dos semanas previas.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "dep_major": {
        "label": "Cuadro depresivo mayor",
        "short": "Depresión mayor",
        "unit": "pct",
        "base": "Población de 15 y más años (CUADROS_DEPRESIVOS = mayor)",
        "note": "Cuadro depresivo mayor activo en las dos semanas previas.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "wellbeing": {
        "label": "Índice de bienestar general",
        "short": "Bienestar",
        "unit": "mean",
        "base": "Población de 15 y más años (INDICE_BIENESTAR, 0–100)",
        "note": "Media ponderada del índice de bienestar general (escala 0–100).",
        "direction": "up",
        "waves": ("2023", "2025"),
    },
    "obesity": {
        "label": "Obesidad",
        "short": "Obesidad",
        "unit": "pct",
        "base": "Población de 18 y más años (IMC = obesidad)",
        "note": "Índice de masa corporal ≥ 30 kg/m² según la variable derivada del INE.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "daily_smoker": {
        "label": "Fuma a diario",
        "short": "Tabaco diario",
        "unit": "pct",
        "base": "Población de 15 y más años (Q1 = fuma a diario)",
        "note": "Consumo de tabaco diario en la actualidad.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "inactive": {
        "label": "Sedentarismo en el tiempo libre",
        "short": "Sedentarismo",
        "unit": "pct",
        "base": "Población de 15 y más años (O2 = no hace ejercicio)",
        "note": "Tiempo libre ocupado de forma casi completamente sedentaria.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "binge": {
        "label": "Consumo intensivo de alcohol mensual",
        "short": "Alcohol intensivo",
        "unit": "pct",
        "base": "Población de 15 y más años (R3 = al menos una vez al mes)",
        "note": "5–6 o más bebidas estándar en una misma ocasión, al menos una vez al mes.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "caregiver": {
        "label": "Cuida de alguien al menos una vez por semana",
        "short": "Cuidador/a",
        "unit": "pct",
        "base": "Población de 15 y más años (T1 = sí)",
        "note": "Cuidado de personas mayores o con dolencia crónica al menos una vez por semana.",
        "direction": "neutral",
        "waves": ("2023", "2025"),
    },
    "care20": {
        "label": "Dedica 20 o más horas semanales a cuidar",
        "short": "Cuidado ≥20 h",
        "unit": "pct",
        "base": "Personas cuidadoras con horas de cuidado declaradas (T3)",
        "note": "Entre quienes cuidan al menos una vez por semana.",
        "direction": "neutral",
        "waves": ("2023", "2025"),
    },
    "antidep": {
        "label": "Antidepresivos o estimulantes (últimas 2 semanas)",
        "short": "Antidepresivos",
        "unit": "pct",
        "base": "Población de 15 y más años (K3_14a = sí; K1 = 2 cuenta como no)",
        "note": "Consumo de antidepresivos o estimulantes en las dos últimas semanas. A quienes no tomaron medicamentos recetados (K1 = 2) no se les pregunta K3_14a y cuentan como no.",
        "direction": "neutral",
        "waves": ("2023", "2025"),
    },
    "waiting": {
        "label": "Sin asistencia médica por lista de espera",
        "short": "Lista de espera",
        "unit": "pct",
        "base": "Personas que necesitaron asistencia médica (M1 = sí o no)",
        "note": "No recibió asistencia médica por listas de espera en los últimos 12 meses.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "transport": {
        "label": "Sin asistencia médica por problemas de transporte",
        "short": "Transporte",
        "unit": "pct",
        "base": "Personas que necesitaron asistencia médica (M2 = sí o no)",
        "note": "No recibió asistencia médica por problemas de transporte o distancia.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "cost_med": {
        "label": "Sin atención médica por problemas económicos",
        "short": "Coste · médica",
        "unit": "pct",
        "base": "Personas que necesitaron atención médica (M3_1 = sí o no)",
        "note": "No recibió atención médica por problemas económicos en los últimos 12 meses.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "cost_dent": {
        "label": "Sin atención dental por problemas económicos",
        "short": "Coste · dental",
        "unit": "pct",
        "base": "Personas que necesitaron atención dental (M3_2 = sí o no)",
        "note": "No recibió atención dental por problemas económicos en los últimos 12 meses.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "cost_meds": {
        "label": "Sin medicación recetada por problemas económicos",
        "short": "Coste · medicinas",
        "unit": "pct",
        "base": "Personas que necesitaron medicación recetada (M3_3 = sí o no)",
        "note": "No obtuvo algún medicamento recetado por problemas económicos en los últimos 12 meses.",
        "direction": "down",
        "waves": ("2023", "2025"),
    },
    "unmet_mh": {
        "label": "Necesitó atención de salud mental y no la recibió",
        "short": "Salud mental sin cubrir",
        "unit": "pct",
        "base": "Personas que necesitaron atención de salud mental (M4 = sí, siempre / sí, alguna vez no)",
        "note": "Al menos en una ocasión necesitó atención de salud mental y no la recibió.",
        "direction": "down",
        "waves": ("2025",),
    },
    "mh_need": {
        "label": "Necesitó atención de salud mental",
        "short": "Necesitó salud mental",
        "unit": "pct",
        "base": "Población de 15 y más años (M4 = sí lo necesitó o no lo necesitó)",
        "note": "Necesidad declarada de atención de salud mental en los últimos 12 meses.",
        "direction": "neutral",
        "waves": ("2025",),
    },
}

INDICATOR_ORDER = list(INDICATORS.keys())

# ---------------------------------------------------------------------------
# Cifras oficiales publicadas por el INE (notas de prensa) para validar.
# Todas se refieren a población de 15+ salvo la obesidad (18+) y la salud
# percibida de todos los medios edades (que incluye a los menores de 15).
# ---------------------------------------------------------------------------
INE_REFERENCE = {
    "2023": {
        "fuente": "INE, Nota de prensa ESdE 2023 (27/05/2025)",
        "url": "https://www.ine.es/dyngs/Prensa/ESdE2023.htm",
        "all_ages_good_health": 74.0,
        "chronic": 57.7,
        "depression": 14.6,
        "daily_smoker": 16.6,
        "obesity_18": 15.2,
        "binge": 7.8,
    },
    "2025": {
        "fuente": "INE, Nota de prensa ESdE 2025 (20/10/2026)",
        "url": "https://www.ine.es/dyngs/Prensa/ESdE2025.htm",
        "all_ages_good_health": 68.3,
        "chronic": 66.2,
        "depression": 16.2,
        "daily_smoker": 15.4,
        "obesity_18": 17.2,
        "binge": 10.2,
    },
}
