"""Motor de homologacion.

Dado un conjunto de caracteristicas buscadas (lo que pide el cliente) y el
inventario, evalua cada producto y lo clasifica en:

    - IDENTICO   : cumple exactamente todo lo solicitado.
    - SUPERIOR   : cumple todo y ademas mejora en al menos una caracteristica.
    - CERCANO    : cumple la mayoria; alguna caracteristica queda por debajo.
    - ALTERNATIVA: cumple poco, se muestra al final como ultimo recurso.

Cada producto recibe ademas un puntaje 0-100 y el detalle por atributo, para
que el comercial entienda *por que* se recomienda.
"""

from dataclasses import dataclass

from .normalizacion import normaliza_atributo

IDENTICO = "Idéntico"
SUPERIOR = "Superior"
CERCANO = "Cercano"
ALTERNATIVA = "Alternativa"

# Orden de prioridad al mostrar resultados.
ORDEN_CLASE = {IDENTICO: 0, SUPERIOR: 1, CERCANO: 2, ALTERNATIVA: 3}

# Umbral minimo de puntaje para considerar un producto "Cercano" y no "Alternativa".
UMBRAL_CERCANO = 60.0


@dataclass
class DetalleAtributo:
    etiqueta: str
    solicitado: object
    producto: object
    estado: str          # exacto | supera | por_debajo | difiere | desconocido
    nota: str            # texto legible para la interfaz


@dataclass
class Resultado:
    fila: dict           # datos crudos del producto (codigo, precio, etc.)
    clase: str
    puntaje: float
    detalles: list       # list[DetalleAtributo]

    @property
    def codigo(self):
        return self.fila.get("codigo")


def _evalua_atributo(atributo, solicitado, valor_prod):
    """Compara un atributo. Devuelve (estado, fraccion_credito 0..1, nota)."""
    p = normaliza_atributo(atributo, valor_prod)

    # Sin dato en la ficha: no se puede afirmar que cumple.
    if p is None:
        return "desconocido", 0.3, "sin dato en ficha"

    if atributo.tipo == "numerico_mayor_mejor":
        s = float(solicitado)
        if p == s:
            return "exacto", 1.0, f"{_fmt(p)}{_u(atributo)} (justo lo pedido)"
        if p > s:
            return "supera", 1.0, f"{_fmt(p)}{_u(atributo)} (supera {_fmt(s)})"
        # Por debajo: credito proporcional a que tan cerca esta.
        frac = max(0.0, p / s) if s else 0.0
        return "por_debajo", frac, f"{_fmt(p)}{_u(atributo)} (pedido {_fmt(s)})"

    if atributo.tipo == "numerico_exacto":
        s = float(solicitado)
        if p == s:
            return "exacto", 1.0, f"{_fmt(p)}{_u(atributo)}"
        # Diferencia relativa -> credito parcial (lente parecida sigue sirviendo).
        frac = max(0.0, 1.0 - abs(p - s) / s) if s else 0.0
        return "difiere", frac, f"{_fmt(p)}{_u(atributo)} (pedido {_fmt(s)})"

    if atributo.tipo == "booleano":
        # Solo se evalua cuando el usuario lo solicita (solicitado == True).
        if p:
            return "exacto", 1.0, "incluido"
        return "por_debajo", 0.0, "no incluido"

    # categorico
    if str(p).strip().lower() == str(solicitado).strip().lower():
        return "exacto", 1.0, str(p)
    return "difiere", 0.0, f"{p} (pedido {solicitado})"


def evalua_producto(categoria, criterios, fila):
    """Evalua una `fila` del inventario contra los `criterios` solicitados.

    `criterios` es un dict {clave: valor} solo con lo que el usuario rellena.
    """
    por_clave = categoria.por_clave
    detalles = []
    peso_total = 0.0
    credito = 0.0
    hay_por_debajo = False
    hay_mejora = False
    todo_exacto = True

    for clave, solicitado in criterios.items():
        atributo = por_clave.get(clave)
        if atributo is None or solicitado in (None, "", "(cualquiera)"):
            continue
        estado, frac, nota = _evalua_atributo(atributo, solicitado, fila.get(clave))
        peso_total += atributo.peso
        credito += frac * atributo.peso

        if estado in ("por_debajo", "difiere", "desconocido"):
            hay_por_debajo = True
            todo_exacto = False
        if estado == "supera":
            hay_mejora = True
            todo_exacto = False

        detalles.append(DetalleAtributo(atributo.etiqueta, solicitado,
                                         fila.get(clave), estado, nota))

    puntaje = 100.0 * credito / peso_total if peso_total else 0.0

    # Clasificacion.
    if not detalles:
        clase = ALTERNATIVA
    elif todo_exacto and not hay_por_debajo:
        clase = IDENTICO
    elif not hay_por_debajo and hay_mejora:
        clase = SUPERIOR
    elif puntaje >= UMBRAL_CERCANO:
        clase = CERCANO
    else:
        clase = ALTERNATIVA

    return Resultado(fila=fila, clase=clase, puntaje=round(puntaje, 1),
                     detalles=detalles)


def homologa(categoria, criterios, inventario):
    """Evalua todo el `inventario` (lista de dicts) y devuelve resultados ordenados.

    Orden: primero por clase (Identico > Superior > Cercano > Alternativa),
    luego por mayor puntaje, luego por menor precio.
    """
    resultados = [evalua_producto(categoria, criterios, fila) for fila in inventario]
    resultados.sort(key=lambda r: (
        ORDEN_CLASE.get(r.clase, 9),
        -r.puntaje,
        _precio(r.fila),
    ))
    return resultados


# --------------------------------------------------------------------------- #
# Utilidades de formato
# --------------------------------------------------------------------------- #
def _fmt(n):
    return str(int(n)) if float(n).is_integer() else f"{n:g}"


def _u(atributo):
    return atributo.unidad if atributo.unidad and atributo.unidad != "IP" else ""


def _precio(fila):
    try:
        return float(fila.get("precio") or float("inf"))
    except (TypeError, ValueError):
        return float("inf")
