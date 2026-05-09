from pathlib import Path
from textwrap import dedent
import streamlit.components.v1 as components
import re
from typing import Iterable

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ------------------------------------------------------------
# Italy Life Path Atlas — Bilingual + Comparison Dashboard
# ------------------------------------------------------------

st.set_page_config(
    page_title="Italy Life Path Atlas",
    page_icon="🧭",
    layout="wide",
)


DATA_PATH = Path("italy_life_path_atlas_master_2020_2024_final_score_ready.csv")


OPPORTUNITY_SCORES = [
    "higher_education_path",
    "digital_worker_path",
    "stable_employment_path",
    "entrepreneur_path",
    "corporate_employee_path",
    "upward_mobility_potential",
]

RISK_SCORES = [
    "early_school_leaver_risk",
    "youth_unemployment_risk",
    "neet_risk",
    "poverty_exclusion_risk",
]

COMPOSITE_SCORES = [
    "opportunity_index",
    "vulnerability_index",
    "life_path_balance_index",
]

ALL_SCORES = OPPORTUNITY_SCORES + RISK_SCORES + COMPOSITE_SCORES

RADAR_SCORE_ORDER = [
    "higher_education_path",
    "digital_worker_path",
    "stable_employment_path",
    "entrepreneur_path",
    "corporate_employee_path",
    "upward_mobility_potential",
    "early_school_leaver_risk",
    "youth_unemployment_risk",
    "neet_risk",
    "poverty_exclusion_risk",
]

INDICATORS = [
    "regional_population",
    "employment_rate_total_20_64",
    "unemployment_rate_total_15_74",
    "youth_unemployment_rate_total_15_24",
    "self_employment_rate",
    "permanent_contract_share",
    "involuntary_part_time_rate",
    "tertiary_education_attainment_rate_25_34",
    "early_school_leavers_rate",
    "neet_rate",
    "low_education_attainment",
    "university_enrolment_rate",
    "registered_enterprises",
    "active_enterprises",
    "new_enterprises",
    "medium_large_firms",
    "total_firms",
    "disposable_income_per_capita",
    "poverty_or_social_exclusion_rate",
    "severe_material_deprivation",
    "gini_index",
    "internet_access_rate",
    "broadband_or_ftth_coverage",
    "stem_graduates_share",
    "new_enterprise_rate",
    "enterprise_density_per_1000",
    "medium_large_firms_share",
]


REGION_COORDS = {
    "Piemonte": (45.07, 7.69),
    "Valle d'Aosta / Vallée d'Aoste": (45.74, 7.32),
    "Valle d'Aosta": (45.74, 7.32),
    "Valle d’Aosta": (45.74, 7.32),
    "Liguria": (44.41, 8.93),
    "Lombardia": (45.46, 9.19),
    "Trentino-Alto Adige / Südtirol": (46.50, 11.35),
    "Trentino-Alto Adige": (46.50, 11.35),
    "Veneto": (45.44, 12.33),
    "Friuli-Venezia Giulia": (45.65, 13.77),
    "Friuli Venezia Giulia": (45.65, 13.77),
    "Emilia-Romagna": (44.49, 11.34),
    "Emilia Romagna": (44.49, 11.34),
    "Toscana": (43.77, 11.25),
    "Umbria": (43.11, 12.39),
    "Marche": (43.62, 13.51),
    "Lazio": (41.90, 12.50),
    "Abruzzo": (42.35, 13.40),
    "Molise": (41.56, 14.66),
    "Campania": (40.85, 14.27),
    "Puglia": (41.12, 16.87),
    "Basilicata": (40.64, 15.80),
    "Calabria": (38.91, 16.59),
    "Sicilia": (38.12, 13.36),
    "Sardegna": (39.22, 9.12),
}


# ------------------------------------------------------------
# Translation dictionaries
# ------------------------------------------------------------

TEXT = {
    "title": {
        "en": "Italy Life Path Atlas",
        "it": "Italy Life Path Atlas",
    },
    "caption": {
        "en": "A first MVP dashboard mapping structural opportunity and vulnerability across Italian regions from 2020 to 2024.",
        "it": "Una prima dashboard MVP che mappa opportunità strutturali e vulnerabilità nelle regioni italiane dal 2020 al 2024.",
    },
    "language": {"en": "Language", "it": "Lingua"},
    "controls": {"en": "Controls", "it": "Controlli"},
    "year": {"en": "Year", "it": "Anno"},
    "outcome_score": {"en": "Outcome score", "it": "Punteggio / indicatore sintetico"},
    "main_region": {"en": "Main region", "it": "Regione principale"},
    "regions_to_compare": {"en": "Regions to compare", "it": "Regioni da confrontare"},
    "score_explanation": {"en": "Score explanation", "it": "Spiegazione del punteggio"},
    "upload_csv": {
        "en": "Optional: upload another score-ready CSV",
        "it": "Opzionale: carica un altro CSV già pronto per i punteggi",
    },
    "map_view": {"en": "Map view", "it": "Mappa"},
    "ranking": {"en": "Ranking", "it": "Classifica"},
    "region_profile": {"en": "Region profile", "it": "Profilo regione"},
    "compare_regions": {"en": "Compare regions", "it": "Confronta regioni"},
    "opportunity_vs_risk": {"en": "Opportunity vs risk", "it": "Opportunità vs rischio"},
    "indicator_detail": {"en": "Indicator detail", "it": "Dettaglio indicatori"},
    "data_table": {"en": "Data table", "it": "Tabella dati"},
    "map_note": {
        "en": "This first MVP uses approximate regional centroids. For the final version, replace this with a region-boundary choropleth.",
        "it": "Questo primo MVP usa centroidi regionali approssimativi. Nella versione finale si può sostituire con una mappa coropletica basata sui confini regionali.",
    },
    "ranking_title": {"en": "Regional ranking", "it": "Classifica regionale"},
    "profile": {"en": "profile", "it": "profilo"},
    "interpretation_card": {"en": "Interpretation card", "it": "Scheda interpretativa"},
    "key_values": {"en": "Key values", "it": "Valori principali"},
    "trend": {"en": "Trend", "it": "Andamento"},
    "comparison_radar": {"en": "Comparison radar", "it": "Radar comparativo"},
    "comparison_trend": {"en": "Comparison trend", "it": "Trend comparativo"},
    "comparison_table": {"en": "Comparison table", "it": "Tabella comparativa"},
    "select_two_regions": {
        "en": "Select at least two regions to compare.",
        "it": "Seleziona almeno due regioni da confrontare.",
    },
    "matrix_caption": {
        "en": "Top-left means high opportunity and low vulnerability. Bottom-right means low opportunity and high vulnerability.",
        "it": "In alto a sinistra: alta opportunità e bassa vulnerabilità. In basso a destra: bassa opportunità e alta vulnerabilità.",
    },
    "full_filtered_data": {"en": "Full filtered data", "it": "Dati filtrati completi"},
    "download_year_csv": {"en": "Download year data as CSV", "it": "Scarica dati annuali in CSV"},
    "download_comparison_csv": {"en": "Download comparison CSV", "it": "Scarica confronto in CSV"},
    "method_note": {
        "en": "Method note: all scores are normalized within year. This dashboard maps territorial conditions, not individual destiny.",
        "it": "Nota metodologica: tutti i punteggi sono normalizzati all'interno dello stesso anno. La dashboard mappa condizioni territoriali, non destini individuali.",
    },
    "dataset_not_found": {
        "en": "Dataset not found. Place the CSV in the same folder as app.py or upload it from the sidebar.",
        "it": "Dataset non trovato. Inserisci il CSV nella stessa cartella di app.py oppure caricalo dalla barra laterale.",
    },
    "no_data": {"en": "No data found", "it": "Nessun dato trovato"},
    "rank_within_year": {"en": "Rank within year", "it": "Posizione nell'anno"},
    "opportunity_index": {"en": "Opportunity Index", "it": "Indice di opportunità"},
    "vulnerability_index": {"en": "Vulnerability Index", "it": "Indice di vulnerabilità"},
    "life_path_balance_index": {"en": "Life Path Balance", "it": "Bilancio dei percorsi di vita"},
    "digital_worker_path": {"en": "Digital Worker Path", "it": "Percorso lavoratore digitale"},
    "region": {"en": "Region", "it": "Regione"},
    "macro_area": {"en": "Macro area", "it": "Macro-area"},
}


