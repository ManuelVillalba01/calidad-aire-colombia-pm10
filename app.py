import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.stats as stats
import seaborn as sns
import streamlit as st

# Configuración general
st.set_page_config(
    page_title="Calidad del Aire en Colombia (PM10) — Dashboard Interactivo",
    page_icon="🌬️",
    layout="wide",
)
sns.set_theme(style="whitegrid")

ARCHIVO_CSV = "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261123.csv"
ORDEN_NIVELES = ["Bajo (<25)", "Medio (25-50)", "Alto (>50)"]


@st.cache_data
def cargar_y_preparar_datos(ruta_csv: str) -> pd.DataFrame:
    """Carga el dataset de calidad del aire, limpia columnas numéricas en texto
    y prepara el subconjunto de PM10 con su clasificación Nivel_PM10 (Tarea 3).
    """
    df_raw = pd.read_csv(ruta_csv)

    cols_num_obj = [
        "Año",
        "Promedio",
        "Suma",
        "No. de datos",
        "Mediana",
        "Percentil 98",
        "Máximo",
        "Mínimo",
    ]
    for col in cols_num_obj:
        if col in df_raw.columns:
            serie_limpia = (
                df_raw[col]
                .astype(str)
                .str.replace(",", "", regex=False)
                .str.strip()
            )
            df_raw[col] = pd.to_numeric(serie_limpia, errors="coerce")

    # Subconjunto homogéneo de PM10 trabajado en Tarea 3 (Partes 1, 2 y 3)
    df_pm10 = df_raw[df_raw["Variable"] == "PM10"].copy()
    df_pm10["Año"] = df_pm10["Año"].astype("Int64")

    bins = [-np.inf, 25, 50, np.inf]
    df_pm10["Nivel_PM10"] = pd.cut(
        df_pm10["Promedio"], bins=bins, labels=ORDEN_NIVELES
    )
    return df_pm10


df_pm10 = cargar_y_preparar_datos(ARCHIVO_CSV)

# TÍTULO DESCRIPTIVO DEL ANÁLISIS Y DEL DATASET
st.title("Calidad del Aire en Colombia (2011–2025): Análisis Interactivo de PM10")
st.markdown(
    "Dashboard basado en el Análisis Exploratorio de Datos (EDA) de la **Tarea 3** "
    "sobre el dataset **Calidad del Aire en Colombia (Promedio Anual)** del IDEAM "
    "(30,665 registros totales en el archivo original; **5,706 registros de PM10** "
    "analizados en detalle)."
)

# SIDEBAR CON FILTROS INTERACTIVOS (CATEGÓRICOS + SLIDER NUMÉRICO)
with st.sidebar:
    st.header("Filtros interactivos")

    tipos_estacion = sorted(df_pm10["Tipo de Estación"].dropna().unique().tolist())
    sel_tipos = st.multiselect(
        "Tipo de estación:",
        options=tipos_estacion,
        default=tipos_estacion,
    )

    niveles_disp = [n for n in ORDEN_NIVELES if n in df_pm10["Nivel_PM10"].dropna().unique()]
    sel_niveles = st.multiselect(
        "Nivel de concentración (Nivel_PM10):",
        options=niveles_disp,
        default=niveles_disp,
    )

    deptos_disp = ["Todos"] + sorted(
        df_pm10["Nombre del Departamento"].dropna().unique().tolist()
    )
    sel_depto = st.selectbox("Departamento:", options=deptos_disp, index=0)

    min_prom = float(np.floor(df_pm10["Promedio"].min()))
    max_prom = float(np.ceil(df_pm10["Promedio"].max()))
    rango_prom = st.slider(
        "Rango de Promedio anual de PM10 (µg/m³):",
        min_value=min_prom,
        max_value=max_prom,
        value=(min_prom, max_prom),
        step=1.0,
    )

