"""Cotizador / Homologador de productos - interfaz web (Streamlit).

Ejecutar localmente:
    pip install -r requirements.txt
    streamlit run app.py

El comercial elige una categoria, ingresa las caracteristicas que pide el
cliente y obtiene los productos del inventario clasificados como
Identico / Superior / Cercano / Alternativa, listos para cotizar.
"""

import pandas as pd
import streamlit as st

from cotizador import __version__
from cotizador.carga import (carga_desde_dataframe, carga_inventario,
                             ruta_inventario_ejemplo)
from cotizador.esquema import CATEGORIAS, categoria
from cotizador.matching import (ALTERNATIVA, CERCANO, IDENTICO, SUPERIOR,
                                homologa)

st.set_page_config(page_title="Cotizador / Homologador", page_icon="🛰️",
                   layout="wide")

COLOR_CLASE = {
    IDENTICO: "🟢",
    SUPERIOR: "🔵",
    CERCANO: "🟡",
    ALTERNATIVA: "⚪",
}


# --------------------------------------------------------------------------- #
# Helpers de presentacion
# --------------------------------------------------------------------------- #
def _fmt_valor(v):
    if v is True:
        return "Sí"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _icono_estado(estado):
    return {
        "exacto": "✅ Igual",
        "supera": "⬆️ Mejor",
        "por_debajo": "⬇️ Menor",
        "difiere": "↔️ Distinto",
        "desconocido": "❔ Sin dato",
    }.get(estado, estado)


# --------------------------------------------------------------------------- #
# Carga del inventario (subido por el usuario o el de ejemplo)
# --------------------------------------------------------------------------- #
@st.cache_data(show_spinner=False)
def _carga_ejemplo(clave_cat):
    return carga_inventario(ruta_inventario_ejemplo(), clave_cat)


def obtener_inventario(clave_cat):
    archivo = st.session_state.get("archivo_subido")
    if archivo is not None:
        df = pd.read_excel(archivo)
        inv, faltantes = carga_desde_dataframe(df, clave_cat)
        return inv, faltantes, "tu archivo"
    inv, faltantes = _carga_ejemplo(clave_cat)
    return inv, faltantes, "datos de ejemplo"


# --------------------------------------------------------------------------- #
# Barra lateral: categoria e inventario
# --------------------------------------------------------------------------- #
st.sidebar.title("⚙️ Configuración")

clave_cat = st.sidebar.selectbox(
    "Categoría de producto",
    options=list(CATEGORIAS.keys()),
    format_func=lambda k: CATEGORIAS[k].nombre,
)
cat = categoria(clave_cat)

st.sidebar.markdown("---")
st.sidebar.subheader("Inventario")
subido = st.sidebar.file_uploader(
    "Cargar inventario (.xlsx)", type=["xlsx"],
    help="Si no cargas nada, se usan datos de ejemplo para probar.")
if subido is not None:
    st.session_state["archivo_subido"] = subido

inventario, faltantes, fuente = obtener_inventario(clave_cat)
st.sidebar.caption(f"Usando **{fuente}** — {len(inventario)} productos.")
if faltantes:
    st.sidebar.warning("Faltan columnas: " + ", ".join(faltantes))


# --------------------------------------------------------------------------- #
# Cabecera
# --------------------------------------------------------------------------- #
st.title("🛰️ Cotizador / Homologador")
st.caption(
    "Ingresa lo que pide el cliente y encuentra los códigos idénticos, "
    "superiores o cercanos de tu inventario.  ·  "
    f"Categoría: **{cat.nombre}**  ·  v{__version__}")


# --------------------------------------------------------------------------- #
# Formulario de busqueda (generado dinamicamente desde el esquema)
# --------------------------------------------------------------------------- #
st.subheader("1. Características que busca el cliente")
st.caption("Rellena solo lo que importa. Lo que dejes vacío no se tiene en cuenta.")

criterios = {}
with st.form("busqueda"):
    cols = st.columns(3)
    for i, attr in enumerate(cat.atributos):
        col = cols[i % 3]
        with col:
            if attr.tipo == "categorico":
                val = st.selectbox(attr.etiqueta, ("(cualquiera)",) + attr.opciones,
                                   help=attr.ayuda)
                if val != "(cualquiera)":
                    criterios[attr.clave] = val
            elif attr.tipo == "booleano":
                val = st.selectbox(attr.etiqueta, ("(cualquiera)", "Sí lo necesita"),
                                   help=attr.ayuda)
                if val == "Sí lo necesita":
                    criterios[attr.clave] = True
            else:  # numerico
                etiqueta = f"{attr.etiqueta}" + (f" ({attr.unidad})" if attr.unidad else "")
                val = st.number_input(etiqueta, min_value=0.0, value=0.0, step=0.1,
                                      help=attr.ayuda, format="%g")
                if val and val > 0:
                    criterios[attr.clave] = val
    buscar = st.form_submit_button("🔍 Buscar equivalencias", use_container_width=True)


# --------------------------------------------------------------------------- #
# Resultados
# --------------------------------------------------------------------------- #
if buscar:
    if not criterios:
        st.info("Ingresa al menos una característica para buscar.")
        st.stop()

    resultados = homologa(cat, criterios, inventario)
    visibles = [r for r in resultados if r.clase != ALTERNATIVA] or resultados[:5]

    st.subheader("2. Resultados sugeridos")
    resumen = {c: 0 for c in (IDENTICO, SUPERIOR, CERCANO, ALTERNATIVA)}
    for r in resultados:
        resumen[r.clase] += 1
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🟢 Idénticos", resumen[IDENTICO])
    c2.metric("🔵 Superiores", resumen[SUPERIOR])
    c3.metric("🟡 Cercanos", resumen[CERCANO])
    c4.metric("⚪ Alternativas", resumen[ALTERNATIVA])

    for r in visibles:
        f = r.fila
        titulo = (f"{COLOR_CLASE.get(r.clase, '')} **{r.clase}** · "
                  f"`{f.get('codigo')}` — {f.get('marca')} {f.get('modelo','')}  "
                  f"· {r.puntaje:.0f}/100")
        with st.expander(titulo, expanded=(r.clase in (IDENTICO, SUPERIOR))):
            izq, der = st.columns([2, 1])
            with izq:
                st.markdown("**Comparativa con lo solicitado:**")
                filas = [{
                    "Característica": d.etiqueta,
                    "Solicitado": _fmt_valor(d.solicitado),
                    "Este producto": d.nota,
                    "Estado": _icono_estado(d.estado),
                } for d in r.detalles]
                st.dataframe(pd.DataFrame(filas), hide_index=True,
                             use_container_width=True)
            with der:
                precio = f.get("precio")
                st.metric("Precio", f"${precio:,.0f}" if precio else "—")
                st.metric("Stock", f.get("stock", "—"))

    st.markdown("---")
    df_export = pd.DataFrame([{
        "clase": r.clase, "puntaje": r.puntaje, "codigo": r.fila.get("codigo"),
        "marca": r.fila.get("marca"), "modelo": r.fila.get("modelo"),
        "precio": r.fila.get("precio"), "stock": r.fila.get("stock"),
    } for r in resultados])
    st.download_button("⬇️ Descargar resultados (CSV)",
                       df_export.to_csv(index=False).encode("utf-8"),
                       file_name="homologacion.csv", mime="text/csv")
else:
    st.info("Completa el formulario y pulsa **Buscar equivalencias**.")