SCORE_LABELS = {
    "higher_education_path": {
        "en": "Higher Education Path",
        "it": "Percorso istruzione superiore",
    },
    "digital_worker_path": {
        "en": "Digital Worker Path",
        "it": "Percorso lavoratore digitale",
    },
    "stable_employment_path": {
        "en": "Stable Employment Path",
        "it": "Percorso occupazione stabile",
    },
    "entrepreneur_path": {
        "en": "Entrepreneur Path",
        "it": "Percorso imprenditoriale",
    },
    "corporate_employee_path": {
        "en": "Corporate Employment Path",
        "it": "Percorso occupazione aziendale",
    },
    "early_school_leaver_risk": {
        "en": "Early School Leaving Risk",
        "it": "Rischio abbandono scolastico",
    },
    "youth_unemployment_risk": {
        "en": "Youth Unemployment Risk",
        "it": "Rischio disoccupazione giovanile",
    },
    "neet_risk": {
        "en": "NEET Risk",
        "it": "Rischio NEET",
    },
    "poverty_exclusion_risk": {
        "en": "Poverty & Exclusion Risk",
        "it": "Rischio povertà ed esclusione",
    },
    "upward_mobility_potential": {
        "en": "Upward Mobility Potential",
        "it": "Potenziale di mobilità ascendente",
    },
    "opportunity_index": {
        "en": "Opportunity Index",
        "it": "Indice di opportunità",
    },
    "vulnerability_index": {
        "en": "Vulnerability Index",
        "it": "Indice di vulnerabilità",
    },
    "life_path_balance_index": {
        "en": "Life Path Balance Index",
        "it": "Indice di bilancio dei percorsi di vita",
    },
}


INDICATOR_LABELS = {
    "regional_population": {"en": "Regional population", "it": "Popolazione regionale"},
    "employment_rate_total_20_64": {"en": "Employment rate 20–64", "it": "Tasso di occupazione 20–64"},
    "unemployment_rate_total_15_74": {"en": "Unemployment rate 15–74", "it": "Tasso di disoccupazione 15–74"},
    "youth_unemployment_rate_total_15_24": {"en": "Youth unemployment rate 15–24", "it": "Tasso di disoccupazione giovanile 15–24"},
    "self_employment_rate": {"en": "Self-employment rate", "it": "Tasso di lavoro autonomo"},
    "permanent_contract_share": {"en": "Permanent contract share", "it": "Quota contratti permanenti"},
    "involuntary_part_time_rate": {"en": "Involuntary part-time rate", "it": "Part-time involontario"},
    "tertiary_education_attainment_rate_25_34": {"en": "Tertiary education attainment 25–34", "it": "Istruzione terziaria 25–34"},
    "early_school_leavers_rate": {"en": "Early school leavers rate", "it": "Abbandono scolastico precoce"},
    "neet_rate": {"en": "NEET rate", "it": "Tasso NEET"},
    "low_education_attainment": {"en": "Low education attainment", "it": "Basso livello di istruzione"},
    "university_enrolment_rate": {"en": "University enrolment rate", "it": "Tasso di iscrizione universitaria"},
    "registered_enterprises": {"en": "Registered enterprises", "it": "Imprese registrate"},
    "active_enterprises": {"en": "Active enterprises", "it": "Imprese attive"},
    "new_enterprises": {"en": "New enterprises", "it": "Nuove imprese"},
    "medium_large_firms": {"en": "Medium-large firms", "it": "Imprese medio-grandi"},
    "total_firms": {"en": "Total firms", "it": "Totale imprese"},
    "disposable_income_per_capita": {"en": "Disposable income per capita", "it": "Reddito disponibile pro capite"},
    "poverty_or_social_exclusion_rate": {"en": "Poverty or social exclusion rate", "it": "Rischio povertà o esclusione sociale"},
    "severe_material_deprivation": {"en": "Severe material deprivation", "it": "Grave deprivazione materiale"},
    "gini_index": {"en": "Gini index", "it": "Indice di Gini"},
    "internet_access_rate": {"en": "Internet access rate", "it": "Accesso a internet"},
    "broadband_or_ftth_coverage": {"en": "Broadband / FTTH coverage", "it": "Copertura banda larga / FTTH"},
    "stem_graduates_share": {"en": "STEM graduates share", "it": "Quota laureati STEM"},
    "new_enterprise_rate": {"en": "New enterprise rate", "it": "Tasso nuove imprese"},
    "enterprise_density_per_1000": {"en": "Enterprise density per 1,000 inhabitants", "it": "Densità imprese per 1.000 abitanti"},
    "medium_large_firms_share": {"en": "Medium-large firms share", "it": "Quota imprese medio-grandi"},
}


SCORE_DESCRIPTIONS = {
    "higher_education_path": {
        "en": "Education transition strength: tertiary attainment, university enrolment, lower early leaving and lower NEET.",
        "it": "Forza della transizione educativa: istruzione terziaria, iscrizione universitaria, minore abbandono scolastico e minore NEET.",
    },
    "digital_worker_path": {
        "en": "Digital opportunity: internet access, FTTH coverage, STEM graduates, tertiary education and employment absorption.",
        "it": "Opportunità digitale: accesso a internet, copertura FTTH, laureati STEM, istruzione terziaria e capacità di assorbimento occupazionale.",
    },
    "stable_employment_path": {
        "en": "Stable work conditions: employment, permanent contracts, lower unemployment, lower involuntary part-time and income.",
        "it": "Condizioni di lavoro stabile: occupazione, contratti permanenti, minore disoccupazione, minore part-time involontario e reddito.",
    },
    "entrepreneur_path": {
        "en": "Entrepreneurial environment: new enterprise rate, enterprise density, self-employment, income and lower youth unemployment.",
        "it": "Ambiente imprenditoriale: nuove imprese, densità imprenditoriale, lavoro autonomo, reddito e minore disoccupazione giovanile.",
    },
    "corporate_employee_path": {
        "en": "Corporate employment potential: medium/large firms, employment, enterprise density, income and lower unemployment.",
        "it": "Potenziale di occupazione aziendale: imprese medio-grandi, occupazione, densità imprenditoriale, reddito e minore disoccupazione.",
    },
    "early_school_leaver_risk": {
        "en": "Risk profile combining early school leaving, NEET, poverty/exclusion and low education attainment.",
        "it": "Profilo di rischio che combina abbandono scolastico, NEET, povertà/esclusione e basso livello di istruzione.",
    },
    "youth_unemployment_risk": {
        "en": "Youth labour-market fragility: youth unemployment, NEET, low employment absorption and weak enterprise creation.",
        "it": "Fragilità del mercato del lavoro giovanile: disoccupazione giovanile, NEET, bassa capacità occupazionale e debole creazione d'impresa.",
    },
    "neet_risk": {
        "en": "Youth transition risk: NEET, youth unemployment, early leaving and poverty/exclusion.",
        "it": "Rischio nella transizione giovanile: NEET, disoccupazione giovanile, abbandono scolastico e povertà/esclusione.",
    },
    "poverty_exclusion_risk": {
        "en": "Material and distributional fragility: poverty/exclusion, severe deprivation, low income and inequality.",
        "it": "Fragilità materiale e distributiva: povertà/esclusione, grave deprivazione, basso reddito e disuguaglianza.",
    },
    "upward_mobility_potential": {
        "en": "Potential for social mobility: education, employment, low early leaving, low NEET, income and lower inequality.",
        "it": "Potenziale di mobilità sociale: istruzione, occupazione, basso abbandono, basso NEET, reddito e minore disuguaglianza.",
    },
    "opportunity_index": {
        "en": "Composite average of the main opportunity paths.",
        "it": "Media composita dei principali percorsi di opportunità.",
    },
    "vulnerability_index": {
        "en": "Composite average of the main risk scores.",
        "it": "Media composita dei principali punteggi di rischio.",
    },
    "life_path_balance_index": {
        "en": "Opportunity minus vulnerability. Higher values mean stronger structural balance.",
        "it": "Opportunità meno vulnerabilità. Valori più alti indicano un equilibrio strutturale più favorevole.",
    },
}


RADAR_LABELS = {
    "en": [
        "Higher education",
        "Digital worker",
        "Stable employment",
        "Entrepreneur",
        "Corporate employee",
        "Upward mobility",
        "Early leaving risk",
        "Youth unemployment risk",
        "NEET risk",
        "Poverty risk",
    ],
    "it": [
        "Istruzione superiore",
        "Lavoratore digitale",
        "Occupazione stabile",
        "Imprenditorialità",
        "Occupazione aziendale",
        "Mobilità ascendente",
        "Rischio abbandono",
        "Rischio disoccupazione giovani",
        "Rischio NEET",
        "Rischio povertà",
    ],
}


LABEL_TRANSLATIONS = {
    "Very low": {"en": "Very low", "it": "Molto basso"},
    "Low": {"en": "Low", "it": "Basso"},
    "Medium": {"en": "Medium", "it": "Medio"},
    "High": {"en": "High", "it": "Alto"},
    "Very high": {"en": "Very high", "it": "Molto alto"},
    "Very low risk": {"en": "Very low risk", "it": "Rischio molto basso"},
    "Low risk": {"en": "Low risk", "it": "Rischio basso"},
    "Medium risk": {"en": "Medium risk", "it": "Rischio medio"},
    "High risk": {"en": "High risk", "it": "Rischio alto"},
    "Very high risk": {"en": "Very high risk", "it": "Rischio molto alto"},
}


# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------

def t(key: str, lang: str) -> str:
    item = TEXT.get(key, {})
    return item.get(lang, item.get("en", key))


