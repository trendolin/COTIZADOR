# COTIZADOR / Homologador de productos

Herramienta de apoyo para **cotizar y homologar** productos de redes y seguridad
electrónica (Dahua, Cudy, VCP equipos activos).

El equipo comercial ingresa las características del equipo que pide un cliente y
la herramienta devuelve los productos del inventario que son:

| | Significado |
|---|---|
| 🟢 **Idéntico** | Cumple exactamente todo lo solicitado |
| 🔵 **Superior** | Cumple todo y además mejora en alguna característica |
| 🟡 **Cercano** | Cumple la mayoría; algo queda por debajo |
| ⚪ **Alternativa** | Coincide poco; última opción |

Cada resultado muestra el **puntaje (0–100)**, el **detalle comparativo** por
característica y los datos comerciales (precio, stock), listos para cotizar.

---

## 🚀 Cómo ejecutarla

```bash
pip install -r requirements.txt
streamlit run app.py
```

Se abre en el navegador. Sin cargar nada, usa **datos de ejemplo** para que la
pruebes de inmediato. Para usar tu inventario real, súbelo desde la barra
lateral (formato `.xlsx`).

---

## 📦 Cargar tu inventario real

1. Toma la plantilla `data/plantilla_inventario.xlsx` (ya trae los encabezados).
2. Rellena una fila por producto. Columnas:
   - **Comerciales:** `codigo`, `marca`, `modelo`, `categoria`, `precio`, `stock`
   - **Técnicas (cámara IP):** `forma`, `resolucion_mp`, `lente_mm`,
     `ir_distancia_m`, `ip_rating`, `poe`, `audio`, `ranura_sd`, `wdr`, `ia`
3. Súbelo desde la app. Los valores se interpretan con tolerancia: `"4 MP"`,
   `"IP67"`, `"Sí"`, `"PoE 802.3af"`, etc. se entienden automáticamente.

> Los datos de las fichas técnicas (PDF) se vacían a estas columnas. Más
> adelante se puede automatizar la extracción desde los PDF de cada fabricante.

---

## 🧱 Estructura del proyecto

```
COTIZADOR/
├── app.py                  # Interfaz web (Streamlit)
├── cotizador/
│   ├── esquema.py          # Categorías y atributos (el "cerebro" configurable)
│   ├── normalizacion.py    # Limpia "4 MP", "IP67", "Sí"... a valores comparables
│   ├── carga.py            # Lee el inventario desde Excel
│   └── matching.py         # Motor de homologación (idéntico/superior/cercano)
├── data/
│   ├── generar_datos.py    # Genera ejemplo + plantilla
│   ├── inventario_ejemplo.xlsx
│   └── plantilla_inventario.xlsx
├── tests/
│   └── test_matching.py    # Pruebas del motor
└── requirements.txt
```

### Diseño basado en esquema

Todo el comportamiento (formulario, normalización y matching) se genera a partir
de `cotizador/esquema.py`. **Para añadir una categoría nueva** (switches, NVR,
routers...) basta con declarar sus atributos ahí; no hay que tocar el resto.

---

## ✅ Pruebas

```bash
python tests/test_matching.py
```

---

## 🗺️ Hoja de ruta

- [x] **Fase 1 — MVP:** motor de homologación + interfaz web + 1 categoría
      (cámaras IP) con datos de ejemplo.  ← *estás aquí*
- [ ] **Fase 2 — Datos reales:** cargar inventario y fichas técnicas reales de
      Dahua / Cudy / VCP; afinar pesos y umbrales con casos reales.
- [ ] **Fase 3 — Más categorías:** switches, NVR/DVR, routers, etc.
- [ ] **Fase 4 — Extracción de PDF:** leer fichas técnicas automáticamente.
- [ ] **Fase 5 — Lanzamiento:** desplegar en la nube y dar acceso al equipo.
```

> Nota: el inventario y precios de ejemplo son ilustrativos, no son una lista
> de precios real.
