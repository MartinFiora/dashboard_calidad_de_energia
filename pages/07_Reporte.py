import streamlit as st

# CSS para impresión
st.markdown("""
    <style>
    @media print {
        header {visibility: hidden;}
        section[data-testid="stSidebar"] {display: none;}
        [data-testid="stExpander"] {display: none !important;}
        [data-testid="stAlert"] {display: none !important;}

        /* Libera los contenedores principales para que fluyan en varias páginas */
         html, body, .stApp, [data-testid="stAppViewContainer"], .main, .block-container {
            height: auto !important;
            overflow: visible !important;
            position: static !important;
        }
        
        /* Solo quitamos los márgenes para aprovechar el ancho de la hoja */
        .block-container {
            padding-top: 1rem !important; 
            padding-bottom: 1rem !important;
            padding-left: 0 !important;
            padding-right: 0 !important;
            max-width: 100% !important;
        }
    }
    </style>
""", unsafe_allow_html=True)

st.title("📄 Reporte de medición")
st.divider()

if 'tablas_procesadas' in st.session_state:

    # CONTROLES DEL REPORTE
    with st.expander("⚙️ Configuración del reporte", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            inc_tension = st.toggle("Incluir Análisis de Tensiones", value=True)
            inc_corriente = st.toggle("Incluir Análisis de Corrientes", value=True)
            inc_frecuencia = st.toggle("Incluir Análisis de Frecuencia", value=True)
        with col2:
            inc_potencia = st.toggle("Incluir Análisis de Potencias", value=True)
            inc_arm_tension = st.toggle("Incluir Análisis de armónicos de tensión", value=True)
            inc_arm_corriente = st.toggle("Incluir Análisis de armónicos de corriente", value=True)
            
        
        st.info("🖨️ Cuando estés listo, presiona **Ctrl + P** (o Cmd + P en Mac) y selecciona 'Guardar como PDF'.")

    # RENDERIZADO DEL REPORTE
    
    # Metadatos
    st.header("A. Detalles de la medición")
    st.table(st.session_state['tablas_procesadas']['df_metadata'])
    st.divider()

    # Tensiones
    if inc_tension:
        st.header("B. Análisis de tensiones")
        if 'rep_df_resumen_tension' in st.session_state:
            st.markdown("**Tabla B.I. Valores estadísticos para las tensiones de fase y neutro.**")
            st.table(st.session_state['rep_df_resumen_tension'])
            
            # Renderizamos la figura guardada. config={'staticPlot': True} desactiva el hover y zoom para el PDF
            st.plotly_chart(st.session_state['rep_fig_tension_linea'], config={'staticPlot': True}, width=720)
            st.caption("Figura B1. Tensiones de fase. Valor eficaz medio.")
            
            st.plotly_chart(st.session_state['rep_fig_tension_neutro'], config={'staticPlot': True}, width=720)
            st.caption("Figura B2. Tensión de neutro. Valor eficaz medio.")
        else:
            st.warning("⚠️ Los gráficos de tensión aún no se han generado. Visita la pestaña **Tensiones** para configurarlos antes de armar el reporte.")
            
        st.divider()

    # Corrientes
    if inc_corriente:
        st.header("C. Análisis de corrientes")
        
        # Verificamos si los objetos ya existen en caché
        if 'rep_df_resumen_corriente' in st.session_state:
            st.markdown("**Tabla C.I. Valores estadísticos para las corrientes.**")
            st.table(st.session_state['rep_df_resumen_corriente'])
            
            st.plotly_chart(st.session_state['rep_fig_corriente_linea'], config={'staticPlot': True}, width=720)
            st.caption("Figura C1. Corrientes de línea. Valor eficaz medio.")
            
            st.plotly_chart(st.session_state['rep_fig_corriente_neutro'], config={'staticPlot': True}, width=720)
            st.caption("Figura.C2 Corriente de neutro. Valor eficaz medio.")
        else:
            st.warning("⚠️ Los gráficos de corriente aún no se han generado. Visita la pestaña **Corrientes** para configurarlos antes de armar el reporte.")
            
        st.divider()
        
    # Frecuencia
    if inc_frecuencia:
        st.header("D. Análisis de frecuencia")
        if 'rep_df_resumen_frecuencia' in st.session_state:
            st.markdown("**Tabla D.I. Valores estadísticos para la frecuencia de red.**")
            st.table(st.session_state['rep_df_resumen_frecuencia'])
            
            st.plotly_chart(st.session_state['rep_fig_frecuencia'], config={'staticPlot': True}, width=720)
            st.caption("Figura D.1. Frecuencia del sistema.")
        else:
            st.warning("⚠️ Los gráficos de frecuencia aún no se han generado. Visita la pestaña **Frecuencia**.")
        st.divider()

    # Potencias
    if inc_potencia:
        st.header("E. Análisis de potencias")
        if 'rep_df_resumen_potencias' in st.session_state:
            st.markdown("**Tabla E.I. Valores estadísticos de potencia y factor de potencia.**")
            st.table(st.session_state['rep_df_resumen_potencias'])
            
            st.plotly_chart(st.session_state['rep_fig_pot_activa'], config={'staticPlot': True}, width=720)
            st.caption("Figura E.1. Perfil de Potencia Activa (kW).")
            
            st.plotly_chart(st.session_state['rep_fig_pot_reactiva'], config={'staticPlot': True}, width=720)
            st.caption("Figura E.2. Perfil de Potencia Reactiva (kVAR).")
            
            st.plotly_chart(st.session_state['rep_fig_pot_aparente'], config={'staticPlot': True}, width=720)
            st.caption("Figura E.3. Perfil de Potencia Aparente (kVA).")
            
            st.plotly_chart(st.session_state['rep_fig_fdp'], config={'staticPlot': True}, width=720)
            st.caption("Figura E.4. Evolución del Factor de Potencia.")
        else:
            st.warning("⚠️ Los gráficos de potencia aún no se han generado. Visita la pestaña **Potencia**.")
        st.divider()

    # Armónicos de Tensión
    if inc_arm_tension:
        st.header("F. Análisis de armónicos de tensión")
        if 'rep_df_resumen_thd_v' in st.session_state:
            st.markdown("**Tabla F.I. Valores estadísticos de Distorsión Armónica Total de Tensión (THDv).**")
            st.table(st.session_state['rep_df_resumen_thd_v'])
            
            st.plotly_chart(st.session_state['rep_fig_arm_tension'], config={'staticPlot': True}, width=720)
            st.caption("Figura F.1. Perfil de THDv.")
            
            st.plotly_chart(st.session_state['rep_fig_arm_heatmap_v'], config={'staticPlot': True}, width=720)
            st.caption("Figura F.2. Matriz de correlación de armónicos de tensión.")
        else:
            st.warning("⚠️ Los gráficos de armónicos de tensión aún no se han generado. Visita la pestaña correspondiente.")
        st.divider()

    # Armónicos de Corriente
    if inc_arm_corriente:
        st.header("G. Análisis de armónicos de corriente")
        if 'rep_df_resumen_thd_a' in st.session_state:
            st.markdown("**Tabla G.I. Valores estadísticos de Distorsión Armónica Total de Corriente (THDi).**")
            st.table(st.session_state['rep_df_resumen_thd_a'])
            
            st.plotly_chart(st.session_state['rep_fig_arm_corriente'], config={'staticPlot': True}, width=720)
            st.caption("Figura G.1. Perfil de THDi.")
            
            st.plotly_chart(st.session_state['rep_fig_arm_heatmap_a'], config={'staticPlot': True}, width=720)
            st.caption("Figura G.2. Matriz de correlación de armónicos de corriente.")
        else:
            st.warning("⚠️ Los gráficos de armónicos de corriente aún no se han generado. Visita la pestaña correspondiente.")
        st.divider()

else:
    st.warning("Por favor, subí y procesá un archivo desde la página 'Inicio' primero.")