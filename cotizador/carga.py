"""Carga del inventario desde Excel.

El inventario vive en un archivo .xlsx con una columna por atributo. Esta capa
lo lee y lo entrega como lista de diccionarios para el motor de matching.
"""

from pathlib import Path

import pandas as pd

from .esquema import COLUMNAS_BASE, categoria


def columnas_esperadas(clave_categoria):
    """Columnas que deberia tener el Excel para una categoria dada."""
    cat = categoria(clave_categoria)
    return COLUMNAS_BASE + [a.clave for a in cat.atributos]


def carga_inventario(ruta, clave_categoria="camara_ip"):
    """Lee el Excel en `ruta` y devuelve (inventario, faltantes).

    - inventario: lista de dicts (una entrada por producto).
    - faltantes:  columnas esperadas que no aparecen en el archivo (aviso).
    """
    df = pd.read_excel(ruta)
    df.columns = [str(c).strip().lower() for c in df.columns]

    esperadas = columnas_esperadas(clave_categoria)
    faltantes = [c for c in esperadas if c not in df.columns]

    # Convertir NaN a None para un manejo uniforme aguas abajo.
    df = df.where(pd.notna(df), None)
    inventario = df.to_dict(orient="records")
    return inventario, faltantes


def carga_desde_dataframe(df, clave_categoria="camara_ip"):
    """Igual que carga_inventario pero a partir de un DataFrame ya leido
    (util cuando el archivo se sube desde la interfaz web)."""
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    esperadas = columnas_esperadas(clave_categoria)
    faltantes = [c for c in esperadas if c not in df.columns]
    df = df.where(pd.notna(df), None)
    return df.to_dict(orient="records"), faltantes


def ruta_inventario_ejemplo():
    return Path(__file__).resolve().parent.parent / "data" / "inventario_ejemplo.xlsx"
