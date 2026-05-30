"""Esquema de categorias y atributos.

Todo el comportamiento del cotizador (formulario de busqueda, normalizacion y
motor de homologacion) se construye a partir de este esquema. Para soportar una
categoria nueva (switches, NVR, routers...) basta con anadir una entrada aqui;
no hace falta tocar el resto del codigo.

Tipos de atributo
-----------------
- "numerico_mayor_mejor":  a mayor valor, mejor equipo (resolucion, IR, PoE...).
    Un producto "cumple" si su valor es >= al solicitado; "supera" si es mayor.
- "numerico_exacto":       se busca un valor concreto (p.ej. canales).
- "categorico":            valor de un conjunto cerrado (forma, marca).
    Por defecto se busca coincidencia exacta.
- "booleano":              el equipo tiene o no la caracteristica (audio, SD...).
    Si el usuario la pide, el producto debe tenerla para "cumplir".
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Atributo:
    """Define una caracteristica buscable/comparable de un producto."""

    clave: str                      # nombre de columna en el inventario
    etiqueta: str                   # texto mostrado en la interfaz
    tipo: str                       # ver tipos arriba
    unidad: str = ""                # "MP", "m", "mm"... (solo informativo)
    peso: float = 1.0               # importancia relativa en el puntaje
    opciones: tuple = ()            # valores posibles para tipo "categorico"
    ayuda: str = ""                 # texto de ayuda en el formulario


@dataclass(frozen=True)
class Categoria:
    """Agrupa los atributos que describen un tipo de producto."""

    clave: str
    nombre: str
    atributos: list = field(default_factory=list)

    @property
    def por_clave(self) -> dict:
        return {a.clave: a for a in self.atributos}


# --------------------------------------------------------------------------- #
# Categoria inicial del MVP: Camaras IP (seguridad electronica)
# --------------------------------------------------------------------------- #
CAMARA_IP = Categoria(
    clave="camara_ip",
    nombre="Camara IP",
    atributos=[
        Atributo("forma", "Tipo / forma", "categorico",
                 opciones=("Bullet", "Domo", "Eyeball/Turret", "PTZ"),
                 peso=1.5,
                 ayuda="Formato fisico de la camara."),
        Atributo("resolucion_mp", "Resolucion", "numerico_mayor_mejor",
                 unidad="MP", peso=2.0,
                 ayuda="Megapixeles del sensor. Mas es mejor."),
        Atributo("lente_mm", "Lente", "numerico_exacto",
                 unidad="mm", peso=1.0,
                 ayuda="Distancia focal. 2.8mm = mas angulo, 12mm = mas zoom."),
        Atributo("ir_distancia_m", "Alcance IR (noche)", "numerico_mayor_mejor",
                 unidad="m", peso=1.5,
                 ayuda="Distancia de vision nocturna en metros."),
        Atributo("ip_rating", "Resistencia agua/polvo (IP)", "numerico_mayor_mejor",
                 unidad="IP", peso=1.0,
                 ayuda="65, 66, 67... Mas alto = mas resistente a intemperie."),
        Atributo("poe", "Alimentacion PoE", "booleano", peso=1.0,
                 ayuda="Se alimenta por el cable de red."),
        Atributo("audio", "Audio integrado", "booleano", peso=0.8,
                 ayuda="Microfono / altavoz integrado."),
        Atributo("ranura_sd", "Ranura microSD", "booleano", peso=0.8,
                 ayuda="Grabacion local en tarjeta."),
        Atributo("wdr", "WDR (alto rango dinamico)", "booleano", peso=0.8,
                 ayuda="Mejora escenas con mucho contraste de luz."),
        Atributo("ia", "Analitica IA / SMD", "booleano", peso=1.0,
                 ayuda="Deteccion inteligente de personas/vehiculos."),
    ],
)


# Registro de categorias disponibles. Anadir aqui las nuevas.
CATEGORIAS = {c.clave: c for c in (CAMARA_IP,)}

# Columnas comerciales/identificatorias que todo inventario debe tener.
COLUMNAS_BASE = ["codigo", "marca", "modelo", "categoria", "precio", "stock"]


def categoria(clave: str) -> Categoria:
    """Devuelve la categoria por su clave (lanza KeyError si no existe)."""
    return CATEGORIAS[clave]
