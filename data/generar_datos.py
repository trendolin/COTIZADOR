"""Genera el inventario de EJEMPLO y la plantilla vacia en formato Excel.

Ejecutar:  python data/generar_datos.py

Los datos de ejemplo son representativos pero NO son una lista de precios real.
Sirven para probar la herramienta hasta cargar el inventario verdadero.
"""

from pathlib import Path

import pandas as pd

from cotizador.carga import columnas_esperadas

DIR = Path(__file__).resolve().parent

# Inventario de ejemplo (camaras IP). Columnas = esquema "camara_ip".
EJEMPLO = [
    # codigo, marca, modelo, categoria, precio, stock,
    # forma, resolucion_mp, lente_mm, ir_distancia_m, ip_rating,
    # poe, audio, ranura_sd, wdr, ia
    ["DH-IPC-HFW1230S", "Dahua", "HFW1230S", "Camara IP", 145000, 25,
     "Bullet", 2, 2.8, 30, 67, "Si", "No", "No", "No", "No"],
    ["DH-IPC-HFW2231S", "Dahua", "HFW2231S", "Camara IP", 185000, 18,
     "Bullet", 2, 3.6, 60, 67, "Si", "No", "Si", "Si", "Si"],
    ["DH-IPC-HFW2431S", "Dahua", "HFW2431S", "Camara IP", 235000, 12,
     "Bullet", 4, 3.6, 80, 67, "Si", "No", "Si", "Si", "Si"],
    ["DH-IPC-HDW1239T", "Dahua", "HDW1239T", "Camara IP", 198000, 20,
     "Eyeball/Turret", 2, 2.8, 30, 67, "Si", "Si", "Si", "Si", "Si"],
    ["DH-IPC-HDW2431T", "Dahua", "HDW2431T", "Camara IP", 245000, 14,
     "Eyeball/Turret", 4, 2.8, 40, 67, "Si", "Si", "Si", "Si", "Si"],
    ["DH-IPC-HDBW3849R", "Dahua", "HDBW3849R", "Camara IP", 420000, 6,
     "Domo", 8, 2.8, 50, 67, "Si", "Si", "Si", "Si", "Si"],
    ["DH-IPC-HFW5849T", "Dahua", "HFW5849T", "Camara IP", 560000, 4,
     "Bullet", 8, 3.6, 50, 67, "Si", "Si", "Si", "Si", "Si"],
    ["DH-SD2A500", "Dahua", "SD2A500", "Camara IP", 980000, 3,
     "PTZ", 5, 4.8, 30, 66, "Si", "No", "Si", "Si", "Si"],
    ["DH-IPC-HDW1431T", "Dahua", "HDW1431T", "Camara IP", 215000, 16,
     "Eyeball/Turret", 4, 2.8, 30, 67, "Si", "No", "Si", "No", "No"],
    ["DH-IPC-HFW1431S", "Dahua", "HFW1431S", "Camara IP", 205000, 22,
     "Bullet", 4, 2.8, 30, 67, "Si", "No", "Si", "No", "No"],
    # VCP equipos activos (ejemplo)
    ["VCP-IP2BUL", "VCP", "IP2BUL", "Camara IP", 120000, 30,
     "Bullet", 2, 3.6, 30, 66, "Si", "No", "Si", "No", "No"],
    ["VCP-IP4TUR", "VCP", "IP4TUR", "Camara IP", 175000, 20,
     "Eyeball/Turret", 4, 2.8, 30, 66, "Si", "Si", "Si", "Si", "Si"],
]


def main():
    cols = columnas_esperadas("camara_ip")
    df = pd.DataFrame(EJEMPLO, columns=cols)
    df.to_excel(DIR / "inventario_ejemplo.xlsx", index=False)

    # Plantilla vacia (solo encabezados) para cargar el inventario real.
    pd.DataFrame(columns=cols).to_excel(DIR / "plantilla_inventario.xlsx", index=False)

    print(f"Generados {len(df)} productos de ejemplo.")
    print("Columnas:", ", ".join(cols))


if __name__ == "__main__":
    main()
