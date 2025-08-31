# data_cleaning.py - normalização, tipagem e validação das 3 abas
import pandas as pd
import numpy as np
import re, unicodedata

ERROR_TOKENS = {"#ERROR!", "#DIV/0!", "#N/A", "#VALUE!", "NaN", "nan", ""}

def normalize_colname(s: str) -> str:
    if s is None:
        return ""
    s = "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c))
    s = s.strip().lower()
    s = re.sub(r"[^0-9a-z]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s

def drop_unnamed(df: pd.DataFrame) -> pd.DataFrame:
    return df.loc[:, ~df.columns.astype(str).str.lower().str.startswith("unnamed")].copy()

def normalize_headers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [normalize_colname(c) for c in df.columns]
    return df

def apply_aliases(df: pd.DataFrame, alias_map: dict) -> pd.DataFrame:
    return df.rename(columns={c: alias_map.get(c, c) for c in df.columns})

def to_numeric_safe(s: pd.Series) -> pd.Series:
    s = s.astype(str)
    s = s.where(~s.isin(ERROR_TOKENS), np.nan)
    s = s.str.replace(",", ".", regex=False)
    return pd.to_numeric(s, errors="coerce")

def parse_date_safe(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, errors="coerce", dayfirst=True)

def detect_fraction(series: pd.Series) -> bool:
    vals = pd.to_numeric(series, errors="coerce")
    if vals.dropna().empty:
        return False
    return vals.dropna().max() <= 1.5

# Schemas canônicos (sem acento, minúsculo, com "_")
REQ_JOG = ["jogador","posicao","nota","gols","assistencias","precisao_passe","posse_ganha","posse_perda","taxa_drible","data","motm","clean_sheet"]
REQ_TIME = ["time_enfrentado","gols_feitos","gols_sofridos","tipo_partida","formacao","formacao_adv","passes_certos","posse_de_bola","gols_esperados","gols_esperados_adv","data"]
REQ_RANK = ["jogador","nota_media","partidas_jogadas","posicoes_jogadas","gols","assistencias","precisao_passe","posse","taxa_drible","motm","clean_sheet"]

ALIASES_JOG = {"posicao_jogador": "posicao","precisao_de_passe": "precisao_passe","taxa_de_drible": "taxa_drible","clean_sheet_": "clean_sheet","clean_sheet": "clean_sheet","mom":"motm","melhor_jogador":"motm"}
ALIASES_JOG = {normalize_colname(k): v for k, v in ALIASES_JOG.items()}

ALIASES_TIME = {}  # adicione se precisar
ALIASES_TIME = {normalize_colname(k): v for k, v in ALIASES_TIME.items()}

ALIASES_RANK = {"precisao_de_passe":"precisao_passe","taxa_de_drible":"taxa_drible","mom":"motm","melhor_jogador":"motm"}
ALIASES_RANK = {normalize_colname(k): v for k, v in ALIASES_RANK.items()}

def validate_required(df: pd.DataFrame, required: list) -> list:
    present = set(df.columns)
    return [c for c in required if c not in present]

def make_issues_df():
    return pd.DataFrame(columns=["aba","linha","coluna","valor","erro"])

def clean_base_jogadores(df: pd.DataFrame):
    issues = make_issues_df()
    df = drop_unnamed(df); df = normalize_headers(df)
    if "media_data" in df.columns: df = df.drop(columns=["media_data"])
    df = apply_aliases(df, ALIASES_JOG)
    for col in ["nota","gols","assistencias","motm","clean_sheet","posse_ganha","posse_perda","precisao_passe","taxa_drible"]:
        if col in df.columns:
            before = df[col].copy(); df[col] = to_numeric_safe(df[col])
            mask_bad = before.astype(str).isin(ERROR_TOKENS)
            if mask_bad.any():
                tmp = pd.DataFrame({"aba":"Base_Jogadores","linha": before[mask_bad].index,"coluna": col,"valor": before[mask_bad].values,"erro": "token_erro_excel"})
                issues = pd.concat([issues, tmp], ignore_index=True)
    if "data" in df.columns:
        before = df["data"].copy()
        df["data"] = parse_date_safe(df["data"])
        mask_nat = df["data"].isna() & before.notna()
        if mask_nat.any():
            tmp = pd.DataFrame({"aba":"Base_Jogadores","linha": before[mask_nat].index,"coluna":"data","valor": before[mask_nat].astype(str).values,"erro":"data_invalida"})
            issues = pd.concat([issues, tmp], ignore_index=True)
    df = df.dropna(how="all")
    missing = validate_required(df, REQ_JOG)
    return df, missing, issues

def clean_base_time(df: pd.DataFrame):
    issues = make_issues_df()
    df = drop_unnamed(df); df = normalize_headers(df); df = apply_aliases(df, ALIASES_TIME)
    for col in ["gols_feitos","gols_sofridos","gols_esperados","gols_esperados_adv","posse_de_bola","passes_certos"]:
        if col in df.columns:
            before = df[col].copy(); df[col] = to_numeric_safe(df[col])
            mask_bad = before.astype(str).isin(ERROR_TOKENS)
            if mask_bad.any():
                tmp = pd.DataFrame({"aba":"Base_Time","linha": before[mask_bad].index,"coluna": col,"valor": before[mask_bad].values,"erro": "token_erro_excel"})
                issues = pd.concat([issues, tmp], ignore_index=True)
    if "data" in df.columns:
        before = df["data"].copy(); df["data"] = parse_date_safe(df["data"])
        mask_nat = df["data"].isna() & before.notna()
        if mask_nat.any():
            tmp = pd.DataFrame({"aba":"Base_Time","linha": before[mask_nat].index,"coluna":"data","valor": before[mask_nat].astype(str).values,"erro":"data_invalida"})
            issues = pd.concat([issues, tmp], ignore_index=True)
    if "time_enfrentado" in df.columns:
        df = df[df["time_enfrentado"].notna()].copy()
    df = df.dropna(how="all")
    is_fraction = False
    if "passes_certos" in df.columns and not df["passes_certos"].dropna().empty:
        is_fraction = detect_fraction(df["passes_certos"])
    missing = validate_required(df, REQ_TIME)
    return df, missing, issues, is_fraction

def clean_ranking(df: pd.DataFrame):
    issues = make_issues_df()
    df = drop_unnamed(df); df = normalize_headers(df); df = apply_aliases(df, ALIASES_RANK)
    for col in ["nota_media","gols","assistencias","precisao_passe","posse","taxa_drible","motm","clean_sheet","partidas_jogadas","posicoes_jogadas"]:
        if col in df.columns:
            before = df[col].copy(); df[col] = to_numeric_safe(df[col])
            mask_bad = before.astype(str).isin(ERROR_TOKENS)
            if mask_bad.any():
                tmp = pd.DataFrame({"aba":"Ranking","linha": before[mask_bad].index,"coluna": col,"valor": before[mask_bad].values,"erro": "token_erro_excel"})
                issues = pd.concat([issues, tmp], ignore_index=True)
    df = df.dropna(how="all")
    missing = validate_required(df, REQ_RANK)
    return df, missing, issues
