import streamlit as st

from utils.charts import plot_bandas_trifasico
from utils.data_processing import detectar_anomalias, resumir_series

st.title("Análisis de la frecuencia de red")

if 'tablas_procesadas' in st.session_state:
    df_frecuencia = st.session_state['tablas_procesadas']['df_frecuencia']
    
    # Configuración base
    fases_frec = [
        {"id": "frecuencia", "nombre": "Frecuencia", "color": "#9467bd"},
    ]

    # ==========================================
    # 1. DEFINICIÓN DE PESTAÑAS
    # ==========================================

    tab_tablas, tab_graficos, tab_config = st.tabs([
        "📊 Tablas y eventos", 
        "📈 Gráficos interactivos", 
        "⚙️ Configuración"
    ])

    # ==========================================
    # 2. CAPTURA DE INPUTS (Pestaña Configuración)
    # ==========================================
    with tab_config:
        st.header("Configuración de límites normativos")
        
        st.subheader("Frecuencia")
        col1, col2 = st.columns(2)
        with col1:
            usar_lim_inf = st.toggle("Evaluar subfrecuencias (lím. inferior)", value=False)
            val_lim_inf = st.number_input(
                "Límite inferior (Hz)",
                min_value=0.0,
                value=49.5, 
                step=0.1, 
                format="%.2f",
                disabled=not usar_lim_inf
            )
            lim_inf_frec = val_lim_inf if usar_lim_inf else None
            
        with col2:
            usar_lim_sup = st.toggle("Evaluar sobrefrecuencias (lím. superior)", value=False)
            val_lim_sup = st.number_input(
                "Límite superior (Hz)", 
                value=50.5,
                min_value=0.0, 
                step=0.1, 
                format="%.2f",
                disabled=not usar_lim_sup
            )
            lim_sup_frec = val_lim_sup if usar_lim_sup else None

    # ==========================================
    # 3. CÁLCULOS BACKEND
    # ==========================================
    with st.spinner("Procesando gráficos y tablas..."):
        # Tabla estadísticos de resumen
        df_resumen_frecuencia = resumir_series(
            df=df_frecuencia,
            fases=fases_frec,
            label_unidad="[Hz]"
        )

        # Gráfico de Frecuencia
        fig_frecuencia = plot_bandas_trifasico(
            df=df_frecuencia, 
            fases=fases_frec, 
            lim_inf=lim_inf_frec, 
            lim_sup=lim_sup_frec,
        )
        fig_frecuencia.update_layout(
            yaxis_title="Frecuencia (Hz)",
            yaxis={"hoverformat": ".2f", "ticksuffix": " Hz"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla de Anomalías
        df_eventos_frecuencia = detectar_anomalias(
            df=df_frecuencia, 
            fases=fases_frec, 
            label_unidad="[Hz]",
            lim_inf=lim_inf_frec, 
            lim_sup=lim_sup_frec, 
            label_lim_inf="Subfrecuencia", 
            label_lim_sup="Sobrefrecuencia",
        )

        # Guardar caché para el reporte automático
        st.session_state['rep_df_resumen_frecuencia'] = df_resumen_frecuencia
        st.session_state['rep_fig_frecuencia'] = fig_frecuencia

    # ==========================================
    # 4. RENDERIZADO VISUAL
    # ==========================================
    
    # --- Pestaña de Gráficos ---
    with tab_graficos:
        st.header("Perfil de Frecuencia")
        
        with st.container(border=True):
            st.plotly_chart(fig_frecuencia, width="stretch")

    # --- Pestaña de Tablas ---
    with tab_tablas:
        st.header("Estadísticos descriptivos de la frecuencia")
        st.dataframe(df_resumen_frecuencia, width="stretch")
        st.divider()

        st.header("Registro de Anomalías")
        
        if not usar_lim_inf and not usar_lim_sup:
            st.warning("⚠️ Control de anomalías de frecuencia desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_frecuencia.empty:
            st.error(
                f"Se detectaron {len(df_eventos_frecuencia)} eventos fuera de norma."
            )
            st.dataframe(df_eventos_frecuencia, width="stretch")
            
            # Aviso de desactivación parcial
            if not usar_lim_inf:
                st.warning("Nota: Las subfrecuencias no se están evaluando.")
            elif not usar_lim_sup:
                st.warning("Nota: Las sobrefrecuencias no se están evaluando.")
                
        else:
            # No hay eventos, pero avisamos si falta evaluar una mitad
            if not usar_lim_inf:
                st.warning("No se detectaron sobrefrecuencias (Control de subfrecuencias desactivado).")
            elif not usar_lim_sup:
                st.warning("No se detectaron subfrecuencias (Control de sobrefrecuencias desactivado).")
            else:
                st.success(
                    "No se detectaron anomalías en la frecuencia. "
                    "El suministro se mantuvo dentro de los parámetros."
                )

else:
    st.warning(
        "Por favor, procesá el archivo CSV desde la página de Inicio primero."
    )