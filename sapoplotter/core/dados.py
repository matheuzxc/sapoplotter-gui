"""Leitura e normalizacao de arquivos de dados (CSV/TXT/DAT)."""
import pandas as pd


def carregar_dados(caminho):
    caminho = caminho.strip('"').strip("'").replace('\\', '/')
    df = pd.read_csv(caminho, sep=None, engine='python')
    df.columns = df.columns.str.strip()
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    return df.dropna(how='all')


def normalizar_tempo(df, col):
    if df[col].max() > 100: df[col] = df[col] / 1000
    return df