# Aplicación dinámica de filtros
df_filtrado = df_pm10.copy()
if sel_tipos:
    df_filtrado = df_filtrado[df_filtrado["Tipo de Estación"].isin(sel_tipos)]
else:
    df_filtrado = df_filtrado.iloc[0:0]

if sel_niveles:
    df_filtrado = df_filtrado[df_filtrado["Nivel_PM10"].isin(sel_niveles)]
else:
    df_filtrado = df_filtrado.iloc[0:0]

if sel_depto != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Nombre del Departamento"] == sel_depto]

df_filtrado = df_filtrado[
    (df_filtrado["Promedio"] >= rango_prom[0])
    & (df_filtrado["Promedio"] <= rango_prom[1])
]

# SECCIÓN 1: EXPLORACIÓN DE DATOS
st.header("1. Exploración de datos")

if df_filtrado.empty:
    st.warning(
        "No hay registros que coincidan con la combinación actual de filtros. "
        "Ajusta el rango del promedio o activa más opciones en el panel lateral."
    )
else:
    media_val = df_filtrado["Promedio"].mean()
    std_val = df_filtrado["Promedio"].std()
    conteo_val = len(df_filtrado)

    c1, c2, c3 = st.columns(3)
    c1.metric("Conteo de registros", f"{conteo_val:,}")
    c2.metric("Media de PM10 (µg/m³)", f"{media_val:.2f}")
    c3.metric("Desviación estándar (µg/m³)", f"{std_val:.2f}")

    columnas_tabla = [
        "Año",
        "Nombre del Departamento",
        "Nombre del Municipio",
        "Estación",
        "Tipo de Estación",
        "Promedio",
        "Mediana",
        "Percentil 98",
        "Máximo",
        "Nivel_PM10",
    ]
    cols_existentes = [c for c in columnas_tabla if c in df_filtrado.columns]
    st.dataframe(
        df_filtrado[cols_existentes].sort_values(by=["Año", "Promedio"], ascending=[False, False]),
        use_container_width=True,
        hide_index=True,
    )

# SECCIÓN 2: VISUALIZACIONES (TAREA 3 - PARTE 3)
st.header("2. Visualizaciones interactivas")