def translated_label(mapping: dict, key: str, lang: str) -> str:
    item = mapping.get(key, {})
    return item.get(lang, item.get("en", key.replace("_", " ").title()))


def pretty_name(name: str, lang: str = "en") -> str:
    if name in SCORE_LABELS:
        return translated_label(SCORE_LABELS, name, lang)
    if name in INDICATOR_LABELS:
        return translated_label(INDICATOR_LABELS, name, lang)
    return name.replace("_", " ").title()


def _base_column_name(col: str) -> str:
    """Remove pandas duplicate suffixes such as .1, .2 and normalize whitespace."""
    col = str(col).replace("\ufeff", "").strip()
    return re.sub(r"\.\d+$", "", col)


def _collapse_duplicate_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    CSV files with repeated headers are often read as column, column.1, column.2.
    This keeps the first version and fills its missing values from later duplicates.
    """
    if df.empty:
        return df.copy()

    working = df.copy()
    working.columns = [_base_column_name(c) for c in working.columns]

    first_index_by_name = {}
    keep_indices = []

    for idx, col in enumerate(working.columns):
        if col not in first_index_by_name:
            first_index_by_name[col] = idx
            keep_indices.append(idx)
            continue

        first_idx = first_index_by_name[col]
        primary = working.iloc[:, first_idx]
        duplicate = working.iloc[:, idx]
        working.iloc[:, first_idx] = primary.combine_first(duplicate)

    cleaned = working.iloc[:, keep_indices].copy()
    cleaned.columns = [working.columns[i] for i in keep_indices]
    return cleaned


def _safe_numeric(value, default: float = 0.0) -> float:
    value = pd.to_numeric(value, errors="coerce")
    if pd.isna(value):
        return default
    return float(value)


def row_value(row: pd.Series, key: str, default: float = 0.0) -> float:
    if key not in row.index:
        return default
    return _safe_numeric(row[key], default)


def unique_existing_cols(cols: Iterable[str], df: pd.DataFrame) -> list[str]:
    return list(dict.fromkeys([c for c in cols if c in df.columns]))


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = _collapse_duplicate_columns(df)

    # Common alternative column names, useful when the CSV comes from Excel exports.
    rename_candidates = {
        "region": "region_name",
        "Region": "region_name",
        "regione": "region_name",
        "Regione": "region_name",
        "anno": "year",
        "Anno": "year",
        "macroarea": "macro_area",
        "Macro area": "macro_area",
        "Macro-area": "macro_area",
    }

    df = df.rename(columns={old: new for old, new in rename_candidates.items() if old in df.columns and new not in df.columns})

    required = {"year", "region_name"}
    missing_required = required.difference(df.columns)
    if missing_required:
        st.error(
            "Missing required column(s): "
            + ", ".join(sorted(missing_required))
            + ". The dashboard needs at least 'year' and 'region_name'."
        )
        return pd.DataFrame()

    df["region_name"] = df["region_name"].astype(str).str.strip()
    df = df[df["region_name"].ne("")].copy()

    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"]).copy()
    df["year"] = df["year"].astype(int)

    numeric_candidates = unique_existing_cols(
        ALL_SCORES
        + INDICATORS
        + ["lat", "lon", "life_path_balance_rank_within_year"],
        df,
    )

    for col in numeric_candidates:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if "lat" not in df.columns:
        df["lat"] = pd.NA
    if "lon" not in df.columns:
        df["lon"] = pd.NA

    mapped_lat = df["region_name"].map(lambda x: REGION_COORDS.get(x, (pd.NA, pd.NA))[0])
    mapped_lon = df["region_name"].map(lambda x: REGION_COORDS.get(x, (pd.NA, pd.NA))[1])

    df["lat"] = df["lat"].combine_first(mapped_lat)
    df["lon"] = df["lon"].combine_first(mapped_lon)

    # Drop rows that cannot be mapped. This prevents Plotly map errors.
    df = df.dropna(subset=["lat", "lon"]).copy()

    return df


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()

    df = pd.read_csv(path)
    return clean_dataframe(df)


def translate_quality_label(label: str, lang: str) -> str:
    if not label:
        return ""
    return LABEL_TRANSLATIONS.get(label, {}).get(lang, label)


def label_for(row: pd.Series, score: str, lang: str) -> str:
    label_col = f"{score}_label"
    if label_col in row.index and pd.notna(row[label_col]):
        return translate_quality_label(str(row[label_col]), lang)
    return ""


def score_values(row: pd.Series) -> list[float]:
    return [row_value(row, score, 0.0) for score in RADAR_SCORE_ORDER]


def default_compare_regions(regions: list[str], selected_region: str) -> list[str]:
    candidates = [
        selected_region,
        "Lombardia",
        "Emilia-Romagna",
        "Campania",
        "Sicilia",
        "Calabria",
    ]

    defaults = []

    for region in candidates:
        if region in regions and region not in defaults:
            defaults.append(region)
        if len(defaults) >= 4:
            break

    return defaults


def interpretation_text(balance: float, lang: str):
    if lang == "it":
        if balance >= 20:
            return (
                "Equilibrio strutturale forte",
                "La regione combina opportunità relativamente alte con vulnerabilità contenuta.",
            )
        if balance >= 0:
            return (
                "Equilibrio moderatamente positivo",
                "La regione mostra più opportunità che vulnerabilità, anche se restano visibili alcune aree deboli.",
            )
        if balance >= -20:
            return (
                "Equilibrio fragile",
                "La regione mostra una pressione di vulnerabilità significativa rispetto alla sua base di opportunità.",
            )
        return (
            "Alta vulnerabilità strutturale",
            "La regione mostra un divario forte tra condizioni di opportunità e fattori di vulnerabilità.",
        )

    if balance >= 20:
        return (
            "Strong structural balance",
            "The region combines relatively high opportunity with limited vulnerability.",
        )
    if balance >= 0:
        return (
            "Moderate positive balance",
            "The region shows more opportunity than vulnerability, but some weak areas remain visible.",
        )
    if balance >= -20:
        return (
            "Fragile balance",
            "The region shows meaningful vulnerability pressure compared with its opportunity base.",
        )
    return (
        "High structural vulnerability",
        "The region shows a strong gap between opportunity conditions and vulnerability factors.",
    )


def load_css(file_path: str = "styles.css"):
    css_path = Path(file_path)

    if css_path.exists():
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True,
            )


# ------------------------------------------------------------
# Chart functions
# ------------------------------------------------------------

def make_radar(region_row: pd.Series, lang: str) -> go.Figure:
    categories = RADAR_LABELS[lang]
    values = score_values(region_row)

    fig = go.Figure()

    fig.add_trace(
        go.Scatterpolar(
            r=values + [values[0]],
            theta=categories + [categories[0]],
            fill="toself",
            name=str(region_row["region_name"]),
        )
    )

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False,
        margin=dict(l=30, r=30, t=30, b=30),
        height=520,
    )

    return fig


def make_comparison_radar(df_year: pd.DataFrame, regions_to_compare: list[str], lang: str) -> go.Figure:
    categories = RADAR_LABELS[lang]
    fig = go.Figure()

    for region in regions_to_compare:
        region_df = df_year[df_year["region_name"] == region]

        if region_df.empty:
            continue

        row = region_df.iloc[0]
        values = score_values(row)

        fig.add_trace(
            go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill=None,
                name=region,
            )
        )

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        margin=dict(l=30, r=30, t=40, b=30),
        height=560,
    )

    return fig


def make_map(df_year: pd.DataFrame, selected_score: str, lang: str) -> go.Figure:
    map_df = df_year.copy()
    map_df["map_size"] = pd.to_numeric(map_df[selected_score], errors="coerce").fillna(1).clip(lower=1)

    fig = px.scatter_geo(
        map_df,
        lat="lat",
        lon="lon",
        color=selected_score,
        size="map_size",
        hover_name="region_name",
        hover_data={
            selected_score: ":.1f",
            "opportunity_index": ":.1f" if "opportunity_index" in map_df.columns else False,
            "vulnerability_index": ":.1f" if "vulnerability_index" in map_df.columns else False,
            "life_path_balance_index": ":.1f" if "life_path_balance_index" in map_df.columns else False,
            "map_size": False,
            "lat": False,
            "lon": False,
        },
        scope="europe",
        size_max=24,
    )

    fig.update_geos(
        visible=True,
        showcountries=True,
        countrycolor="LightGray",
        showland=True,
        landcolor="rgb(245, 245, 245)",
        lataxis_range=[35, 48],
        lonaxis_range=[5, 20],
    )

    fig.update_layout(
        height=580,
        margin=dict(l=0, r=0, t=20, b=0),
        coloraxis_colorbar=dict(title=pretty_name(selected_score, lang)),
    )

    return fig


def make_ranking(df_year: pd.DataFrame, selected_score: str, lang: str) -> go.Figure:
    ranking = df_year.sort_values(by=selected_score, ascending=True)

    hover_data = {
        selected_score: ":.1f",
        "macro_area": True if "macro_area" in ranking.columns else False,
    }

    for col in ["opportunity_index", "vulnerability_index"]:
        if col in ranking.columns:
            hover_data[col] = ":.1f"

    fig = px.bar(
        ranking,
        x=selected_score,
        y="region_name",
        orientation="h",
        hover_data=hover_data,
    )

    fig.update_layout(
        height=650,
        margin=dict(l=10, r=20, t=20, b=20),
        xaxis_title=pretty_name(selected_score, lang),
        yaxis_title="",
    )

    return fig


def make_matrix(df_year: pd.DataFrame, lang: str) -> go.Figure:
    matrix_df = df_year.copy()

    if "regional_population" not in matrix_df.columns:
        matrix_df["regional_population"] = 1

    fig = px.scatter(
        matrix_df,
        x="vulnerability_index",
        y="opportunity_index",
        size="regional_population",
        hover_name="region_name",
        hover_data={
            "life_path_balance_index": ":.1f",
            "macro_area": True if "macro_area" in matrix_df.columns else False,
            "regional_population": ":,.0f",
        },
        text="region_name",
    )

    avg_opp = matrix_df["opportunity_index"].mean()
    avg_vul = matrix_df["vulnerability_index"].mean()

    fig.add_vline(x=avg_vul, line_dash="dash")
    fig.add_hline(y=avg_opp, line_dash="dash")

    fig.update_traces(textposition="top center")

    fig.update_layout(
        height=650,
        margin=dict(l=10, r=20, t=20, b=20),
        xaxis_title=pretty_name("vulnerability_index", lang),
        yaxis_title=pretty_name("opportunity_index", lang),
    )

    return fig


def make_trend(df: pd.DataFrame, region: str, selected_score: str, lang: str) -> go.Figure:
    region_df = df[df["region_name"] == region].sort_values("year")

    fig = px.line(
        region_df,
        x="year",
        y=selected_score,
        markers=True,
        hover_data={selected_score: ":.1f"},
    )

    fig.update_layout(
        height=360,
        margin=dict(l=10, r=20, t=20, b=20),
        xaxis_title=t("year", lang),
        yaxis_title=pretty_name(selected_score, lang),
    )

    return fig


def make_comparison_trend(
    df: pd.DataFrame,
    regions_to_compare: list[str],
    selected_score: str,
    lang: str,
) -> go.Figure:
    compare_df = df[df["region_name"].isin(regions_to_compare)].sort_values(
        ["region_name", "year"]
    )

    fig = px.line(
        compare_df,
        x="year",
        y=selected_score,
        color="region_name",
        markers=True,
        hover_data={selected_score: ":.1f"},
    )

    fig.update_layout(
        height=450,
        margin=dict(l=10, r=20, t=20, b=20),
        xaxis_title=t("year", lang),
        yaxis_title=pretty_name(selected_score, lang),
        legend_title=t("region", lang),
    )

    return fig


def make_indicator_table(region_row: pd.Series, lang: str) -> pd.DataFrame:
    rows = []

    for col in INDICATORS:
        if col in region_row.index:
            rows.append(
                {
                    "indicator": col,
                    "label": pretty_name(col, lang),
                    "value": region_row[col],
                }
            )

    return pd.DataFrame(rows)


def make_comparison_table(
    df_year: pd.DataFrame,
    regions_to_compare: list[str],
    lang: str,
) -> pd.DataFrame:
    cols = [
        "region_name",
        "macro_area",
        "opportunity_index",
        "vulnerability_index",
        "life_path_balance_index",
        "higher_education_path",
        "digital_worker_path",
        "stable_employment_path",
        "entrepreneur_path",
        "corporate_employee_path",
        "early_school_leaver_risk",
        "youth_unemployment_risk",
        "neet_risk",
        "poverty_exclusion_risk",
        "upward_mobility_potential",
    ]

    cols = unique_existing_cols(cols, df_year)

    out = df_year[df_year["region_name"].isin(regions_to_compare)][cols].copy()

    if "life_path_balance_index" in out.columns:
        out = out.sort_values("life_path_balance_index", ascending=False)

    rename_map = {
        "region_name": t("region", lang),
        "macro_area": t("macro_area", lang),
    }

    for col in cols:
        if col in SCORE_LABELS:
            rename_map[col] = pretty_name(col, lang)

    return out.rename(columns=rename_map)


def show_score_cards(row: pd.Series, lang: str):
    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        t("opportunity_index", lang),
        f"{row_value(row, 'opportunity_index'):.1f}",
        label_for(row, "opportunity_index", lang),
    )

    c2.metric(
        t("vulnerability_index", lang),
        f"{row_value(row, 'vulnerability_index'):.1f}",
        label_for(row, "vulnerability_index", lang),
    )

    c3.metric(
        t("life_path_balance_index", lang),
        f"{row_value(row, 'life_path_balance_index'):.1f}",
        label_for(row, "life_path_balance_index", lang),
    )

    c4.metric(
        t("digital_worker_path", lang),
        f"{row_value(row, 'digital_worker_path'):.1f}",
        label_for(row, "digital_worker_path", lang),
    )


# ------------------------------------------------------------
# Critical interpretation functions
# ------------------------------------------------------------

def _avg(values):
    clean = [_safe_numeric(v) for v in values if pd.notna(v)]
    return sum(clean) / len(clean) if clean else 0.0


def _clamp(value, low=0, high=100):
    return max(low, min(high, value))


def critical_lens_scores(row: pd.Series) -> dict:
    """
    These are interpretive lenses, not official model scores.
    They translate the existing opportunity/risk scores into civic questions:
    democracy, sustainability, freedom, and policy urgency.
    """

    democracy_pressure = _avg(
        [
            row_value(row, "poverty_exclusion_risk"),
            row_value(row, "neet_risk"),
            row_value(row, "youth_unemployment_risk"),
            row_value(row, "early_school_leaver_risk"),
            100 - row_value(row, "upward_mobility_potential"),
        ]
    )

    sustainability_pressure = _avg(
        [
            row_value(row, "poverty_exclusion_risk"),
            row_value(row, "neet_risk"),
            row_value(row, "youth_unemployment_risk"),
            100 - row_value(row, "stable_employment_path"),
            100 - row_value(row, "entrepreneur_path"),
        ]
    )

    freedom_constraint = _avg(
        [
            row_value(row, "poverty_exclusion_risk"),
            row_value(row, "neet_risk"),
            row_value(row, "youth_unemployment_risk"),
            100 - row_value(row, "higher_education_path"),
            100 - row_value(row, "digital_worker_path"),
            100 - row_value(row, "upward_mobility_potential"),
        ]
    )

    balance_pressure = _clamp(50 - row_value(row, "life_path_balance_index"))

    policy_urgency = _avg(
        [
            row_value(row, "vulnerability_index"),
            100 - row_value(row, "opportunity_index"),
            balance_pressure,
        ]
    )

    return {
        "democracy_pressure": democracy_pressure,
        "sustainability_pressure": sustainability_pressure,
        "freedom_constraint": freedom_constraint,
        "policy_urgency": policy_urgency,
    }


def lens_level(value: float, lang: str) -> str:
    if lang == "it":
        if value >= 75:
            return "Molto alta"
        if value >= 60:
            return "Alta"
        if value >= 40:
            return "Media"
        if value >= 25:
            return "Bassa"
        return "Molto bassa"

    if value >= 75:
        return "Very high"
    if value >= 60:
        return "High"
    if value >= 40:
        return "Medium"
    if value >= 25:
        return "Low"
    return "Very low"


def build_policy_priorities(row: pd.Series, lang: str) -> pd.DataFrame:
    if lang == "it":
        priority_defs = [
            {
                "area": "Transizione giovani",
                "urgency": _avg(
                    [
                        row_value(row, "neet_risk"),
                        row_value(row, "youth_unemployment_risk"),
                        row_value(row, "early_school_leaver_risk"),
                    ]
                ),
                "direction": "Rafforzare orientamento, formazione professionalizzante, transizione scuola-lavoro e primo accesso al lavoro.",
            },
            {
                "area": "Povertà ed esclusione",
                "urgency": row_value(row, "poverty_exclusion_risk"),
                "direction": "Integrare misure di reddito, servizi territoriali, accesso digitale e percorsi di inclusione attiva.",
            },
            {
                "area": "Libertà sostanziale",
                "urgency": _avg(
                    [
                        row_value(row, "poverty_exclusion_risk"),
                        100 - row_value(row, "upward_mobility_potential"),
                        100 - row_value(row, "higher_education_path"),
                    ]
                ),
                "direction": "Aumentare le possibilità reali di scelta: istruzione, reddito, mobilità sociale e accesso alle opportunità.",
            },
            {
                "area": "Lavoro stabile",
                "urgency": 100 - row_value(row, "stable_employment_path"),
                "direction": "Ridurre precarietà, disoccupazione e part-time involontario; aumentare qualità e continuità del lavoro.",
            },
            {
                "area": "Capacità digitale",
                "urgency": 100 - row_value(row, "digital_worker_path"),
                "direction": "Migliorare competenze STEM, accesso a internet, infrastruttura FTTH e assorbimento occupazionale digitale.",
            },
            {
                "area": "Sistema produttivo",
                "urgency": _avg(
                    [
                        100 - row_value(row, "entrepreneur_path"),
                        100 - row_value(row, "corporate_employee_path"),
                    ]
                ),
                "direction": "Sostenere nuove imprese, crescita dimensionale, filiere locali e connessione tra competenze e imprese.",
            },
        ]

        columns = {
            "area": "Area di policy",
            "urgency": "Urgenza 0–100",
            "level": "Livello",
            "direction": "Direzione di intervento",
        }

    else:
        priority_defs = [
            {
                "area": "Youth transition",
                "urgency": _avg(
                    [
                        row_value(row, "neet_risk"),
                        row_value(row, "youth_unemployment_risk"),
                        row_value(row, "early_school_leaver_risk"),
                    ]
                ),
                "direction": "Strengthen guidance, vocational training, school-to-work transition and first job access.",
            },
            {
                "area": "Poverty and exclusion",
                "urgency": row_value(row, "poverty_exclusion_risk"),
                "direction": "Integrate income support, local services, digital access and active inclusion pathways.",
            },
            {
                "area": "Substantive freedom",
                "urgency": _avg(
                    [
                        row_value(row, "poverty_exclusion_risk"),
                        100 - row_value(row, "upward_mobility_potential"),
                        100 - row_value(row, "higher_education_path"),
                    ]
                ),
                "direction": "Increase real choice: education, income, social mobility and access to opportunity.",
            },
            {
                "area": "Stable employment",
                "urgency": 100 - row_value(row, "stable_employment_path"),
                "direction": "Reduce precarity, unemployment and involuntary part-time; increase work quality and continuity.",
            },
            {
                "area": "Digital capability",
                "urgency": 100 - row_value(row, "digital_worker_path"),
                "direction": "Improve STEM skills, internet access, FTTH infrastructure and digital employment absorption.",
            },
            {
                "area": "Productive system",
                "urgency": _avg(
                    [
                        100 - row_value(row, "entrepreneur_path"),
                        100 - row_value(row, "corporate_employee_path"),
                    ]
                ),
                "direction": "Support new firms, firm growth, local supply chains and links between skills and enterprises.",
            },
        ]

        columns = {
            "area": "Policy area",
            "urgency": "Urgency 0–100",
            "level": "Level",
            "direction": "Policy direction",
        }

    rows = []

    for item in priority_defs:
        urgency = round(item["urgency"], 1)
        rows.append(
            {
                columns["area"]: item["area"],
                columns["urgency"]: urgency,
                columns["level"]: lens_level(urgency, lang),
                columns["direction"]: item["direction"],
            }
        )

    return pd.DataFrame(rows).sort_values(columns["urgency"], ascending=False)


def build_lens_comparison_table(
    df_year: pd.DataFrame,
    regions_to_compare: list[str],
    lang: str,
) -> pd.DataFrame:
    rows = []

    for region in regions_to_compare:
        region_df = df_year[df_year["region_name"] == region]

        if region_df.empty:
            continue

        row = region_df.iloc[0]
        lens = critical_lens_scores(row)

        if lang == "it":
            rows.append(
                {
                    "Regione": region,
                    "Pressione democratica": round(lens["democracy_pressure"], 1),
                    "Pressione sulla sostenibilità sociale": round(lens["sustainability_pressure"], 1),
                    "Vincolo alla libertà sostanziale": round(lens["freedom_constraint"], 1),
                    "Urgenza di policy": round(lens["policy_urgency"], 1),
                    "Bilancio percorsi di vita": round(row_value(row, "life_path_balance_index"), 1),
                }
            )
        else:
            rows.append(
                {
                    "Region": region,
                    "Democratic pressure": round(lens["democracy_pressure"], 1),
                    "Social sustainability pressure": round(lens["sustainability_pressure"], 1),
                    "Substantive freedom constraint": round(lens["freedom_constraint"], 1),
                    "Policy urgency": round(lens["policy_urgency"], 1),
                    "Life path balance": round(row_value(row, "life_path_balance_index"), 1),
                }
            )

    return pd.DataFrame(rows)


def render_critical_interpretation(
    row: pd.Series,
    df_year: pd.DataFrame,
    selected_region: str,
    selected_year: int,
    comparison_regions: list[str],
    lang: str,
):
    lens = critical_lens_scores(row)

    if lang == "it":
        title = f"Interpretazione critica — {selected_region}, {selected_year}"
        intro = (
            "Questa pagina traduce gli indicatori territoriali in una lettura critica. "
            "Non misura opinioni politiche o comportamenti individuali: interpreta come le condizioni strutturali "
            "possono facilitare o limitare partecipazione democratica, sostenibilità sociale, libertà reale e priorità di policy."
        )

        democracy_title = "1. Democrazia"
        sustainability_title = "2. Sostenibilità"
        freedom_title = "3. Libertà"
        policy_title = "4. Priorità di policy"

        democracy_text = (
            "Una democrazia locale non dipende solo dal diritto formale di partecipare, ma anche dalla capacità reale "
            "delle persone di avere istruzione, reddito, tempo, fiducia e prospettive. Quando NEET, povertà, abbandono "
            "scolastico e disoccupazione giovanile sono alti, la partecipazione rischia di diventare socialmente diseguale."
        )

        sustainability_text = (
            "Con i dati attuali possiamo leggere soprattutto la sostenibilità sociale ed economica, non ancora quella ecologica. "
            "Una regione è socialmente sostenibile se riesce a trattenere giovani, competenze, lavoro stabile, imprese e reddito "
            "senza produrre esclusione strutturale."
        )

        freedom_text = (
            "Qui la libertà viene letta come libertà sostanziale: non solo essere formalmente liberi di scegliere, ma avere "
            "le condizioni concrete per farlo. Povertà, bassa mobilità, debole istruzione, divario digitale e fragilità giovanile "
            "riducono lo spazio reale delle possibilità."
        )

        policy_intro = (
            "Le priorità sotto non sono raccomandazioni politiche definitive: sono segnali operativi prodotti dalla struttura "
            "dei dati. Indicano dove un intervento pubblico potrebbe avere maggiore urgenza."
        )

        limitation = (
            "Limite metodologico: questa pagina interpreta dati socio-economici, educativi, digitali e produttivi. "
            "Per una vera lettura della sostenibilità ambientale serviranno indicatori aggiuntivi su energia, suolo, acqua, "
            "trasporti, emissioni, biodiversità e rischio climatico."
        )

        metric_labels = {
            "democracy_pressure": "Pressione democratica",
            "sustainability_pressure": "Pressione sulla sostenibilità sociale",
            "freedom_constraint": "Vincolo alla libertà sostanziale",
            "policy_urgency": "Urgenza di policy",
        }

    else:
        title = f"Critical interpretation — {selected_region}, {selected_year}"
        intro = (
            "This page translates territorial indicators into a critical reading. "
            "It does not measure political opinions or individual behaviour: it interprets how structural conditions "
            "may support or limit democratic participation, social sustainability, real freedom and policy priorities."
        )

        democracy_title = "1. Democracy"
        sustainability_title = "2. Sustainability"
        freedom_title = "3. Freedom"
        policy_title = "4. Policy priorities"

        democracy_text = (
            "Local democracy does not depend only on the formal right to participate, but also on people’s real capacity "
            "to access education, income, time, trust and future prospects. When NEET, poverty, early school leaving and "
            "youth unemployment are high, participation risks becoming socially unequal."
        )

        sustainability_text = (
            "With the current data, we can mainly read social and economic sustainability, not ecological sustainability yet. "
            "A region is socially sustainable if it can retain young people, skills, stable work, firms and income without "
            "producing structural exclusion."
        )

        freedom_text = (
            "Here freedom is read as substantive freedom: not only being formally free to choose, but having the concrete "
            "conditions to do so. Poverty, weak mobility, low education, digital gaps and youth fragility reduce the real "
            "space of possibility."
        )

        policy_intro = (
            "The priorities below are not definitive political recommendations: they are operational signals produced from "
            "the data structure. They indicate where public intervention may be most urgent."
        )

        limitation = (
            "Methodological limit: this page interprets socio-economic, educational, digital and productive indicators. "
            "A true environmental sustainability reading will require additional indicators on energy, land use, water, "
            "transport, emissions, biodiversity and climate risk."
        )

        metric_labels = {
            "democracy_pressure": "Democratic pressure",
            "sustainability_pressure": "Social sustainability pressure",
            "freedom_constraint": "Substantive freedom constraint",
            "policy_urgency": "Policy urgency",
        }

    st.subheader(title)
    st.write(intro)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        metric_labels["democracy_pressure"],
        f"{lens['democracy_pressure']:.1f}",
        lens_level(lens["democracy_pressure"], lang),
    )

    c2.metric(
        metric_labels["sustainability_pressure"],
        f"{lens['sustainability_pressure']:.1f}",
        lens_level(lens["sustainability_pressure"], lang),
    )

    c3.metric(
        metric_labels["freedom_constraint"],
        f"{lens['freedom_constraint']:.1f}",
        lens_level(lens["freedom_constraint"], lang),
    )

    c4.metric(
        metric_labels["policy_urgency"],
        f"{lens['policy_urgency']:.1f}",
        lens_level(lens["policy_urgency"], lang),
    )

    st.info(limitation)

    st.markdown(f"### {democracy_title}")
    st.write(democracy_text)

    st.markdown(f"### {sustainability_title}")
    st.write(sustainability_text)

    st.markdown(f"### {freedom_title}")
    st.write(freedom_text)

    st.markdown(f"### {policy_title}")
    st.write(policy_intro)

    priority_df = build_policy_priorities(row, lang)
    st.dataframe(priority_df, use_container_width=True, hide_index=True)

    st.markdown("### " + ("Confronto critico tra regioni" if lang == "it" else "Critical comparison across regions"))

    comparison_df = build_lens_comparison_table(
        df_year=df_year,
        regions_to_compare=comparison_regions,
        lang=lang,
    )

    st.dataframe(comparison_df, use_container_width=True, hide_index=True)


# ------------------------------------------------------------
# Project / collaboration page
# ------------------------------------------------------------

def render_project_page(lang: str):
    if lang == "it":
        hero_kicker = "Progetto civico · dati territoriali · Italia"
        hero_subtitle = """
        Un atlante civico per leggere come le condizioni territoriali
        aprono o limitano i percorsi di vita nelle regioni italiane.
        """

        content_html = """
        <div class="project-content-grid">

            <div class="project-card project-card--wide">
                <div class="project-card-kicker">Origine del progetto</div>
                <h2>Perché esiste questo progetto</h2>
                <p>
                    <strong>Italy Life Path Atlas</strong> nasce per mostrare, in modo leggibile,
                    come i territori italiani producono opportunità o vulnerabilità.
                </p>
                <p>
                    Il progetto non vuole prevedere il destino delle singole persone.
                    Non dice cosa diventerà un individuo. Prova invece a osservare
                    le condizioni strutturali che rendono alcuni percorsi più accessibili
                    e altri più difficili.
                </p>
                <div class="project-question">
                    Quanto una regione aiuta davvero una persona a studiare, lavorare,
                    muoversi, scegliere e costruire futuro?
                </div>
            </div>

            <div class="project-card project-card--green">
                <div class="project-card-kicker">Indicatori</div>
                <h2>Cosa misura</h2>
                <p>La dashboard integra indicatori regionali su:</p>
                <ul>
                    <li>popolazione, istruzione e transizione giovanile</li>
                    <li>lavoro, disoccupazione e stabilità occupazionale</li>
                    <li>rischio NEET, povertà ed esclusione sociale</li>
                    <li>reddito, disuguaglianza e mobilità sociale</li>
                    <li>struttura imprenditoriale e accesso digitale</li>
                </ul>
                <p class="project-highlight">
                    Da questi dati vengono costruiti indici sintetici come indice di opportunità,
                    indice di vulnerabilità e bilancio dei percorsi di vita.
                </p>
            </div>

            <div class="project-card project-card--blue">
                <div class="project-card-kicker">Lettura civica</div>
                <h2>Perché è anche una questione democratica</h2>
                <p>
                    La democrazia non è fatta solo di voto, istituzioni e procedure.
                    Diventa più fragile quando molte persone non hanno accesso reale
                    a istruzione, lavoro, reddito, mobilità, competenze digitali
                    e fiducia nel futuro.
                </p>
                <p>
                    Se alcuni territori accumulano vulnerabilità, la partecipazione rischia
                    di diventare diseguale: alcuni cittadini possono scegliere, progettare e incidere;
                    altri restano bloccati nella sopravvivenza.
                </p>
            </div>

            <div class="project-card project-card--gold">
                <div class="project-card-kicker">Interpretazione</div>
                <h2>Sostenibilità, libertà e policy</h2>
                <p>
                    In questa prima versione, la sostenibilità viene letta soprattutto come
                    <strong>sostenibilità sociale ed economica</strong>.
                </p>
                <p>
                    La libertà viene letta come <strong>libertà sostanziale</strong>:
                    non solo essere formalmente liberi di scegliere, ma avere davvero
                    le condizioni per farlo.
                </p>
                <p>
                    Le policy, quindi, non vengono trattate come slogan, ma come risposte possibili
                    a vincoli misurabili.
                </p>
            </div>

            <div class="project-card project-card--red">
                <div class="project-card-kicker">Collaborazione</div>
                <h2>Come puoi contribuire</h2>
                <ul>
                    <li>condividendo la dashboard con persone interessate a dati, territori, policy o sviluppo locale</li>
                    <li>segnalando errori, limiti o indicatori mancanti</li>
                    <li>proponendo nuove fonti dati</li>
                    <li>aiutando a migliorare visualizzazioni, testi e interpretazioni</li>
                    <li>collaborando su analisi territoriali specifiche</li>
                    <li>portando il progetto in università, comuni, associazioni, fondazioni o gruppi di ricerca</li>
                </ul>
            </div>

            <div class="project-cta">
                <strong>
                    Se pensi che questo progetto possa essere utile, condividilo o contattami per collaborare.
                </strong>
            </div>

            <div class="project-ps">
                <h3>Post scriptum</h3>
                <p>
                    L'autore del progetto, al momento, non ha un lavoro.
                </p>
                <p>
                    Questo atlante è anche un modo per trasformare competenze, ricerca e visione civica
                    in qualcosa di utile, concreto e condivisibile.
                </p>
                <p>
                    Se conosci opportunità professionali, collaborazioni, bandi, enti o persone
                    che potrebbero valorizzare questo lavoro, ogni segnalazione è benvenuta.
                </p>
            </div>

        </div>
        """

    else:
        hero_kicker = "Civic project · territorial data · Italy"
        hero_subtitle = """
        A civic atlas for understanding how territorial conditions support
        or limit life paths across Italian regions.
        """

        content_html = """
        <div class="project-content-grid">

            <div class="project-card project-card--wide">
                <div class="project-card-kicker">Project origin</div>
                <h2>Why this project exists</h2>
                <p>
                    <strong>Italy Life Path Atlas</strong> was created to make visible how Italian
                    territories produce opportunity or vulnerability.
                </p>
                <p>
                    The project does not predict individual destiny. It does not say what a person
                    will become. Instead, it observes the structural conditions that make some life
                    paths more accessible and others more difficult.
                </p>
                <div class="project-question">
                    How much does a region really help a person study, work, move,
                    choose and build a future?
                </div>
            </div>

            <div class="project-card project-card--green">
                <div class="project-card-kicker">Indicators</div>
                <h2>What it measures</h2>
                <p>The dashboard integrates regional indicators on:</p>
                <ul>
                    <li>population, education and youth transition</li>
                    <li>work, unemployment and employment stability</li>
                    <li>NEET risk, poverty and social exclusion</li>
                    <li>income, inequality and social mobility</li>
                    <li>business structure and digital access</li>
                </ul>
                <p class="project-highlight">
                    From these data, the model builds synthetic indexes such as opportunity index,
                    vulnerability index and life path balance index.
                </p>
            </div>

            <div class="project-card project-card--blue">
                <div class="project-card-kicker">Civic reading</div>
                <h2>Why this is also democratic</h2>
                <p>
                    Democracy is not only about voting, institutions and procedures.
                    It becomes more fragile when many people lack real access to education,
                    work, income, mobility, digital skills and trust in the future.
                </p>
                <p>
                    When some territories accumulate vulnerability, participation risks becoming unequal:
                    some citizens can choose, plan and influence; others remain trapped in survival.
                </p>
            </div>

            <div class="project-card project-card--gold">
                <div class="project-card-kicker">Interpretation</div>
                <h2>Sustainability, freedom and policy</h2>
                <p>
                    In this first version, sustainability is mainly interpreted as
                    <strong>social and economic sustainability</strong>.
                </p>
                <p>
                    Freedom is interpreted as <strong>substantive freedom</strong>:
                    not only being formally free to choose, but actually having the conditions to do so.
                </p>
                <p>
                    Policies are therefore not treated as slogans, but as possible responses
                    to measurable constraints.
                </p>
            </div>

            <div class="project-card project-card--red">
                <div class="project-card-kicker">Collaboration</div>
                <h2>How you can contribute</h2>
                <ul>
                    <li>share the dashboard with people interested in data, territories, policy or local development</li>
                    <li>report errors, limits or missing indicators</li>
                    <li>suggest new data sources</li>
                    <li>help improve visualizations, texts and interpretations</li>
                    <li>collaborate on specific territorial analyses</li>
                    <li>bring the project to universities, municipalities, associations, foundations or research groups</li>
                </ul>
            </div>

            <div class="project-cta">
                <strong>
                    If you think this project could be useful, please share it or get in touch to collaborate.
                </strong>
            </div>

            <div class="project-ps">
                <h3>Post scriptum</h3>
                <p>
                    The author of this project currently has no job.
                </p>
                <p>
                    This atlas is also a way to transform skills, research and civic vision
                    into something useful, concrete and shareable.
                </p>
                <p>
                    If you know of professional opportunities, collaborations, grants,
                    institutions or people who could value this work, every suggestion is welcome.
                </p>
            </div>

        </div>
        """

    full_html = dedent(
        f"""
        <style>
        .project-page,
        .project-page * {{
            box-sizing: border-box;
        }}

        .project-page {{
            padding-bottom: 2rem;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            color: #111827;
        }}

        .project-hero {{
            position: relative;
            overflow: hidden;
            padding: 2.1rem 2.25rem 2.2rem 2.25rem;
            border-radius: 24px;
            margin-bottom: 1.25rem;
            background: #ffffff;
            border: 1px solid rgba(15, 23, 42, 0.10);
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.035);
        }}

        .project-hero::before {{
            content: "";
            position: absolute;
            top: 0;
            bottom: 0;
            left: 0;
            width: 8px;
            background: #009246;
        }}

        .project-hero::after {{
            content: "";
            position: absolute;
            top: 0;
            bottom: 0;
            right: 0;
            width: 8px;
            background: #ce2b37;
        }}

        .project-hero > * {{
            position: relative;
            z-index: 2;
        }}

        .project-flag-bar {{
            height: 8px;
            width: 210px;
            max-width: 65%;
            border-radius: 999px;
            background: linear-gradient(
                90deg,
                #009246 0%,
                #009246 33.33%,
                #ffffff 33.33%,
                #ffffff 66.66%,
                #ce2b37 66.66%,
                #ce2b37 100%
            );
            border: 1px solid rgba(15, 23, 42, 0.10);
            margin-bottom: 1rem;
        }}

        .project-kicker {{
            display: inline-flex;
            align-items: center;
            padding: 0.36rem 0.75rem;
            border-radius: 999px;
            background: #f8fafc;
            color: #334155;
            font-size: 0.74rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 1rem;
            border: 1px solid rgba(15, 23, 42, 0.08);
        }}

        .project-hero h1 {{
            color: #0f172a;
            margin: 0 0 0.65rem 0;
            padding: 0;
            font-size: clamp(2rem, 4.5vw, 3.75rem);
            line-height: 1.03;
            letter-spacing: -0.05em;
            font-weight: 900;
            max-width: 980px;
        }}

        .project-hero p {{
            color: #334155;
            font-size: 1.04rem;
            line-height: 1.65;
            max-width: 900px;
            margin: 0;
        }}

        .project-content-grid {{
            display: grid;
            grid-template-columns: repeat(12, 1fr);
            gap: 1rem;
            margin-top: 1.25rem;
        }}

        .project-card {{
            position: relative;
            grid-column: span 6;
            background: #ffffff;
            border: 1px solid rgba(15, 23, 42, 0.09);
            border-radius: 22px;
            padding: 1.45rem 1.55rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03);
            overflow: hidden;
        }}

        .project-card--wide {{
            grid-column: span 12;
        }}

        .project-card::before {{
            content: "";
            position: absolute;
            top: 1.2rem;
            left: 0;
            width: 4px;
            height: calc(100% - 2.4rem);
            border-radius: 0 999px 999px 0;
            background: #94a3b8;
        }}

        .project-card--green::before {{
            background: #009246;
        }}

        .project-card--red::before {{
            background: #ce2b37;
        }}

        .project-card--blue::before {{
            background: #2563eb;
        }}

        .project-card--gold::before {{
            background: #d97706;
        }}

        .project-card h2 {{
            color: #0f172a;
            margin: 0 0 0.8rem 0;
            font-size: 1.45rem;
            line-height: 1.18;
            letter-spacing: -0.025em;
            font-weight: 800;
        }}

        .project-card p {{
            color: #334155;
            font-size: 0.98rem;
            line-height: 1.7;
            margin: 0 0 0.8rem 0;
        }}

        .project-card strong {{
            color: #0f172a;
            font-weight: 800;
        }}

        .project-card ul {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.5rem;
            padding: 0;
            margin: 0.9rem 0;
            list-style: none;
        }}

        .project-card li {{
            position: relative;
            color: #334155;
            background: #f8fafc;
            border: 1px solid rgba(15, 23, 42, 0.07);
            border-radius: 14px;
            padding: 0.68rem 0.75rem 0.68rem 2rem;
            line-height: 1.42;
            font-size: 0.93rem;
            margin: 0;
        }}

        .project-card li::before {{
            content: "•";
            position: absolute;
            left: 0.82rem;
            top: 0.63rem;
            color: #64748b;
            font-weight: 900;
        }}

        .project-card-kicker {{
            display: inline-flex;
            align-items: center;
            margin-bottom: 0.75rem;
            padding: 0.28rem 0.62rem;
            border-radius: 999px;
            background: #f8fafc;
            color: #475569;
            font-size: 0.70rem;
            font-weight: 800;
            letter-spacing: 0.075em;
            text-transform: uppercase;
            border: 1px solid rgba(15, 23, 42, 0.06);
        }}

        .project-question {{
            margin-top: 1rem;
            padding: 1rem 1.05rem;
            border-radius: 18px;
            background: #f8fafc;
            border: 1px solid rgba(15, 23, 42, 0.08);
            color: #0f172a;
            font-size: 1.22rem;
            line-height: 1.42;
            font-weight: 800;
            letter-spacing: -0.025em;
        }}

        .project-highlight {{
            margin-top: 0.9rem;
            padding: 0.95rem 1rem;
            border-radius: 16px;
            background: #f8fafc;
            border: 1px solid rgba(15, 23, 42, 0.07);
            color: #334155;
            line-height: 1.62;
        }}

        .project-cta {{
            grid-column: span 12;
            background: #ffffff;
            border: 1px solid rgba(0, 146, 70, 0.22);
            border-radius: 22px;
            padding: 1.15rem 1.3rem;
            color: #0f172a;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03);
        }}

        .project-cta strong {{
            display: block;
            color: #0f172a;
            font-size: 1.08rem;
            line-height: 1.5;
            letter-spacing: -0.015em;
        }}

        .project-ps {{
            grid-column: span 12;
            background: #fffaf3;
            border: 1px solid #fed7aa;
            border-radius: 22px;
            padding: 1.25rem 1.35rem;
            color: #7c2d12;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03);
        }}

        .project-ps h3 {{
            color: #9a3412;
            margin: 0 0 0.75rem 0;
            font-size: 1.65rem;
            letter-spacing: -0.035em;
            line-height: 1.15;
        }}

        .project-ps p {{
            color: #7c2d12;
            line-height: 1.68;
            font-size: 0.98rem;
            margin: 0 0 0.75rem 0;
        }}

        @media (max-width: 900px) {{
            .project-content-grid {{
                grid-template-columns: 1fr;
            }}

            .project-card,
            .project-card--wide,
            .project-cta,
            .project-ps {{
                grid-column: span 1;
            }}

            .project-card ul {{
                grid-template-columns: 1fr;
            }}
        }}

        @media (max-width: 768px) {{
            .project-hero {{
                padding: 1.5rem 1.2rem 1.55rem 1.2rem;
                border-radius: 20px;
            }}

            .project-hero h1 {{
                font-size: 2.1rem;
            }}

            .project-question {{
                font-size: 1.08rem;
            }}

            .project-card,
            .project-cta,
            .project-ps {{
                padding: 1.1rem 1rem;
                border-radius: 18px;
            }}
        }}
        </style>

        <div class="project-page">
            <div class="project-hero">
                <div class="project-flag-bar"></div>
                <div class="project-kicker">{hero_kicker}</div>
                <h1>Italy Life Path Atlas</h1>
                <p>{hero_subtitle}</p>
            </div>

            {content_html}
        </div>
        """
    ).strip()

    if hasattr(st, "html"):
        st.html(full_html)
    else:
        components.html(full_html, height=2200, scrolling=True)


def render_hero(lang: str):
    if lang == "it":
        kicker = "Atlante civico regionale · MVP 2020–2024"
        title = "Italy Life Path Atlas"
        subtitle = (
            "Una dashboard per leggere come le regioni italiane aprono o limitano "
            "percorsi di istruzione, lavoro, mobilità sociale, libertà sostanziale e partecipazione."
        )
    else:
        kicker = "Regional civic atlas · MVP 2020–2024"
        title = "Italy Life Path Atlas"
        subtitle = (
            "A dashboard for reading how Italian regions support or limit paths of education, "
            "work, social mobility, substantive freedom and participation."
        )

    st.markdown(
        f"""
        <div class="atlas-hero">
            <div class="atlas-kicker">{kicker}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# UI
