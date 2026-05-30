"""Normalizacion de valores del inventario.

El inventario real (Excel/fichas PDF) trae los datos de forma irregular:
"4 MP", "4mp", "IP67", "Si", "PoE 802.3af"... Estas funciones convierten esos
textos en valores comparables (numeros y booleanos) para el motor de matching.
"""

import re

_VERDADEROS = {"si", "sí", "s", "yes", "y", "true", "1", "x", "✓"}
_FALSOS = {"no", "n", "false", "0", "", "-", "nan", "none"}


def a_numero(valor):
    """Extrae el primer numero de un texto. '4 MP' -> 4.0, 'IP67' -> 67.0."""
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    m = re.search(r"-?\d+(?:[.,]\d+)?", str(valor))
    if not m:
        return None
    return float(m.group().replace(",", "."))


def a_booleano(valor):
    """Convierte 'Si'/'No'/'X'/etc. en True/False. None si es ambiguo."""
    if isinstance(valor, bool):
        return valor
    if valor is None:
        return False
    texto = str(valor).strip().lower()
    if texto in _VERDADEROS:
        return True
    if texto in _FALSOS:
        return False
    # Cualquier texto descriptivo no vacio (p.ej. "PoE 802.3af") se toma como True.
    return True


def normaliza_atributo(atributo, valor):
    """Normaliza `valor` segun el tipo declarado en el esquema del `atributo`."""
    if atributo.tipo == "booleano":
        return a_booleano(valor)
    if atributo.tipo in ("numerico_mayor_mejor", "numerico_exacto"):
        return a_numero(valor)
    # categorico u otro: texto limpio
    if valor is None:
        return None
    return str(valor).strip()
