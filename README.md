# Calidad del Aire en Colombia (2011–2025): Dashboard Interactivo de PM10

## Descripción del proyecto

Este proyecto transforma el Análisis Exploratorio de Datos (EDA) desarrollado en la Tarea 3 en una aplicación web interactiva construida con **Python** y **Streamlit**, orientada a comunicar hallazgos ambientales de forma clara a tomadores de decisiones y audiencias no técnicas. El análisis se enfoca en el comportamiento del material particulado inhalable (**PM10**) en Colombia entre los años 2011 y 2025, permitiendo explorar métricas descriptivas, distribuciones, relaciones entre variables, validación estadística y recomendaciones prácticas mediante filtros dinámicos.

Para el estudio se empleó el conjunto de datos público **Calidad del Aire en Colombia (Promedio Anual)** (`kekd-7v7h`), publicado por el **IDEAM** en el portal Datos Abiertos Colombia (`datos.gov.co`). El archivo original reúne 30,665 registros y 28 variables de monitoreo ambiental a nivel nacional, de los cuales se extrajo y depuró el subconjunto homogéneo de **5,706 registros anuales de PM10** (medidos en µg/m³), dado su impacto directo en la salud respiratoria y su cobertura temporal continua para evaluar tendencias e identificar zonas críticas.

## Enlace al dashboard publicado

* **Aplicación en Streamlit Community Cloud:** https://calidad-aire-colombia-pm10-ew2ueycaumazsmzzsqhfqw.streamlit.app/

## Vista previa del dashboard

### 1. Vista general y exploración de datos
Vista principal del dashboard en funcionamiento en el navegador, mostrando el panel lateral de filtros interactivos, las métricas resumen (`5,704` registros, media de `37.20 µg/m³` y desviación estándar de `15.55 µg/m³`) y la tabla dinámica de registros.

![Vista general del dashboard funcionando en el navegador](dashboard1.png)

### 2. Visualizaciones interactivas (vista completa)
Panel de gráficos que presenta la frecuencia por nivel de concentración, la distribución y valores atípicos mediante diagrama de caja, la relación entre promedio y mediana por tipo de estación y la evolución temporal del PM10 entre 2011 y 2025.

![Visualización de gráficos en el dashboard](dashboard2.png)

### 3. Actualización dinámica por tipo de estación y nivel de concentración
Ejemplo de interactividad al filtrar exclusivamente por estaciones de tipo **Fija** y concentraciones en los rangos **Medio (25–50)** y **Alto (>50)**, recalculando al instante las distribuciones y la serie histórica.

![Cambio en los gráficos al filtrar por estación Fija y niveles Medio y Alto](dashboard3.png)

### 4. Filtrado geográfico por departamento
Ejemplo de exploración focalizada al seleccionar el departamento del **Atlántico**, donde el rango del promedio anual (`4.00` a `44.00 µg/m³`) y todas las visualizaciones se ajustan automáticamente a los registros locales.

![Cambio en los gráficos al filtrar por el departamento del Atlántico](dashboard4.png)

## Hallazgos principales del EDA

* **Predominio del nivel intermedio:** El **64.2%** de los reportes anuales de PM10 (3,664 registros) se concentra en la franja **Medio (25–50 µg/m³)**, mientras que el **19.6%** (1,118 registros) corresponde al nivel **Bajo (<25 µg/m³)** y el **16.2%** (924 registros) supera los **50 µg/m³** (nivel **Alto**).
* **Asimetría positiva y eventos extremos:** La distribución del promedio anual de PM10 (media de `37.20 µg/m³`, desviación estándar de `15.55 µg/m³` y mediana de `34.68 µg/m³`) presenta una cola hacia valores altos con promedios atípicos de hasta `162.3 µg/m³` y percentiles 98 superiores a `1,150 µg/m³` en episodios puntuales.
* **Tendencia descendente sostenida (2011–2025):** El promedio anual de PM10 muestra una reducción progresiva a lo largo del periodo analizado, pasando de rangos entre `42.1` y `44.6 µg/m³` en los primeros años (2011–2016) a ubicarse en `26.65 µg/m³` en 2025.
* **Diferencia significativa entre tipos de estación:** Las estaciones **Fijas** (n = 5,149, media `37.74 µg/m³`, mediana `35.20 µg/m³`) registran concentraciones anuales significativamente mayores que las estaciones **Indicativas** (n = 555, media `32.15 µg/m³`, mediana `28.10 µg/m³`), confirmado mediante la prueba U de Mann-Whitney (U = 1,820,444.00, p = 2.30e-26) y la prueba t de Welch (t = 6.73, p = 3.70e-11).


## Instrucciones de instalación y ejecución local

1. **Clonar el repositorio:**
   `git clone https://github.com/ManuelVillalba01/calidad-aire-colombia-pm10.git` y luego `cd calidad-aire-colombia-pm10`.

2. **(Opcional) Crear y activar un entorno virtual:**
   Ejecuta `python -m venv venv` y actívalo con `venv\Scripts\activate` (en Windows) o `source venv/bin/activate` (en Linux/macOS).

3. **Instalar las dependencias:**
   Ejecuta `pip install -r requirements.txt`.

4. **Ejecutar la aplicación de Streamlit:**
   Ejecuta `streamlit run app.py` y el dashboard se abrirá automáticamente en el navegador en `http://localhost:8501`.

## Autor e información académica

* **Estudiante:** Manuel Esteban Villalba
* **Curso:** Programación para el análisis de datos (Código: `203008069`)
* **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD) — ECBTI
* **Fecha:** Noviembre de 2026