# ------------------------------------------------------------

with st.sidebar:
    language_label = st.selectbox("Language / Lingua", ["Italiano", "English"], index=0)
    lang = "it" if language_label == "Italiano" else "en"

    page_labels = {
        "dashboard": "Dashboard",
        "project": "Progetto / Collabora" if lang == "it" else "Project / Collaborate",
    }

    page_key = st.radio(
        "Navigazione" if lang == "it" else "Navigation",
        list(page_labels.keys()),
        format_func=lambda key: page_labels[key],
    )

# Load optional external stylesheet after language/page controls.

if page_key == "project":
    render_project_page(lang)
    st.stop()

st.title(t("title", lang))
st.caption(t("caption", lang))

render_hero(lang)

uploaded_file = st.sidebar.file_uploader(
    t("upload_csv", lang),
    type=["csv"],
)

if uploaded_file is not None:
    df = clean_dataframe(pd.read_csv(uploaded_file))
else:
    df = load_data(DATA_PATH)

if df.empty:
    st.error(t("dataset_not_found", lang))
    st.stop()

available_scores = unique_existing_cols(ALL_SCORES, df)
missing_scores = [score for score in ALL_SCORES if score not in df.columns]

if not available_scores:
    st.error(
        "No score columns found. The CSV must include at least one of: "
        + ", ".join(ALL_SCORES)
    )
    st.stop()

