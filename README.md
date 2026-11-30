# ⚡ Dashboard de Calidad de Energía Eléctrica

Una aplicación web interactiva desarrollada en **Streamlit** diseñada para automatizar el análisis, la exploración y la generación de reportes a partir de registros provenientes de analizadores de redes **Fluke 435 II**.

Este proyecto fue desarrollado como trabajo práctico final de la cátedra Introducción a la programación científica en Python de la UTN Santa Fe.

## 🚀 Características Principales

*   **Ingesta y Limpieza Automatizada:** Procesa los archivos CSV generados por el equipo Fluke, formateando fechas, limpiando nombres de columnas y empaquetando las series temporales (mínimos, medios y máximos).
*   **Análisis Multivariable:** Navegación por pestañas modulares para analizar:
    *   Tensiones.
    *   Corrientes.
    *   Frecuencia del sistema.
    *   Potencias (Activa, Reactiva, Aparente y Factor de Potencia).
    *   Armónicos (THD y matrices de correlación de tensión y corriente).
*   **Interactividad:** Gráficos dinámicos con **Plotly** que permiten hacer zoom, aislar fases y visualizar bandas de tolerancia.
*   **Detección de Anomalías:** Configuración de límites normativos dinámicos (superior/inferior) para detectar e ilustrar subtensiones, sobrecorrientes y otras anomalías en tiempo real.
*   **Reporte Automatizado:** Generación de un reporte ejecutivo listo para exportar a PDF, compilando metadatos, tablas estadísticas y gráficos seleccionados por el usuario.

## 🛠️ Tecnologías Utilizadas

*   **Lenguaje:** Python 3.x
*   **Framework Web:** Streamlit
*   **Procesamiento de Datos:** Pandas, pyjanitor
*   **Visualización:** Plotly (Graph Objects)

## 📂 Estructura del Proyecto

```text
dashboard_calidad_de_energia/
├── Inicio.py                  # Archivo principal de ejecución de la app
├── pages/                     # Pestañas de la aplicación
│   ├── 01_Tensiones.py
│   ├── 02_Corrientes.py
│   ├── 03_Frecuencia.py
│   ├── 04_Potencia.py
│   ├── 05_Armonicos_de_tensión.py
│   ├── 06_Armonicos_de_corriente.py
│   └── 07_Reporte.py
├── utils/                     # Módulos con la lógica del sistema
│   ├── charts.py              # Funciones de graficado (Plotly)
│   └── data_processing.py     # Limpieza, cálculo de estadísticos y anomalías
├── data/                      # Archivos de datos de prueba
│   └── original_fluke.csv
├── tests/                     # Scripts de hitos anteriores
│   └── 01_exploratorio.py
└── requirements.txt           # Dependencias del proyecto
```

## ⚙️ Instalación y Uso

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/MartinFiora/dashboard_calidad_de_energia.git](https://github.com/MartinFiora/dashboard_calidad_de_energia.git)
   cd dashboard_calidad_de_energia
   ```

2. **Instalar dependencias:**
   Se recomienda utilizar un entorno virtual (venv o conda).
   ```bash
   pip install -r requirements.txt
   ```

3. **Ejecutar la Dashboard:**
   ```bash
   streamlit run Inicio.py
   ```
   *La aplicación se abrirá automáticamente en tu navegador web por defecto (usualmente en `http://localhost:8501`).*

## 📌 Hito Intermedio - Análisis Exploratorio

Durante las fases iniciales del proyecto, se desarrolló un análisis exploratorio de los datos crudos. Este script se conserva en la carpeta `tests/`.

Para ejecutar este análisis aislado:
```bash
python tests/01_exploratorio.py
```
*Nota: Los datos de entrada se encuentran en la carpeta `data/`. Si el script genera gráficos, estos se exportarán en formato HTML a una carpeta `output/` (se crea automáticamente si no existe).*