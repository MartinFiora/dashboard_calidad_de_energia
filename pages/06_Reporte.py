import streamlit as st

from utils.charts import plot_bandas_trifasico
from utils.data_processing import detectar_anomalias, resumir_series

# CSS para impresión
st.markdown("""
    <style>
    @media print {
        /* Ocultar barra superior y lateral */
        header {visibility: hidden;}
        section[data-testid="stSidebar"] {display: none;}
        
        /* Ocultar bloque de configuración y alertas */
        [data-testid="stExpander"] {display: none !important;}
        [data-testid="stAlert"] {display: none !important;}
        
        /* Ajustar márgenes para aprovechar la hoja */
        .block-container {padding-top: 1rem; padding-bottom: 1rem;}
    }
    </style>
""", unsafe_allow_html=True)

st.title("📄 Reporte de Calidad de Energía")
st.divider()

if 'tablas_procesadas' in st.session_state:
    tablas = st.session_state['tablas_procesadas']

    # CONTROLES DEL REPORTE
    with st.expander("⚙️ Configuración del Reporte", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            inc_tension = st.toggle("Incluir Análisis de Tensiones", value=True)
        with col2:
            inc_corriente = st.toggle("Incluir Análisis de Corrientes", value=True)
        
        st.info("🖨️ Cuando estés listo, presiona **Ctrl + P** (o Cmd + P en Mac) y selecciona 'Guardar como PDF'.")

    # RENDERIZADO DEL REPORTE
    
    # Metadatos
    st.header("Detalles de la medición")
    st.table(st.session_state['tablas_procesadas']['df_metadata'])
    st.divider()

    # Tensiones
    if inc_tension:

        df_tensiones = st.session_state['tablas_procesadas']['df_tensiones']

        fases_ln = [
        {"id": "l1n", "nombre": "L1", "color": "#d62728"},
        {"id": "l2n", "nombre": "L2", "color": "#1f77b4"},
        {"id": "l3n", "nombre": "L3", "color": "#2ca02c"},
        {"id": "ng", "nombre": "NG", "color": "#9467bd"},
        ]

        df_resumen_tension = resumir_series(
        df=df_tensiones,
        fases=fases_ln,
        prefijo="tension_",
        label_unidad="[V]"
    )

        # Gráfico Fase
        fig_tension_linea = plot_bandas_trifasico(
            df=df_tensiones, 
            fases=fases_ln[0:3], 
            prefijo="tension_"
        )
        fig_tension_linea.update_layout(
            yaxis_title="Tensión (V)",
            yaxis={"hoverformat": ".2f", "ticksuffix": " V"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

            # Gráfico Neutro
        fig_tension_neutro = plot_bandas_trifasico(
            df=df_tensiones, 
            fases=fases_ln[3:], 
            prefijo="tension_"
        )
        fig_tension_neutro.update_layout(
            yaxis_title="Tensión (V)",
            yaxis={"hoverformat": ".2f", "ticksuffix": " V"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        st.header("Análisis de tensiones")
        st.markdown("**Tabla 2. Valores estadísticos para las tensiones de fase y neutro.**")
        st.table(df_resumen_tension)
        st.plotly_chart(fig_tension_linea, config={'staticPlot': True})
        st.caption("Figura 1. Tensiones de fase. Valor eficaz medio.")
        st.plotly_chart(fig_tension_neutro, config={'staticPlot': True})
        st.caption("Figura 2. Tension de neutro. Valor eficaz medio.")
        st.divider()

    # Corrientes
    if inc_corriente:
        st.header("Análisis de corrientes")
        st.markdown("**Tabla 3. Valores estadísticos para las corrientes.**")
        # st.dataframe(...)
        
        # st.plotly_chart(...)
        st.caption("Figura 2. Corrientes de línea. Valor eficaz medio.")
        st.divider()
        
else:
    st.warning("Por favor, subí y procesá un archivo desde la página 'Inicio' primero.")