if missing_scores:
    st.sidebar.warning(
        ("Missing score columns: " if lang == "en" else "Punteggi mancanti: ")
        + ", ".join(missing_scores)
    )

matrix_required = {"opportunity_index", "vulnerability_index"}
if not matrix_required.issubset(df.columns):
    st.warning(
        "The opportunity/risk matrix needs both opportunity_index and vulnerability_index. "
        "That tab will be available only when both columns exist."
    )

years = sorted(df["year"].unique())
regions = sorted(df["region_name"].unique())

with st.sidebar:
    st.header(t("controls", lang))

    selected_year = st.selectbox(
        t("year", lang),
        years,
        index=len(years) - 1,
    )

    selected_score = st.selectbox(
        t("outcome_score", lang),
        available_scores,
        index=available_scores.index("life_path_balance_index")
        if "life_path_balance_index" in available_scores
        else 0,
        format_func=lambda x: pretty_name(x, lang),
    )

    selected_region = st.selectbox(
        t("main_region", lang),
        regions,
        index=regions.index("Campania") if "Campania" in regions else 0,
    )

    comparison_regions = st.multiselect(
        t("regions_to_compare", lang),
        regions,
        default=default_compare_regions(regions, selected_region),
    )

    if selected_region not in comparison_regions:
        comparison_regions = [selected_region] + comparison_regions

    st.divider()

    st.markdown(f"### {t('score_explanation', lang)}")
    st.write(translated_label(SCORE_DESCRIPTIONS, selected_score, lang))


