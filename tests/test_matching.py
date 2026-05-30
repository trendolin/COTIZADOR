"""Pruebas del motor de homologacion."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cotizador.esquema import categoria
from cotizador.matching import (ALTERNATIVA, CERCANO, IDENTICO, SUPERIOR,
                                homologa)
from cotizador.normalizacion import a_booleano, a_numero

CAT = categoria("camara_ip")

INVENTARIO = [
    {"codigo": "EXACTA", "marca": "Dahua", "precio": 200000,
     "forma": "Bullet", "resolucion_mp": 4, "ir_distancia_m": 30,
     "poe": "Si", "audio": "No"},
    {"codigo": "MEJOR", "marca": "Dahua", "precio": 300000,
     "forma": "Bullet", "resolucion_mp": 8, "ir_distancia_m": 50,
     "poe": "Si", "audio": "Si"},
    {"codigo": "PEOR", "marca": "Dahua", "precio": 100000,
     "forma": "Bullet", "resolucion_mp": 2, "ir_distancia_m": 20,
     "poe": "Si", "audio": "No"},
    {"codigo": "OTRA_FORMA", "marca": "Dahua", "precio": 210000,
     "forma": "Domo", "resolucion_mp": 4, "ir_distancia_m": 30,
     "poe": "Si", "audio": "No"},
]


def test_normalizacion():
    assert a_numero("4 MP") == 4.0
    assert a_numero("IP67") == 67.0
    assert a_numero("3,6mm") == 3.6
    assert a_numero(None) is None
    assert a_booleano("Si") is True
    assert a_booleano("No") is False
    assert a_booleano("PoE 802.3af") is True


def test_identico():
    criterios = {"forma": "Bullet", "resolucion_mp": 4, "ir_distancia_m": 30}
    res = homologa(CAT, criterios, INVENTARIO)
    assert res[0].codigo == "EXACTA"
    assert res[0].clase == IDENTICO
    assert res[0].puntaje == 100.0


def test_superior_cuando_mejora():
    criterios = {"forma": "Bullet", "resolucion_mp": 4, "ir_distancia_m": 30}
    res = homologa(CAT, criterios, INVENTARIO)
    mejor = next(r for r in res if r.codigo == "MEJOR")
    assert mejor.clase == SUPERIOR


def test_por_debajo_no_es_identico():
    criterios = {"forma": "Bullet", "resolucion_mp": 4, "ir_distancia_m": 30}
    res = homologa(CAT, criterios, INVENTARIO)
    peor = next(r for r in res if r.codigo == "PEOR")
    assert peor.clase in (CERCANO, ALTERNATIVA)
    assert peor.puntaje < 100.0


def test_orden_identico_primero():
    criterios = {"forma": "Bullet", "resolucion_mp": 4, "ir_distancia_m": 30}
    res = homologa(CAT, criterios, INVENTARIO)
    clases = [r.clase for r in res]
    # El identico debe ir antes que el superior, y este antes que los demas.
    assert clases.index(IDENTICO) < clases.index(SUPERIOR)


def test_booleano_solicitado():
    # Pedimos audio: la camara sin audio no puede ser identica.
    criterios = {"forma": "Bullet", "resolucion_mp": 4, "audio": True}
    res = homologa(CAT, criterios, INVENTARIO)
    exacta = next(r for r in res if r.codigo == "EXACTA")  # audio = No
    assert exacta.clase != IDENTICO


if __name__ == "__main__":
    import traceback
    fallos = 0
    for nombre, fn in sorted(globals().items()):
        if nombre.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {nombre}")
            except Exception:
                fallos += 1
                print(f"FAIL {nombre}")
                traceback.print_exc()
    print(f"\n{'OK' if not fallos else str(fallos) + ' fallos'}")
    sys.exit(1 if fallos else 0)
