import streamlit as st
import pandas as pd
import numpy as np
import json
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ============================================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================================
st.set_page_config(
    page_title="Metso | Panel de Confiabilidad - Bombas de Proceso",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# ESTILOS CSS CORPORATIVOS
# ============================================================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    :root {
        --bg-base: #0a0c10;
        --bg-panel: #12151b;
        --bg-panel-alt: #171b22;
        --border-hairline: #242933;
        --text-primary: #edf0f4;
        --text-secondary: #8b93a3;
        --text-tertiary: #565f6d;
        --accent-red: #e0342b;
        --accent-red-bright: #ff4d43;
        --accent-amber: #f5a623;
        --accent-green: #34d399;
        --accent-cyan: #38bdf8;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {background: transparent;}

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .stApp {
        background-color: var(--bg-base);
        background-image:
            linear-gradient(rgba(255,255,255,0.025) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.025) 1px, transparent 1px);
        background-size: 34px 34px;
    }
    .stApp p, .stApp span, .stApp label, .stMarkdown, .stCaption { color: var(--text-primary); }

    /* ---------- CONSOLE HEADER ---------- */
    .console-header {
        background: linear-gradient(180deg, var(--bg-panel) 0%, var(--bg-base) 100%);
        border: 1px solid var(--border-hairline);
        border-left: 3px solid var(--accent-red);
        border-radius: 6px;
        padding: 18px 28px;
        margin-bottom: 26px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        position: relative;
    }
    .console-header::before, .console-header::after {
        content: ""; position: absolute; width: 10px; height: 10px; opacity: .9;
    }
    .console-header::before { top: -1px; left: -1px; border-top: 2px solid var(--accent-red-bright); border-left: 2px solid var(--accent-red-bright); }
    .console-header::after { bottom: -1px; right: -1px; border-bottom: 2px solid var(--accent-red-bright); border-right: 2px solid var(--accent-red-bright); }

    .console-header .brand-block { display: flex; align-items: center; gap: 16px; }
    .console-header .brand-mark {
        font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 21px;
        color: var(--text-primary); letter-spacing: 2.5px; text-transform: uppercase;
        border: 1px solid var(--accent-red); padding: 6px 12px; border-radius: 4px;
    }
    .console-header .eyebrow {
        font-family: 'JetBrains Mono', monospace; font-size: 10.5px; letter-spacing: 2px;
        color: var(--accent-red-bright); text-transform: uppercase; margin: 0 0 4px 0; font-weight: 600;
    }
    .console-header .subtitle { font-size: 13px; color: var(--text-secondary); font-weight: 500; margin: 0; }
    .console-header .status-block { text-align: right; font-family: 'JetBrains Mono', monospace; font-size: 11px; color: var(--text-secondary); }
    .console-header .status-block b { color: var(--text-primary); font-size: 13px; font-weight: 600; }
    .live-dot {
        display: inline-block; width: 7px; height: 7px; border-radius: 50%;
        background: var(--accent-green); margin-right: 6px;
        animation: pulse-dot 2s infinite;
    }
    @keyframes pulse-dot {
        0% { box-shadow: 0 0 0 0 rgba(52,211,153,0.55); }
        70% { box-shadow: 0 0 0 6px rgba(52,211,153,0); }
        100% { box-shadow: 0 0 0 0 rgba(52,211,153,0); }
    }

    /* ---------- PANEL TITLES (sección con numeración de canal) ---------- */
    .panel-title-block { margin-top: 6px; margin-bottom: 2px; }
    .panel-number {
        font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 2px;
        color: var(--accent-red-bright); text-transform: uppercase; font-weight: 600; display: block;
        margin-bottom: 2px;
    }
    .panel-title-block h3 { margin-top: 0 !important; }

    /* ---------- KPI CARDS ---------- */
    div[data-testid="stMetric"] {
        background-color: var(--bg-panel);
        border: 1px solid var(--border-hairline);
        padding: 18px 20px;
        border-radius: 6px;
        border-left: 3px solid var(--accent-red);
        position: relative;
        transition: transform .18s ease, border-color .18s ease;
    }
    div[data-testid="stMetric"]::after {
        content: ""; position: absolute; top: -1px; right: -1px; width: 9px; height: 9px;
        border-top: 1.5px solid var(--text-tertiary); border-right: 1.5px solid var(--text-tertiary);
    }
    div[data-testid="stMetric"]:hover { transform: translateY(-2px); border-left-color: var(--accent-red-bright); }
    div[data-testid="stMetricLabel"] p {
        font-family: 'JetBrains Mono', monospace !important; font-size: 11px !important; color: var(--text-secondary) !important;
        font-weight: 600 !important; text-transform: uppercase; letter-spacing: 1px;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'Space Grotesk', sans-serif; font-size: 25px; color: var(--text-primary); font-weight: 700;
    }
    div[data-testid="stMetricDelta"] { font-family: 'JetBrains Mono', monospace; font-size: 12px; }

    /* ---------- ALERT BANNER ---------- */
    .alert-banner {
        padding: 13px 18px; border-radius: 6px; margin-bottom: 16px;
        font-weight: 500; font-size: 13.5px; display: flex; align-items: center; gap: 10px;
    }
    .alert-critical { background: rgba(224,52,43,0.10); border-left: 3px solid var(--accent-red-bright); color: #ff9c96; }
    .alert-warning  { background: rgba(245,166,35,0.10); border-left: 3px solid var(--accent-amber); color: #ffcf7a; }
    .alert-ok       { background: rgba(52,211,153,0.09); border-left: 3px solid var(--accent-green); color: #7ce8bd; }

    /* ---------- SECTION TITLES ---------- */
    h3 {
        font-family: 'Space Grotesk', sans-serif !important; color: var(--text-primary) !important;
        border-bottom: 1px solid var(--border-hairline); padding-bottom: 8px; margin-top: 4px; font-weight: 600 !important;
        letter-spacing: .3px;
    }
    h4, h5 { font-family: 'Space Grotesk', sans-serif !important; color: var(--text-primary) !important; }
    .section-caption {
        color: var(--text-secondary); font-size: 12.5px; margin-top: -8px; margin-bottom: 14px;
        font-family: 'JetBrains Mono', monospace; letter-spacing: .2px;
    }

    /* ---------- SIDEBAR ---------- */
    section[data-testid="stSidebar"] { background-color: var(--bg-panel); border-right: 1px solid var(--border-hairline); }
    section[data-testid="stSidebar"] p { color: var(--text-primary); }
    section[data-testid="stSidebar"] span { color: var(--text-primary); }
    section[data-testid="stSidebar"] label { color: var(--text-primary); }
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 { color: var(--text-primary); font-family: 'Space Grotesk', sans-serif; }
    section[data-testid="stSidebar"] .stSelectbox label {
        color: var(--text-secondary) !important; font-family: 'JetBrains Mono', monospace !important;
        font-size: 10.5px !important; letter-spacing: 1.2px; text-transform: uppercase; font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: var(--bg-panel-alt) !important; border-color: var(--border-hairline) !important;
        border-radius: 4px !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] * {
        color: var(--text-primary) !important; font-family: 'JetBrains Mono', monospace !important; font-size: 13px !important;
    }
    div[data-baseweb="popover"] div[data-baseweb="menu"] { background-color: var(--bg-panel-alt) !important; border: 1px solid var(--border-hairline) !important; }
    div[data-baseweb="popover"] div[data-baseweb="menu"] li,
    div[data-baseweb="popover"] div[data-baseweb="menu"] li * {
        color: var(--text-primary) !important; font-family: 'JetBrains Mono', monospace !important; font-size: 13px !important;
    }
    div[data-baseweb="popover"] div[data-baseweb="menu"] li:hover { background-color: rgba(224,52,43,0.14) !important; }

    .sidebar-brand {
        font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 19px; letter-spacing: 2.5px;
        color: var(--text-primary); border: 1px solid var(--accent-red); border-radius: 4px; padding: 10px 14px;
        text-align: center; position: relative; margin-bottom: 4px;
    }
    .sidebar-brand::before, .sidebar-brand::after { content: ""; position: absolute; width: 8px; height: 8px; }
    .sidebar-brand::before { top: -1px; left: -1px; border-top: 2px solid var(--accent-red-bright); border-left: 2px solid var(--accent-red-bright); }
    .sidebar-brand::after { bottom: -1px; right: -1px; border-bottom: 2px solid var(--accent-red-bright); border-right: 2px solid var(--accent-red-bright); }
    .sidebar-tag {
        font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--text-tertiary); letter-spacing: 1.5px;
        text-align: center; text-transform: uppercase; margin-bottom: 16px;
    }
    section[data-testid="stSidebar"] hr { border-color: var(--border-hairline); }
    section[data-testid="stSidebar"] .stCaption, section[data-testid="stSidebar"] small {
        font-family: 'JetBrains Mono', monospace !important; font-size: 11px !important; color: var(--text-secondary) !important;
    }

    /* ---------- TABS ---------- */
    div[data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid var(--border-hairline); }
    button[data-baseweb="tab"] {
        font-family: 'JetBrains Mono', monospace; font-weight: 600; font-size: 12px;
        letter-spacing: .6px; text-transform: uppercase; color: var(--text-secondary) !important;
        background: transparent; border-radius: 4px 4px 0 0;
    }
    button[data-baseweb="tab"][aria-selected="true"] { color: var(--text-primary) !important; }
    div[data-baseweb="tab-highlight"] { background-color: var(--accent-red-bright) !important; height: 2px !important; }

    /* ---------- STATUS PILL ---------- */
    .status-pill {
        display: inline-block; padding: 3px 10px; border-radius: 3px; font-size: 11px; font-weight: 700;
        font-family: 'JetBrains Mono', monospace; letter-spacing: .5px;
    }

    /* ---------- DATAFRAME WRAPPER ---------- */
    div[data-testid="stDataFrame"] { border: 1px solid var(--border-hairline); border-radius: 6px; overflow: hidden; }

    /* ---------- GENERAL ---------- */
    .stCaption, small { color: var(--text-secondary) !important; }
    hr { border-color: var(--border-hairline) !important; }
    div[data-testid="stDownloadButton"] button {
        background-color: var(--bg-panel-alt); border: 1px solid var(--accent-red); color: var(--text-primary);
        font-family: 'JetBrains Mono', monospace; font-weight: 600; letter-spacing: .5px;
    }
    div[data-testid="stDownloadButton"] button:hover { background-color: var(--accent-red); border-color: var(--accent-red); }
    </style>
""", unsafe_allow_html=True)

# ============================================================
# HEADER
# ============================================================
ahora = datetime.now().strftime("%d/%m/%Y · %H:%M")
st.markdown(f"""
    <div class="console-header">
        <div class="brand-block">
            <div class="brand-mark">METSO</div>
            <div class="brand-copy">
                <p class="eyebrow">Confiabilidad · Sistemas de Bombeo</p>
                <p class="subtitle">Panel Analítico Predictivo — Monitoreo de Planta en Tiempo Real</p>
            </div>
        </div>
        <div class="status-block">
            <span class="live-dot"></span>ENLACE ACTIVO<br>
            <b>{ahora}</b>
        </div>
    </div>
""", unsafe_allow_html=True)

# ============================================================
# CONEXIÓN A GOOGLE SHEETS
# ============================================================
URL_GOOGLE_SHEETS = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTT7CR1zwljPuuAFVICpt9-rC1cJ_n7ofJxByb0J6ozCiz91tgSj9Vrg6vgtr9LTv4Y0Ps8FF7Yu79I/pub?gid=0&single=true&output=csv"

LIMITE_TEMP_CRITICO = 120
LIMITE_TEMP_ALERTA = 100

# Rango físicamente plausible para la temperatura de un palier de bomba.
# Cualquier lectura fuera de este rango se trata como dato sospechoso
# (error de digitación / campo mal mapeado en el JSON) y se excluye de
# cálculos, alertas y gráficos en lugar de mostrarse como si fuera real.
LIMITE_TEMP_SOSPECHOSA_MIN = -10
LIMITE_TEMP_SOSPECHOSA_MAX = 200

# Umbral (en mm) para considerar que un salto hacia arriba en el GAP es
# un "ajuste" (regulación/cambio de empaquetadura) y no ruido de lectura.
UMBRAL_AJUSTE_GAP_MM = 0.3

@st.cache_data(ttl=60)
def cargar_datos():
    try:
        df = pd.read_csv(URL_GOOGLE_SHEETS)
        df.columns = df.columns.str.strip()

        datos_procesados = []

        for _, row in df.iterrows():
            fecha = row['Fecha']
            inspector = row['Inspector']

            if 'Datos Internos' not in df.columns:
                continue
            datos_brutos = str(row['Datos Internos'])

            if '{' in datos_brutos:
                diccionario_equipos = json.loads(datos_brutos)
                for tag_bomba, mediciones in diccionario_equipos.items():
                    if '-PU-' in tag_bomba.upper():
                        mediciones = dict(mediciones)
                        mediciones['TAG'] = tag_bomba
                        mediciones['Fecha'] = fecha
                        mediciones['Inspector'] = inspector

                        if tag_bomba.startswith('3340'): mediciones['Área'] = 'CPF (3340)'
                        elif tag_bomba.startswith('3310'): mediciones['Área'] = 'Flotación (3310)'
                        elif tag_bomba.startswith('3320'): mediciones['Área'] = 'Remolienda (3320)'
                        elif tag_bomba.startswith('3720') or tag_bomba.startswith('3710'): mediciones['Área'] = 'PTAR (3720)'
                        else: mediciones['Área'] = 'Otras Bombas'

                        datos_procesados.append(mediciones)

        df_limpio = pd.DataFrame(datos_procesados)
        if not df_limpio.empty:
            df_limpio['Fecha'] = pd.to_datetime(df_limpio['Fecha'], errors='coerce')
        return df_limpio

    except Exception as e:
        st.error(f"⚠️ Error conectando a los datos. Detalles: {e}")
        return pd.DataFrame()


def aplicar_estilo_celda(styler, funcion, **kwargs):
    """Compatibilidad entre versiones de pandas: usa Styler.map (>=2.1)
    y cae a Styler.applymap si no está disponible (versiones antiguas)."""
    if hasattr(styler, "map"):
        return styler.map(funcion, **kwargs)
    return styler.applymap(funcion, **kwargs)


def estado_pill(valor):
    """Devuelve HTML de una pastilla de color según el estado."""
    colores = {
        "C": ("rgba(52,211,153,0.16)", "#6ee7b7"),
        "NC": ("rgba(224,52,43,0.18)", "#ff9c96"),
        "RS": ("rgba(245,166,35,0.16)", "#ffcf7a"),
    }
    bg, fg = colores.get(valor, ("rgba(139,147,163,0.16)", "#8b93a3"))
    texto = valor if pd.notna(valor) else "S/D"
    return f'<span class="status-pill" style="background-color:{bg}; color:{fg};">{texto}</span>'


def evaluar_temperatura(valor_crudo):
    """
    Convierte un valor crudo de temperatura y lo valida contra un rango
    físicamente plausible. Devuelve (valor_limpio, es_sospechoso):
      - Si no es numérico: (None, False)
      - Si es numérico pero fuera de rango: (None, True) -> se descarta
      - Si es válido: (valor, False)
    """
    try:
        v = float(valor_crudo)
    except (TypeError, ValueError):
        return None, False
    if v > LIMITE_TEMP_SOSPECHOSA_MAX or v < LIMITE_TEMP_SOSPECHOSA_MIN:
        return None, True
    return v, False


def limpiar_columna_temperatura(serie):
    """Versión vectorizada de evaluar_temperatura para una columna completa.
    Devuelve (serie_limpia, n_valores_sospechosos_excluidos)."""
    serie_num = pd.to_numeric(serie, errors='coerce')
    mask_sospechoso = serie_num.notna() & (
        (serie_num > LIMITE_TEMP_SOSPECHOSA_MAX) | (serie_num < LIMITE_TEMP_SOSPECHOSA_MIN)
    )
    n_sospechosos = int(mask_sospechoso.sum())
    serie_limpia = serie_num.where(~mask_sospechoso)
    return serie_limpia, n_sospechosos


def calcular_mtbf_mttr(df_equipo, col_estado='estopas'):
    """
    Estima MTBF y MTTR usando el historial de inspecciones como proxy,
    ya que no se cuenta con órdenes de trabajo con hora de inicio/fin de reparación.

    - 'Falla' = una inspección registrada como 'NC' (No Conforme).
    - MTBF = tiempo promedio (días) entre fallas consecutivas.
    - MTTR = tiempo promedio (días) entre una falla ('NC') y la siguiente
             inspección donde el equipo vuelve a estar 'Conforme' ('C').

    Es una aproximación basada en frecuencia de inspección, no en tiempos
    reales de intervención. Requiere al menos 2 eventos NC para MTBF.
    """
    if col_estado not in df_equipo.columns:
        return None

    eventos = df_equipo[['Fecha', col_estado]].dropna().sort_values('Fecha').reset_index(drop=True)
    if eventos.empty:
        return None

    fechas_falla = eventos.loc[eventos[col_estado] == 'NC', 'Fecha'].tolist()
    n_fallas = len(fechas_falla)

    mtbf = None
    if n_fallas >= 2:
        diffs = [(fechas_falla[i] - fechas_falla[i - 1]).days for i in range(1, n_fallas)]
        diffs = [d for d in diffs if d > 0]
        if diffs:
            mtbf = sum(diffs) / len(diffs)

    tiempos_reparacion = []
    for fecha_falla in fechas_falla:
        posteriores = eventos[(eventos['Fecha'] > fecha_falla) & (eventos[col_estado] == 'C')]
        if not posteriores.empty:
            fecha_resuelto = posteriores.iloc[0]['Fecha']
            dias = (fecha_resuelto - fecha_falla).days
            if dias >= 0:
                tiempos_reparacion.append(dias)

    mttr = sum(tiempos_reparacion) / len(tiempos_reparacion) if tiempos_reparacion else None

    return {
        "mtbf": mtbf,
        "mttr": mttr,
        "n_fallas": n_fallas,
        "n_reparaciones_detectadas": len(tiempos_reparacion),
        "fechas_falla": fechas_falla,
    }


def predecir_vida_util_estopas(df_equipo, col_gap='gap'):
    """
    Ajusta una regresión lineal simple (mm de GAP vs. días) sobre el
    historial del equipo para proyectar cuándo el GAP llegaría a 0 mm,
    momento en que se recomienda el cambio de empaquetaduras.

    Requiere al menos 3 lecturas numéricas y una tendencia decreciente.
    Es una proyección lineal simple; no reemplaza el criterio del inspector.

    IMPORTANTE: para que la proyección sea correcta, el `df_equipo` que se
    pase aquí debe corresponder a UN SOLO tramo de desgaste (es decir, sin
    ajustes/regulaciones de por medio). Si se mezclan tramos con distintos
    "reinicios" de GAP, la pendiente calculada no representa una tasa de
    desgaste real. Usa `detectar_segmentos_gap` para obtener el tramo
    vigente antes de llamar a esta función.
    """
    if col_gap not in df_equipo.columns:
        return None

    datos = df_equipo[['Fecha', col_gap]].copy()
    datos[col_gap] = pd.to_numeric(datos[col_gap], errors='coerce')
    datos = datos.dropna().sort_values('Fecha')

    if len(datos) < 3:
        return None

    fecha_inicio = datos['Fecha'].min()
    x = (datos['Fecha'] - fecha_inicio).dt.days.values.astype(float)
    y = datos[col_gap].values.astype(float)

    if np.all(x == x[0]):
        return None

    pendiente, intercepto = np.polyfit(x, y, 1)

    if pendiente >= 0:
        return {"tendencia_decreciente": False, "tasa_mm_dia": pendiente}

    dias_hasta_cero = -intercepto / pendiente
    dias_restantes = dias_hasta_cero - x[-1]
    fecha_estimada = fecha_inicio + timedelta(days=float(dias_hasta_cero))

    return {
        "tendencia_decreciente": True,
        "tasa_mm_dia": pendiente,
        "dias_restantes": dias_restantes,
        "fecha_estimada": fecha_estimada,
    }


def detectar_segmentos_gap(df_equipo, col_gap='gap', umbral_ajuste=UMBRAL_AJUSTE_GAP_MM):
    """
    Divide el historial de GAP de un equipo en "tramos" de desgaste,
    separados por eventos de AJUSTE (regulación o cambio de empaquetadura).

    Un ajuste se detecta cuando el GAP sube respecto a la lectura anterior
    en más de `umbral_ajuste` mm — eso indica que un mantenedor reguló o
    cambió las estopas, así que el desgaste "empieza de nuevo" desde ahí.

    Devuelve:
      - segmentos: lista de dicts, uno por tramo, cada uno con sus propias
        fechas/valores y su propia tasa de desgaste (mm/día) ajustada solo
        con los datos de ese tramo. El último elemento de la lista es
        siempre el tramo VIGENTE (el más reciente).
      - fechas_ajuste: lista de fechas donde se detectó un ajuste, para
        marcarlas en el gráfico.
    """
    if col_gap not in df_equipo.columns:
        return [], []

    datos = df_equipo[['Fecha', col_gap]].copy()
    datos[col_gap] = pd.to_numeric(datos[col_gap], errors='coerce')
    datos = datos.dropna().sort_values('Fecha').reset_index(drop=True)

    if datos.empty:
        return [], []

    fechas_ajuste = []
    ids_segmento = [0] * len(datos)
    seg_actual = 0
    for i in range(1, len(datos)):
        diferencia = datos.loc[i, col_gap] - datos.loc[i - 1, col_gap]
        if diferencia > umbral_ajuste:
            seg_actual += 1
            fechas_ajuste.append(datos.loc[i, 'Fecha'])
        ids_segmento[i] = seg_actual
    datos['segmento'] = ids_segmento

    segmentos = []
    for seg_id, grupo in datos.groupby('segmento'):
        grupo = grupo.sort_values('Fecha').reset_index(drop=True)
        seg_info = {
            "segmento": int(seg_id),
            "fecha_inicio": grupo['Fecha'].iloc[0],
            "fecha_fin": grupo['Fecha'].iloc[-1],
            "n_lecturas": len(grupo),
            "gap_inicial": float(grupo[col_gap].iloc[0]),
            "gap_final": float(grupo[col_gap].iloc[-1]),
            "datos": grupo[['Fecha', col_gap]],
            "tasa_mm_dia": None,
            "tendencia_decreciente": False,
        }
        if len(grupo) >= 2:
            fecha_base = grupo['Fecha'].iloc[0]
            x = (grupo['Fecha'] - fecha_base).dt.days.values.astype(float)
            y = grupo[col_gap].values.astype(float)
            if not np.all(x == x[0]):
                pendiente, _ = np.polyfit(x, y, 1)
                seg_info["tasa_mm_dia"] = float(pendiente)
                seg_info["tendencia_decreciente"] = pendiente < 0
        segmentos.append(seg_info)

    return segmentos, fechas_ajuste


def panel_title(numero, icono, titulo):
    """Encabezado de sección con numeración de canal, al estilo panel de instrumentación."""
    st.markdown(
        f'<div class="panel-title-block"><span class="panel-number">PANEL {numero}</span>'
        f'<h3>{icono} {titulo}</h3></div>',
        unsafe_allow_html=True
    )


def construir_resumen_planta(df_completo):
    """Última lectura de cada equipo de toda la planta, con su severidad."""
    cols_temp_disponibles = [c for c in ['t1', 't2', 't3', 't4'] if c in df_completo.columns]

    ultimos = (
        df_completo.sort_values('Fecha')
        .groupby(['Área', 'TAG'], as_index=False)
        .last()
    )

    total_sospechosos = 0
    for col in cols_temp_disponibles:
        ultimos[col], n_sosp = limpiar_columna_temperatura(ultimos[col])
        total_sospechosos += n_sosp

    ultimos['Temp_Máx'] = ultimos[cols_temp_disponibles].max(axis=1) if cols_temp_disponibles else None

    col_estado_principal = None
    for candidato in ['estopas', 'sello_la', 'fuga_testigos']:
        if candidato in ultimos.columns:
            col_estado_principal = candidato
            break

    def severidad(row):
        temp = row.get('Temp_Máx')
        estado = row.get(col_estado_principal) if col_estado_principal else None
        if (pd.notna(temp) and temp >= LIMITE_TEMP_CRITICO) or estado == 'NC':
            return 2  # crítico
        if (pd.notna(temp) and temp >= LIMITE_TEMP_ALERTA) or estado == 'RS':
            return 1  # atención
        return 0  # ok

    ultimos['Severidad'] = ultimos.apply(severidad, axis=1)
    mapa_semaforo = {2: '🔴 Crítico', 1: '🟡 Atención', 0: '🟢 OK'}
    ultimos['Semáforo'] = ultimos['Severidad'].map(mapa_semaforo)

    return ultimos, col_estado_principal, total_sospechosos


df = cargar_datos()

if df.empty:
    st.warning("Esperando datos... Ingresa algunos reportes desde la aplicación móvil para ver las gráficas.")
    st.stop()

# ============================================================
# SIDEBAR — FILTROS
# ============================================================
try:
    st.sidebar.image("logo-metso.png", width=140)
except Exception:
    st.sidebar.markdown('<div class="sidebar-brand">METSO</div>', unsafe_allow_html=True)
st.sidebar.markdown('<p class="sidebar-tag">Consola de Confiabilidad</p>', unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.header("🔎 Filtros de Búsqueda")

lista_areas = sorted(df['Área'].unique())
area_seleccionada = st.sidebar.selectbox("Área de Planta", lista_areas)
df_area = df[df['Área'] == area_seleccionada]

lista_bombas = sorted(df_area['TAG'].unique())
bomba_seleccionada = st.sidebar.selectbox("Equipo (TAG)", lista_bombas)

df_filtrado = df_area[df_area['TAG'] == bomba_seleccionada].sort_values(by='Fecha')

st.sidebar.markdown("---")
st.sidebar.caption(f"📅 Registros del equipo: **{len(df_filtrado)}**")
st.sidebar.caption(f"🏭 Equipos totales en {area_seleccionada}: **{len(lista_bombas)}**")
st.sidebar.caption(f"📡 Fuente: Google Sheets (auto-refresh 60s)")

# ============================================================
# CÁLCULOS PRINCIPALES
# ============================================================
ultimo_registro = df_filtrado.iloc[-1]
es_ptar = '3720' in bomba_seleccionada or '3710' in bomba_seleccionada

def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

t1_actual, t1_sospechoso = evaluar_temperatura(ultimo_registro.get('t1'))

# Alerta de temperatura
if t1_sospechoso:
    st.markdown(f'<div class="alert-banner alert-warning">⚠️ DATO SOSPECHOSO — la última lectura de T1 de {bomba_seleccionada} está fuera de un rango físicamente posible y fue excluida de las alertas y gráficos. Verifica el registro en el Sheet.</div>', unsafe_allow_html=True)
elif t1_actual is not None and t1_actual >= LIMITE_TEMP_CRITICO:
    st.markdown(f'<div class="alert-banner alert-critical">🔴 ALERTA CRÍTICA — {bomba_seleccionada} registra {t1_actual}°C, por encima del límite de falla ({LIMITE_TEMP_CRITICO}°C). Se recomienda inspección inmediata.</div>', unsafe_allow_html=True)
elif t1_actual is not None and t1_actual >= LIMITE_TEMP_ALERTA:
    st.markdown(f'<div class="alert-banner alert-warning">🟡 ATENCIÓN — {bomba_seleccionada} registra {t1_actual}°C, acercándose al límite de falla ({LIMITE_TEMP_CRITICO}°C).</div>', unsafe_allow_html=True)
elif t1_actual is not None:
    st.markdown(f'<div class="alert-banner alert-ok">🟢 {bomba_seleccionada} opera dentro de parámetros normales de temperatura.</div>', unsafe_allow_html=True)

# ============================================================
# TABS PRINCIPALES
# ============================================================
tab_planta, tab_resumen, tab_tendencias, tab_confiabilidad, tab_comparativo, tab_historial = st.tabs(
    ["🏭 Vista General de Planta", "📊 Resumen del Equipo", "📈 Tendencias",
     "🩺 Confiabilidad Predictiva", "📐 Comparativo del Área", "📋 Historial de Datos"]
)

# ------------------------------------------------------------
# TAB 0 — VISTA GENERAL DE PLANTA
# ------------------------------------------------------------
with tab_planta:
    panel_title("00", "🏭", "Vista General de Planta")
    st.markdown('<p class="section-caption">Última lectura de todos los equipos de la planta, agrupados por área. Se actualiza automáticamente cada 60 segundos.</p>', unsafe_allow_html=True)

    resumen_planta, col_estado_planta, n_sospechosos_planta = construir_resumen_planta(df)

    if n_sospechosos_planta > 0:
        st.markdown(
            f'<div class="alert-banner alert-warning">⚠️ Se detectaron y excluyeron {n_sospechosos_planta} lectura(s) de temperatura fuera de un rango físicamente posible '
            f'(fuera de {LIMITE_TEMP_SOSPECHOSA_MIN}°C a {LIMITE_TEMP_SOSPECHOSA_MAX}°C). No se usaron para el semáforo, el mapa ni los promedios. Revisa esos registros en el Sheet.</div>',
            unsafe_allow_html=True
        )

    total_equipos = len(resumen_planta)
    n_criticos = int((resumen_planta['Severidad'] == 2).sum())
    n_atencion = int((resumen_planta['Severidad'] == 1).sum())
    n_ok = int((resumen_planta['Severidad'] == 0).sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Equipos Monitoreados", total_equipos)
    c2.metric("🔴 En Estado Crítico", n_criticos)
    c3.metric("🟡 En Atención", n_atencion)
    c4.metric("🟢 Operando OK", n_ok)

    st.markdown("<br>", unsafe_allow_html=True)

    # Treemap: Área > Equipo, coloreado por temperatura máxima
    if 'Temp_Máx' in resumen_planta.columns and resumen_planta['Temp_Máx'].notna().any():
        fig_tree = px.treemap(
            resumen_planta,
            path=[px.Constant("Planta"), 'Área', 'TAG'],
            values=[1] * len(resumen_planta),
            color='Temp_Máx',
            color_continuous_scale=['#22c55e', '#f59e0b', '#cc0000'],
            range_color=[0, max(LIMITE_TEMP_CRITICO + 10, resumen_planta['Temp_Máx'].max())],
            hover_data={'Semáforo': True}
        )
        fig_tree.update_layout(margin=dict(t=10, l=0, r=0, b=0), paper_bgcolor='white')
        fig_tree.update_traces(textinfo="label+text")
        st.plotly_chart(fig_tree, use_container_width=True)
    else:
        st.info("No hay datos de temperatura suficientes para el mapa de planta.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("##### Detalle por equipo")

    cols_temp_disponibles = [c for c in ['t1', 't2', 't3', 't4'] if c in resumen_planta.columns]
    cols_tabla = ['Semáforo', 'Área', 'TAG', 'Fecha'] + cols_temp_disponibles + ['Temp_Máx']
    if col_estado_planta:
        cols_tabla.append(col_estado_planta)
    cols_tabla = [c for c in cols_tabla if c in resumen_planta.columns]

    tabla_planta = resumen_planta.sort_values('Severidad', ascending=False)[cols_tabla]

    def resaltar_temp_planta(val):
        if pd.isna(val):
            return ""
        if val >= LIMITE_TEMP_CRITICO:
            return "background-color: #fee2e2; color: #991b1b; font-weight: 700;"
        if val >= LIMITE_TEMP_ALERTA:
            return "background-color: #fef9c3; color: #854d0e; font-weight: 700;"
        return "background-color: #f0fdf4; color: #166534;"

    columnas_resaltar_planta = [c for c in cols_temp_disponibles + ['Temp_Máx'] if c in tabla_planta.columns]
    formato_numerico_planta = {c: "{:.1f}" for c in columnas_resaltar_planta}
    st.dataframe(
        aplicar_estilo_celda(tabla_planta.style, resaltar_temp_planta, subset=columnas_resaltar_planta)
        .format(formato_numerico_planta, na_rep="–"),
        use_container_width=True,
        hide_index=True
    )

# ------------------------------------------------------------
# TAB 1 — RESUMEN
# ------------------------------------------------------------
with tab_resumen:
    panel_title("01", "📊", f"Última Inspección — {bomba_seleccionada}")
    st.caption(f"Inspector: {ultimo_registro.get('Inspector', 'N/D')}  ·  Fecha: {pd.to_datetime(ultimo_registro['Fecha']).strftime('%d/%m/%Y') if pd.notna(ultimo_registro['Fecha']) else 'N/D'}")

    delta_t1 = None
    if len(df_filtrado) > 1:
        t1_prev, _ = evaluar_temperatura(df_filtrado.iloc[-2].get('t1'))
        if t1_actual is not None and t1_prev is not None:
            diff = round(t1_actual - t1_prev, 1)
            if diff != 0:
                delta_t1 = f"{diff} °C"

    if es_ptar:
        col1, col2, col3 = st.columns(3)
        col1.metric("Temperatura T1", f"{ultimo_registro.get('t1', '--')} °C", delta=delta_t1, delta_color="inverse")
        col2.metric("Presión Descarga", f"{ultimo_registro.get('pres', '--')} PSI")
        estado_sello = ultimo_registro.get('sello_la', ultimo_registro.get('estopas', 'Sin Dato'))
        col3.metric("Estado de Sello Mecánico", estado_sello)
        st.markdown(estado_pill(estado_sello), unsafe_allow_html=True)
    else:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Temperatura T1", f"{ultimo_registro.get('t1', '--')} °C", delta=delta_t1, delta_color="inverse")
        col2.metric("Presión Descarga", f"{ultimo_registro.get('pres', '--')} PSI")

        gap_val = ultimo_registro.get('gap', 'N/A')
        delta_gap = None
        if gap_val != 'N/A' and len(df_filtrado) > 1:
            gap_actual = num(gap_val)
            gap_anterior = num(df_filtrado.iloc[-2].get('gap'))
            if gap_actual is not None and gap_anterior is not None:
                diferencia = round(gap_actual - gap_anterior, 2)
                if diferencia != 0:
                    delta_gap = f"{diferencia} mm"

        col3.metric("GAP Estopas", f"{gap_val} mm" if gap_val != 'N/A' else "No Aplica", delta=delta_gap, delta_color="inverse")

        estado_estopas = ultimo_registro.get('estopas', 'Sin Dato')
        col4.metric("Estado de Estopas", estado_estopas)
        st.markdown(estado_pill(estado_estopas), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("⚠️ Análisis de Componentes Observados")
    st.markdown('<p class="section-caption">Frecuencia histórica de estados registrados para este equipo (C = Conforme, NC = No Conforme, RS = Requiere Seguimiento)</p>', unsafe_allow_html=True)

    cols_estados = [c for c in ['estopas', 'fuga_testigos', 'sello_la'] if c in df_filtrado.columns]
    if cols_estados:
        conteo_estados = df_filtrado[cols_estados].apply(pd.Series.value_counts).fillna(0).astype(int)
        if conteo_estados.empty:
            st.info("No hay datos de estados registrados para esta bomba.")
        else:
            st.dataframe(conteo_estados.style.highlight_max(axis=0, color='#fef2f2'), use_container_width=True)
    else:
        st.info("No hay datos de estados registrados para esta bomba.")

# ------------------------------------------------------------
# TAB 2 — TENDENCIAS
# ------------------------------------------------------------
with tab_tendencias:
    panel_title("02", "📈", "Tendencia Térmica de Palieres")
    columnas_temp = [c for c in ['Fecha', 't1', 't2', 't3', 't4'] if c in df_filtrado.columns]

    if len(columnas_temp) > 1:
        df_temp = df_filtrado[columnas_temp].copy()
        n_sospechosos_tendencia = 0
        for col in columnas_temp[1:]:
            df_temp[col], n_sosp = limpiar_columna_temperatura(df_temp[col])
            n_sospechosos_tendencia += n_sosp

        if n_sospechosos_tendencia > 0:
            st.markdown(
                f'<div class="alert-banner alert-warning">⚠️ Se excluyeron {n_sospechosos_tendencia} lectura(s) de temperatura fuera de rango físicamente posible en este equipo. No se grafican.</div>',
                unsafe_allow_html=True
            )

        fig_temp = px.line(df_temp, x='Fecha', y=columnas_temp[1:], markers=True)
        fig_temp.update_layout(
            plot_bgcolor='white', paper_bgcolor='white', font=dict(color='#333333'),
            xaxis=dict(showgrid=True, gridcolor='#f0f0f0', title='Fecha de Inspección'),
            yaxis=dict(showgrid=True, gridcolor='#f0f0f0', title='Temperatura (°C)'),
            legend_title_text='Puntos de Medición', hovermode="x unified",
            margin=dict(t=20)
        )
        colores_lineas = ['#cc0000', '#1a1a1a', '#64748b', '#22c55e']
        for i, trace in enumerate(fig_temp.data):
            trace.line.color = colores_lineas[i % len(colores_lineas)]
            trace.line.width = 3
            trace.marker.size = 8

        fig_temp.add_hline(y=LIMITE_TEMP_CRITICO, line_dash="dash", line_color="#cc0000",
                            annotation_text="LÍMITE DE FALLA (120°C)", annotation_position="bottom right",
                            annotation_font_color="#cc0000")
        fig_temp.add_hline(y=LIMITE_TEMP_ALERTA, line_dash="dot", line_color="#f59e0b",
                            annotation_text="UMBRAL DE ATENCIÓN (100°C)", annotation_position="top right",
                            annotation_font_color="#f59e0b")
        st.plotly_chart(fig_temp, use_container_width=True)
    else:
        st.info("No hay registros de temperatura para este equipo.")

    if not es_ptar and 'gap' in df_filtrado.columns:
        df_gap = df_filtrado[['Fecha', 'gap']].copy()
        df_gap['gap'] = pd.to_numeric(df_gap['gap'], errors='coerce')
        df_gap = df_gap.dropna().sort_values('Fecha')

        if not df_gap.empty and len(df_gap) > 1:
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("🔧 Desgaste de Estopas (Historial de GAP)")
            st.markdown(
                '<p class="section-caption">Cada vez que el GAP sube respecto a la lectura anterior se interpreta '
                'como un ajuste/cambio de empaquetadura: se marca en el gráfico y se abre un nuevo tramo de '
                'desgaste con su propia línea de tendencia.</p>',
                unsafe_allow_html=True
            )

            segmentos_gap, fechas_ajuste = detectar_segmentos_gap(df_filtrado)
            colores_segmento = ['#cc0000', '#1a73e8', '#f59e0b', '#22c55e', '#a855f7', '#0891b2']

            fig_gap = go.Figure()
            for seg in segmentos_gap:
                color = colores_segmento[seg["segmento"] % len(colores_segmento)]
                datos_seg = seg["datos"]

                fig_gap.add_trace(go.Bar(
                    x=datos_seg['Fecha'], y=datos_seg['gap'],
                    name=f"Tramo {seg['segmento'] + 1}",
                    marker_color=color,
                    text=datos_seg['gap'].round(2),
                    textposition='outside'
                ))

                # Línea de tendencia propia del tramo (regresión lineal local)
                if seg["tasa_mm_dia"] is not None and len(datos_seg) >= 2:
                    fecha_base = datos_seg['Fecha'].iloc[0]
                    x_dias = (datos_seg['Fecha'] - fecha_base).dt.days.values.astype(float)
                    y_tendencia = seg["gap_inicial"] + seg["tasa_mm_dia"] * x_dias
                    fig_gap.add_trace(go.Scatter(
                        x=datos_seg['Fecha'], y=y_tendencia,
                        mode='lines', line=dict(color=color, dash='dash', width=2),
                        name=f"Tendencia tramo {seg['segmento'] + 1}", showlegend=False,
                        hovertemplate="Tendencia: %{y:.2f} mm<extra></extra>"
                    ))

            for fecha_aj in fechas_ajuste:
                fig_gap.add_vline(
                    x=fecha_aj, line_dash="dot", line_color="#8b93a3",
                    annotation_text="🔧 Ajuste", annotation_position="top",
                    annotation_font_color="#565f6d"
                )

            fig_gap.update_layout(
                plot_bgcolor='white', paper_bgcolor='white', font=dict(color='#333333'),
                xaxis=dict(showgrid=False, title='Fecha de Inspección'),
                yaxis=dict(showgrid=True, gridcolor='#f0f0f0', title='Milímetros (mm)'),
                barmode='group', margin=dict(t=20), showlegend=True
            )
            st.plotly_chart(fig_gap, use_container_width=True)

            if len(segmentos_gap) > 1:
                st.markdown("**Resumen de tramos de desgaste:**")
                filas_resumen = []
                for i, seg in enumerate(segmentos_gap):
                    es_vigente = (i == len(segmentos_gap) - 1)
                    filas_resumen.append({
                        "Tramo": f"Tramo {seg['segmento'] + 1}" + (" (vigente)" if es_vigente else ""),
                        "Desde": seg["fecha_inicio"].strftime("%d/%m/%Y"),
                        "Hasta": "Actual" if es_vigente else seg["fecha_fin"].strftime("%d/%m/%Y"),
                        "Lecturas": seg["n_lecturas"],
                        "GAP Inicial (mm)": round(seg["gap_inicial"], 2),
                        "GAP Final (mm)": round(seg["gap_final"], 2),
                        "Tasa de Desgaste": f"{abs(seg['tasa_mm_dia']):.3f} mm/día" if seg["tasa_mm_dia"] is not None else "N/D",
                    })
                st.dataframe(pd.DataFrame(filas_resumen), use_container_width=True, hide_index=True)
                st.caption(f"🔧 Se detectaron {len(fechas_ajuste)} ajuste(s)/regulación(es) de empaquetadura en el historial de este equipo.")
            else:
                st.info("💡 Observa cómo el GAP va disminuyendo conforme se ajustan las estopas con el tiempo. Cuando se acerque a 0, se debe programar el cambio de empaquetaduras.")

# ------------------------------------------------------------
# TAB — CONFIABILIDAD PREDICTIVA (MTBF / MTTR / Vida Útil)
# ------------------------------------------------------------
with tab_confiabilidad:
    panel_title("03", "🩺", f"Confiabilidad Predictiva — {bomba_seleccionada}")
    st.markdown(
        '<p class="section-caption">Estimaciones calculadas a partir del historial de inspecciones registradas '
        '(no de órdenes de trabajo formales). Úsalas como referencia, no como dato de mantenimiento certificado.</p>',
        unsafe_allow_html=True
    )

    # --- Predicción de vida útil de estopas (usa solo el tramo vigente) ---
    if not es_ptar:
        st.markdown("##### 🔧 Vida Útil Estimada de Estopas")

        segmentos_gap, fechas_ajuste = detectar_segmentos_gap(df_filtrado)

        if not segmentos_gap:
            st.info("No hay lecturas numéricas de GAP para proyectar la vida útil.")
        else:
            segmento_vigente = segmentos_gap[-1]
            if len(fechas_ajuste) > 0:
                st.caption(
                    f"📌 Se detectaron {len(fechas_ajuste)} ajuste(s)/cambio(s) de empaquetadura en el historial. "
                    f"La proyección usa solo el tramo vigente (desde {segmento_vigente['fecha_inicio'].strftime('%d/%m/%Y')}), "
                    "no el historial completo, para no mezclar tramos de desgaste distintos."
                )

            df_tramo_vigente = df_filtrado[df_filtrado['Fecha'] >= segmento_vigente['fecha_inicio']]
            prediccion = predecir_vida_util_estopas(df_tramo_vigente)

            if prediccion is None:
                st.info("No hay suficientes lecturas de GAP en el tramo vigente (se necesitan al menos 3) para proyectar la vida útil.")
            elif not prediccion["tendencia_decreciente"]:
                st.info("El GAP no muestra una tendencia decreciente clara en el tramo vigente (puede que las estopas se hayan ajustado recientemente), por lo que no se proyecta una fecha de reemplazo.")
            else:
                dias_restantes = prediccion["dias_restantes"]
                fecha_estimada = prediccion["fecha_estimada"]
                tasa = abs(prediccion["tasa_mm_dia"])

                col1, col2, col3 = st.columns(3)
                if dias_restantes <= 0:
                    col1.metric("Vida Útil Restante", "Vencida", delta="Revisar ya", delta_color="inverse")
                else:
                    col1.metric("Vida Útil Restante", f"{int(round(dias_restantes))} días")
                col2.metric("Fecha Estimada de Cambio", fecha_estimada.strftime("%d/%m/%Y"))
                col3.metric("Tasa de Desgaste", f"{tasa:.3f} mm/día")

                if dias_restantes <= 0:
                    st.markdown('<div class="alert-banner alert-critical">🔴 Según la tendencia del tramo vigente, el GAP ya debería estar en o cerca de 0 mm. Programar cambio de empaquetaduras.</div>', unsafe_allow_html=True)
                elif dias_restantes <= 30:
                    st.markdown(f'<div class="alert-banner alert-warning">🟡 Quedan aproximadamente {int(round(dias_restantes))} días antes de que el GAP llegue a 0 mm. Planificar el cambio.</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="alert-banner alert-ok">🟢 Vida útil restante saludable: ~{int(round(dias_restantes))} días con la tasa de desgaste actual.</div>', unsafe_allow_html=True)
    else:
        st.info("Este equipo usa sello mecánico (no estopas), por lo que no aplica la proyección de GAP.")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- MTBF / MTTR ---
    st.markdown("##### ⏱️ MTBF y MTTR (proxy basado en inspecciones)")
    col_estado_equipo = 'sello_la' if es_ptar and 'sello_la' in df_filtrado.columns else 'estopas'
    resultado_confiabilidad = calcular_mtbf_mttr(df_filtrado, col_estado=col_estado_equipo)

    if resultado_confiabilidad is None:
        st.info("No hay una columna de estado disponible para este equipo.")
    else:
        col1, col2, col3 = st.columns(3)
        mtbf_val = resultado_confiabilidad["mtbf"]
        mttr_val = resultado_confiabilidad["mttr"]

        col1.metric("MTBF (Tiempo Medio Entre Fallas)", f"{mtbf_val:.1f} días" if mtbf_val is not None else "Datos insuficientes")
        col2.metric("MTTR (Tiempo Medio de Reparación)", f"{mttr_val:.1f} días" if mttr_val is not None else "Datos insuficientes")
        col3.metric("N° de Fallas Registradas (NC)", resultado_confiabilidad["n_fallas"])

        if resultado_confiabilidad["n_fallas"] == 0:
            st.markdown('<div class="alert-banner alert-ok">🟢 No se han registrado eventos "No Conforme" para este equipo en el historial disponible.</div>', unsafe_allow_html=True)
        elif mtbf_val is None:
            st.caption("Se necesitan al menos 2 eventos 'NC' para calcular el MTBF.")

        if resultado_confiabilidad["fechas_falla"]:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Historial de eventos 'No Conforme':**")
            df_fallas = pd.DataFrame({"Fecha de Falla": resultado_confiabilidad["fechas_falla"]})
            df_fallas["Fecha de Falla"] = pd.to_datetime(df_fallas["Fecha de Falla"]).dt.strftime("%d/%m/%Y")
            st.dataframe(df_fallas, use_container_width=True, hide_index=True)

    st.caption("📌 Nota metodológica: MTBF/MTTR se calculan a partir de cambios de estado entre inspecciones consecutivas, no de tickets de mantenimiento con hora de inicio/fin. Son una aproximación útil para priorizar, no un reemplazo del sistema CMMS.")

# ------------------------------------------------------------
# TAB 3 — COMPARATIVO DEL ÁREA
# ------------------------------------------------------------
with tab_comparativo:
    panel_title("04", "📐", f"Estado Comparativo de Equipos — {area_seleccionada}")
    st.markdown('<p class="section-caption">Última lectura registrada por cada equipo del área seleccionada.</p>', unsafe_allow_html=True)

    ultimos_por_tag = (
        df_area.sort_values('Fecha')
        .groupby('TAG', as_index=False)
        .last()
    )

    if not ultimos_por_tag.empty:
        cols_temp_disponibles = [c for c in ['t1', 't2', 't3', 't4'] if c in ultimos_por_tag.columns]

        cols_mostrar = ['TAG', 'Fecha'] + cols_temp_disponibles + ['pres']
        if 'gap' in ultimos_por_tag.columns:
            cols_mostrar.append('gap')
        if 'estopas' in ultimos_por_tag.columns:
            cols_mostrar.append('estopas')
        cols_mostrar = [c for c in cols_mostrar if c in ultimos_por_tag.columns]

        tabla = ultimos_por_tag[cols_mostrar].copy()
        n_sospechosos_comp = 0
        for col in cols_temp_disponibles:
            tabla[col], n_sosp = limpiar_columna_temperatura(tabla[col])
            n_sospechosos_comp += n_sosp

        if n_sospechosos_comp > 0:
            st.markdown(
                f'<div class="alert-banner alert-warning">⚠️ Se excluyeron {n_sospechosos_comp} lectura(s) de temperatura fuera de un rango físicamente posible en esta área. No se usaron en la tabla ni el gráfico.</div>',
                unsafe_allow_html=True
            )

        # Temperatura máxima entre todos los puntos medidos (t1..t4) de cada equipo
        if cols_temp_disponibles:
            tabla['Temp_Máx'] = tabla[cols_temp_disponibles].max(axis=1)
            tabla = tabla.sort_values('Temp_Máx', ascending=False)
        else:
            tabla['Temp_Máx'] = None

        def resaltar_temp(val):
            if pd.isna(val):
                return ""
            if val >= LIMITE_TEMP_CRITICO:
                return "background-color: #fee2e2; color: #991b1b; font-weight: 700;"
            if val >= LIMITE_TEMP_ALERTA:
                return "background-color: #fef9c3; color: #854d0e; font-weight: 700;"
            return "background-color: #f0fdf4; color: #166534;"

        columnas_a_resaltar = cols_temp_disponibles + ['Temp_Máx']
        formato_numerico = {c: "{:.1f}" for c in columnas_a_resaltar}
        st.dataframe(
            aplicar_estilo_celda(tabla.style, resaltar_temp, subset=columnas_a_resaltar)
            .format(formato_numerico, na_rep="–"),
            use_container_width=True,
            hide_index=True
        )

        # Gráfico comparativo usando la temperatura máxima de cada equipo
        st.markdown("<br>", unsafe_allow_html=True)
        if cols_temp_disponibles:
            df_chart = tabla.dropna(subset=['Temp_Máx']).sort_values('Temp_Máx')
            fig_comp = px.bar(
                df_chart, x='Temp_Máx', y='TAG', orientation='h',
                text='Temp_Máx', labels={'Temp_Máx': 'Temperatura Máxima Registrada (°C)', 'TAG': 'Equipo'}
            )
            fig_comp.update_traces(marker_color='#cc0000', textposition='outside', texttemplate='%{text:.1f}')
            fig_comp.add_vline(x=LIMITE_TEMP_CRITICO, line_dash="dash", line_color="#991b1b")
            fig_comp.update_layout(
                plot_bgcolor='white', paper_bgcolor='white', font=dict(color='#333333'),
                xaxis=dict(showgrid=True, gridcolor='#f0f0f0'),
                margin=dict(t=20)
            )
            st.plotly_chart(fig_comp, use_container_width=True)
        else:
            st.info("No hay columnas de temperatura disponibles para graficar.")
    else:
        st.info("No hay equipos con datos para comparar en esta área.")

# ------------------------------------------------------------
# TAB 4 — HISTORIAL
# ------------------------------------------------------------
with tab_historial:
    panel_title("05", "📋", f"Historial Completo — {bomba_seleccionada}")
    st.markdown('<p class="section-caption">Todos los registros capturados para este equipo, ordenados de más reciente a más antiguo.</p>', unsafe_allow_html=True)

    df_mostrar = df_filtrado.sort_values('Fecha', ascending=False).copy()
    df_mostrar['Fecha'] = df_mostrar['Fecha'].dt.strftime('%d/%m/%Y')
    st.dataframe(df_mostrar, use_container_width=True, hide_index=True)

    csv = df_mostrar.to_csv(index=False).encode('utf-8')
    st.download_button(
        "⬇️ Descargar historial (CSV)",
        data=csv,
        file_name=f"historial_{bomba_seleccionada}.csv",
        mime="text/csv"
    )

# ============================================================
# FOOTER
# ============================================================
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    '<p style="text-align:center; color:#9ca3af; font-size:12px;">'
    'Metso · Panel Analítico de Confiabilidad · Datos actualizados automáticamente cada 60 segundos'
    '</p>',
    unsafe_allow_html=True
)