df_year = df[df["year"] == selected_year].copy()
df_year = _collapse_duplicate_columns(df_year)

selected_region_df = df_year[df_year["region_name"] == selected_region]

if selected_region_df.empty:
    st.error(f"{t('no_data', lang)}: {selected_region}, {selected_year}.")
    st.stop()

selected_region_row = selected_region_df.iloc[0]

show_score_cards(selected_region_row, lang)


tab_map, tab_ranking, tab_profile, tab_critical, tab_compare, tab_matrix, tab_indicators, tab_data = st.tabs(
    [
        t("map_view", lang),
        t("ranking", lang),
        t("region_profile", lang),
        "Interpretazione critica" if lang == "it" else "Critical interpretation",
        t("compare_regions", lang),
        t("opportunity_vs_risk", lang),
        t("indicator_detail", lang),
        t("data_table", lang),
    ]
)


with tab_map:
    st.subheader(f"{pretty_name(selected_score, lang)} — {selected_year}")
    st.caption(t("map_note", lang))
    st.plotly_chart(
        make_map(df_year, selected_score, lang),
        use_container_width=True,
    )


with tab_ranking:
    st.subheader(
        f"{t('ranking_title', lang)} — {pretty_name(selected_score, lang)} — {selected_year}"
    )

    st.plotly_chart(
        make_ranking(df_year, selected_score, lang),
        use_container_width=True,
    )

    ranking_cols = [
        "region_name",
        "macro_area",
        selected_score,
        "opportunity_index",
        "vulnerability_index",
        "life_path_balance_index",
    ]

    ranking_cols = unique_existing_cols(ranking_cols, df_year)

    ranking_df = df_year[ranking_cols].copy()
    ranking_df = ranking_df.sort_values(by=selected_score, ascending=False)

    rename_map = {
        "region_name": t("region", lang),
        "macro_area": t("macro_area", lang),
    }

    for col in ranking_cols:
        if col in SCORE_LABELS:
            rename_map[col] = pretty_name(col, lang)

    st.dataframe(
        ranking_df.rename(columns=rename_map),
        use_container_width=True,
        hide_index=True,
    )


