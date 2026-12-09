"""Shared CSV/XLSX helpers used by all co-pilots."""
from pathlib import Path
import pandas as pd

def read_upload(upload):
    """Read an uploaded CSV/XLSX file into a DataFrame."""
    name = (upload.filename or "").lower()
    if name.endswith(".csv"):
        return pd.read_csv(upload.file)
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(upload.file)
    raise ValueError("Upload a CSV or Excel (.xlsx/.xls) file.")

def clean_columns(df):
    out = df.copy()
    out.columns = [str(c).strip().lower().replace(" ", "_") for c in out.columns]
    return out

def missing_columns(df, required):
    return [c for c in required if c not in df.columns]

def to_number(series):
    return pd.to_numeric(series, errors="coerce").fillna(0)

def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8")