if not df_filtrado.empty:
    col_g1, col_g2 = st.columns(2)

    # Gráfico 1 (Tarea 3 Parte 3 #1): Diagrama de barras de Nivel_PM10
    with col_g1:
        conteo_niv = (
            df_filtrado["Nivel_PM10"]
            .value_counts()
            .reindex(ORDEN_NIVELES, fill_value=0)
        )
        fig, ax = plt.subplots(figsize=(6.5, 4.2))
        ax.bar(
            conteo_niv.index.astype(str),
            conteo_niv.values,
            color=["#4C72B0", "#55A868", "#C44E52"],
        )
        ax.set_title("Frecuencia de registros de PM10 según Nivel_PM10")
        ax.set_xlabel("Categoría de Promedio Anual de PM10")
        ax.set_ylabel("Número de registros")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Gráfico 2 (Tarea 3 Parte 3 #2): Boxplot de Promedio anual de PM10
    with col_g2:
        fig, ax = plt.subplots(figsize=(6.5, 4.2))
        sns.boxplot(x=df_filtrado["Promedio"].dropna(), color="#6495ED", ax=ax)
        ax.set_title("Distribución y valores atípicos del Promedio anual de PM10")
        ax.set_xlabel("Promedio anual de PM10 (µg/m³)")
        ax.set_ylabel("Distribución")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    col_g3, col_g4 = st.columns(2)

    # Gráfico 3 (Tarea 3 Parte 3 #4): Dispersión Promedio vs. Mediana
    with col_g3:
        fig, ax = plt.subplots(figsize=(6.5, 4.2))
        sns.scatterplot(
            data=df_filtrado,
            x="Promedio",
            y="Mediana",
            hue="Tipo de Estación",
            alpha=0.65,
            ax=ax,
        )
        ax.set_title("Relación entre Promedio y Mediana de PM10")
        ax.set_xlabel("Promedio anual de PM10 (µg/m³)")
        ax.set_ylabel("Mediana anual de PM10 (µg/m³)")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Gráfico 4 (Tarea 3 Parte 3 #7): Tendencia temporal por Año
    with col_g4:
        serie_anual = (
            df_filtrado.groupby("Año", observed=False)["Promedio"]
            .mean()
            .dropna()
            .sort_index()
        )
        fig, ax = plt.subplots(figsize=(6.5, 4.2))
        ax.plot(
            serie_anual.index.astype(str),
            serie_anual.values,
            marker="o",
            color="#2B5C8F",
        )
        ax.set_title("Evolución del promedio anual de PM10 por Año")
        ax.set_xlabel("Año")
        ax.set_ylabel("Promedio de PM10 (µg/m³)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

# SECCIÓN 3: VALIDACIÓN ESTADÍSTICA (TAREA 3 - PARTE 1)
st.header("3. Validación estadística")

base_test = df_pm10[df_pm10["Tipo de Estación"].notna()].copy()
g_fija = base_test[base_test["Tipo de Estación"] == "Fija"]["Promedio"].dropna()
g_ind = base_test[base_test["Tipo de Estación"] == "Indicativa"]["Promedio"].dropna()

u_stat, p_val_u = stats.mannwhitneyu(g_fija, g_ind, alternative="two-sided")
t_stat, p_val_t = stats.ttest_ind(g_fija, g_ind, equal_var=False)

m1, m2, m3 = st.columns(3)
m1.metric("Media Fija vs. Indicativa", f"{g_fija.mean():.2f} vs. {g_ind.mean():.2f} µg/m³")
m2.metric("Mediana Fija vs. Indicativa", f"{g_fija.median():.2f} vs. {g_ind.median():.2f} µg/m³")
m3.metric("t-test de Welch (t / p-valor)", f"{t_stat:.2f} / {p_val_t:.2e}")

st.caption(
    f"Referencia completa de Tarea 3 Parte 1: prueba no paramétrica U de Mann-Whitney "
    f"(U = {u_stat:,.2f}, p = {p_val_u:.4e}) y prueba t de Welch (t = {t_stat:.4f}, "
    f"p = {p_val_t:.4e}) con α = 0.05 sobre n = {len(g_fija):,} registros Fija y "
    f"n = {len(g_ind):,} Indicativa."
)

st.markdown(
    "**¿Qué significa este resultado en palabras sencillas?**\n\n"
    "Al comparar las mediciones anuales de partículas **PM10** entre las estaciones "
    "**Fijas** (puntos permanentes de vigilancia, con promedio de **37.74 µg/m³** y "
    "mediana de **35.20 µg/m³**) y las estaciones **Indicativas** (apoyo o seguimiento "
    "temporal, con promedio de **32.15 µg/m³** y mediana de **28.10 µg/m³**), los datos "
    "muestran una diferencia real y consistente entre ambos grupos y no algo ocurrido "
    "por simple casualidad. En concreto, las estaciones fijas tienden a registrar "
    "niveles algo más altos que las indicativas, lo cual es coherente con que las redes "
    "fijas suelen ubicarse en zonas urbanas o corredores con mayor seguimiento continuo."
)

# SECCIÓN 4: HALLAZGOS Y NARRATIVA PARA AUDIENCIA NO TÉCNICA
st.header("4. Hallazgos y narrativa del análisis")

st.markdown(
    "### ¿Qué analicé?\n"
    "Analicé los registros anuales de calidad del aire en Colombia publicados por el "
    "IDEAM entre **2011 y 2025**, concentrándome en el material particulado **PM10** "
    "(partículas finas suspendidas en el aire que pueden respirarse), con **5,706 "
    "reportes anuales** distribuidos en estaciones de monitoreo del país. Para facilitar "
    "su lectura, agrupé los promedios anuales en tres franjas: **Bajo** (menos de "
    "25 µg/m³), **Medio** (entre 25 y 50 µg/m³) y **Alto** (más de 50 µg/m³).\n\n"
    "### ¿Qué encontré?\n"
    "La mayor parte de los reportes anuales de PM10 (**64.2%**, unos 3,664 casos) se "
    "ubica en el rango **Medio**, cerca de uno de cada cinco (**19.6%**, 1,118 casos) "
    "está en nivel **Bajo** y alrededor del **16.2%** (924 casos) supera los 50 µg/m³ "
    "(nivel **Alto**). Aunque en algunos puntos y años aparecen picos elevados con "
    "promedios que llegan hasta cerca de 162 µg/m³ y valores altos extremos, la "
    "tendencia general entre 2011 y 2025 ha ido bajando: el promedio anual pasó de "
    "moverse entre **42.1 y 44.6 µg/m³** en los primeros años (2011–2016) a ubicarse "
    "en **26.65 µg/m³** en **2025**. Asimismo, los promedios anuales suelen ir de la "
    "mano con las medianas anuales y con los picos altos registrados en cada estación.\n\n"
    "### ¿Qué significa?\n"
    "En términos prácticos, el aire medido por estas estaciones muestra una mejora "
    "gradual en los promedios anuales de PM10 durante la última década y media, pero "
    "todavía existe cerca de un **16.2% de reportes** en la franja alta que merece "
    "atención prioritaria. Además, el hecho de que el promedio y la mediana suban o "
    "bajen juntos refleja el comportamiento general de las mediciones de cada estación, "
    "no que una cifra cause matemáticamente a la otra; los picos más altos suelen "
    "concentrarse en zonas o periodos específicos con mayor presión ambiental.\n\n"
    "### ¿Qué se recomendaría?\n"
    "Primero, focalizar acciones de control y prevención en los municipios, estaciones "
    "y periodos que concentran los registros en nivel **Alto (>50 µg/m³)** y los "
    "picos extremos, en lugar de aplicar medidas uniformes sin priorización. Segundo, "
    "mantener y fortalecer la continuidad de las estaciones de monitoreo para "
    "asegurar que la reducción observada hasta 2025 se sostenga en el tiempo. "
    "Tercero, complementar estos promedios anuales con datos diarios o estacionales y "
    "variables locales antes de tomar decisiones operativas sobre una zona específica."
)

# Dos visualizaciones con títulos y etiquetas en lenguaje no técnico (Componente 2)
col_n1, col_n2 = st.columns(2)

with col_n1:
    resumen_nive = (
        df_pm10["Nivel_PM10"]
        .value_counts(normalize=True)
        .reindex(ORDEN_NIVELES)
        * 100
    )
    etiquetas_simples = ["Nivel Bajo\n(Menor a 25)", "Nivel Medio\n(25 a 50)", "Nivel Alto\n(Mayor a 50)"]
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.bar(
        etiquetas_simples,
        resumen_nive.values,
        color=["#4C72B0", "#55A868", "#C44E52"],
    )
    ax.set_title("¿Cómo se reparten los niveles anuales de partículas PM10?")
    ax.set_xlabel("Franja de concentración anual")
    ax.set_ylabel("Porcentaje de reportes (%)")
    ax.set_ylim(0, 75)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with col_n2:
    evolucion = (
        df_pm10.groupby("Año", observed=False)["Promedio"]
        .mean()
        .dropna()
        .sort_index()
    )
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.plot(
        evolucion.index.astype(str),
        evolucion.values,
        marker="o",
        color="#2B5C8F",
    )
    ax.set_title("¿Ha bajado el promedio anual de partículas PM10 desde 2011?")
    ax.set_xlabel("Año de medición")
    ax.set_ylabel("Nivel promedio anual")
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)