with tab_profile:
    st.subheader(f"{selected_region} — {t('profile', lang)}, {selected_year}")

    col1, col2 = st.columns([1.15, 0.85])

    with col1:
        st.plotly_chart(
            make_radar(selected_region_row, lang),
            use_container_width=True,
        )

    with col2:
        st.markdown(f"### {t('interpretation_card', lang)}")

        opp = row_value(selected_region_row, "opportunity_index")
        vul = row_value(selected_region_row, "vulnerability_index")
        balance = row_value(selected_region_row, "life_path_balance_index")

        headline, body = interpretation_text(balance, lang)

        st.markdown(f"**{headline}**")
        st.write(body)

        st.markdown(f"### {t('key_values', lang)}")
        st.write(f"{t('opportunity_index', lang)}: **{opp:.1f}**")
        st.write(f"{t('vulnerability_index', lang)}: **{vul:.1f}**")
        st.write(f"{t('life_path_balance_index', lang)}: **{balance:.1f}**")

        if "life_path_balance_rank_within_year" in selected_region_row.index and pd.notna(selected_region_row["life_path_balance_rank_within_year"]):
            st.write(
                f"{t('rank_within_year', lang)}: "
                f"**{int(selected_region_row['life_path_balance_rank_within_year'])} / {len(df_year)}**"
            )

    st.markdown(f"### {t('trend', lang)}")
    st.plotly_chart(
        make_trend(df, selected_region, selected_score, lang),
        use_container_width=True,
    )


