import streamlit as st
from utils.charts import plot_bandas_trifasico
from utils.data_processing import detectar_anomalias

st.title("Análisis de Tensiones")

if 'df_tensiones' in st.session_state:
    df_tensiones = st.session_state['df_tensiones']
    
    # Configuración de fases
    fases_ln = [
    {"id": "l1n","nombre": "L1","color": "#d62728",},
    {"id": "l2n", "nombre": "L2", "color": "#1f77b4",},
    {"id": "l3n", "nombre": "L3", "color": "#2ca02c",},
    {"id": "ng", "nombre": "NG", "color": "#9467bd",},
    ]

    # Llamada a funciones para graficar
    fig_tension_linea = plot_bandas_trifasico(
        df=df_tensiones, 
        fases=fases_ln[0:3], 
        prefijo="tension_",
        lim_inf=198, 
        lim_sup=242
    ).update_layout(
        yaxis_title="Tensión (V)",
        yaxis={"hoverformat": ".2f", "ticksuffix": " V"},
        margin=dict(l=0, r=0, t=30, b=0)
    )

    fig_tension_neutro = plot_bandas_trifasico(
        df=df_tensiones, 
        fases=fases_ln[3:], 
        prefijo="tension_", 
        lim_sup=4.4
    ).update_layout(
        yaxis_title="Tensión (V)",
        yaxis={"hoverformat": ".2f", "ticksuffix": " V"},
        margin=dict(l=0, r=0, t=30, b=0)
    )

    # Llamada a funciones para tablas de anomalías

    df_eventos_linea = detectar_anomalias(
        df=df_tensiones,
        fases=fases_ln[0:3],
        prefijo="tension_", 
        lim_inf=198,
        lim_sup=242,
        label_lim_inf = "Subtensión",
        label_lim_sup = "Sobretensión"
    )

    df_eventos_neutro = detectar_anomalias(
        df=df_tensiones,
        fases=fases_ln[3:],
        prefijo="tension_", 
        lim_sup=4.4,
        label_lim_sup = "Sobretensión"
    )

    st.subheader("Perfiles de tensión por fase")
    with st.container(border=True):
        st.plotly_chart(fig_tension_linea, width='stretch')
    st.subheader("Registro de anomalías en fases")
    if not df_eventos_linea.empty:
        st.error(f"Se detectaron {len(df_eventos_linea)} eventos fuera de norma en las fases de línea.")
        st.dataframe(df_eventos_linea, width='stretch')
    else:
        st.success("No se detectaron anomalías en tensiones de fase. El suministro se mantuvo dentro de los parámetros.")

    st.divider() 
    st.subheader("Perfil de tensión de neutro")
    with st.container(border=True):
        st.plotly_chart(fig_tension_neutro, width='stretch')
    st.subheader("Registro de anomalías en neutro")
    if not df_eventos_neutro.empty:
        st.error(f"Se detectaron {len(df_eventos_neutro)} eventos fuera de norma en el neutro.")
        st.dataframe(df_eventos_neutro, width='stretch')
    else:
        st.success("No se detectaron anomalías en tensiones de neutro. El suministro se mantuvo dentro de los parámetros.")

else:
    st.warning("Por favor, sube y procesa el archivo CSV desde la página de Inicio primero.")