with tab_critical:
    render_critical_interpretation(
        row=selected_region_row,
        df_year=df_year,
        selected_region=selected_region,
        selected_year=selected_year,
        comparison_regions=comparison_regions,
        lang=lang,
    )


with tab_compare:
    st.subheader(f"{t('compare_regions', lang)} — {selected_year}")

    if len(comparison_regions) < 2:
        st.info(t("select_two_regions", lang))
    else:
        st.markdown(f"### {t('comparison_radar', lang)}")
        st.plotly_chart(
            make_comparison_radar(df_year, comparison_regions, lang),
            use_container_width=True,
        )

        st.markdown(
            f"### {t('comparison_trend', lang)} — {pretty_name(selected_score, lang)}"
        )
        st.plotly_chart(
            make_comparison_trend(df, comparison_regions, selected_score, lang),
            use_container_width=True,
        )

        st.markdown(f"### {t('comparison_table', lang)}")
        comparison_table = make_comparison_table(df_year, comparison_regions, lang)

        st.dataframe(
            comparison_table,
            use_container_width=True,
            hide_index=True,
        )

        comparison_csv = comparison_table.to_csv(index=False).encode("utf-8")

        st.download_button(
            label=t("download_comparison_csv", lang),
            data=comparison_csv,
            file_name=f"italy_life_path_atlas_comparison_{selected_year}.csv",
            mime="text/csv",
        )


with tab_matrix:
    st.subheader(f"{t('opportunity_vs_risk', lang)} — {selected_year}")
    st.caption(t("matrix_caption", lang))

    if matrix_required.issubset(df_year.columns):
        st.plotly_chart(
            make_matrix(df_year, lang),
            use_container_width=True,
        )
    else:
        st.info(
            "This chart requires opportunity_index and vulnerability_index."
            if lang == "en"
            else "Questo grafico richiede opportunity_index e vulnerability_index."
        )


with tab_indicators:
    st.subheader(f"{t('indicator_detail', lang)} — {selected_region}, {selected_year}")

    indicator_table = make_indicator_table(selected_region_row, lang)

    st.dataframe(
        indicator_table,
        use_container_width=True,
        hide_index=True,
    )


with tab_data:
    st.subheader(t("full_filtered_data", lang))

    st.dataframe(
        df_year,
        use_container_width=True,
        hide_index=True,
    )

    csv = df_year.to_csv(index=False).encode("utf-8")

    st.download_button(
        label=t("download_year_csv", lang),
        data=csv,
        file_name=f"italy_life_path_atlas_{selected_year}.csv",
        mime="text/csv",
    )


st.divider()
st.caption(t("method_note", lang))
