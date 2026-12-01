import streamlit as st

from utils.charts import plot_bandas_trifasico, plot_matriz_correlacion
from utils.data_processing import detectar_anomalias, resumir_series


st.title("Análisis de armónicos de corriente")

if 'tablas_procesadas' in st.session_state:
    df_arm_corriente = st.session_state['tablas_procesadas']['df_arm_corriente']
    
    # Configuración base (actualizado a THDi para mantener consistencia visual en gráficos)
    fases_l = [
        {"id": "l1", "nombre": "THDi L1", "color": "#d62728"},
        {"id": "l2", "nombre": "THDi L2", "color": "#1f77b4"},
        {"id": "l3", "nombre": "THDi L3", "color": "#2ca02c"},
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
        st.subheader("Distorsión armónica total de corriente (THDi)")
        usar_lim_sup = st.toggle("Evaluar distorsión armónica (lím. superior)", value=False)
        val_lim_sup = st.number_input(
            "Límite superior (%f)",
            min_value=0.0,
            max_value=100.0, 
            value=10.0, 
            step=1.0, 
            format="%.1f",
            disabled=not usar_lim_sup # Se pone gris si el toggle está apagado
        )
        # Si está habilitado usa el valor, si no, le pasa None al backend
        lim_sup_fase = val_lim_sup if usar_lim_sup else None

    # ==========================================
    # 3. CÁLCULOS BACKEND
    # ==========================================
    with st.spinner("Procesando gráficos y tablas..."):
        # Tabla estadísticos de resumen
        df_resumen_thd = resumir_series(
            df=df_arm_corriente,
            fases=fases_l,
            prefijo="thd_a_",
            label_unidad="[%f]"
        )

        # Gráfico THDi
        fig_arm_corriente = plot_bandas_trifasico(
            df=df_arm_corriente, 
            fases=fases_l,
            prefijo="thd_a_", 
            lim_sup=lim_sup_fase, 
        )
        fig_arm_corriente.update_layout(
            yaxis_title="THDi (%f)",
            yaxis={"hoverformat": ".2f", "ticksuffix": " %f"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Gráfico Heatmap de correlaciones
        fig_arm_heatmap = plot_matriz_correlacion(
            df=df_arm_corriente,
            prefijo="armonicos_corriente"
        ).update_layout(height=800)

        # Tabla THDi
        df_eventos_thd = detectar_anomalias(
            df=df_arm_corriente, 
            fases=fases_l, 
            prefijo="thd_a_",
            label_unidad="[%f]",
            lim_sup=lim_sup_fase, 
            label_lim_sup="Distorsión alta", 
        )

        # Guardar caché para el reporte automático
        st.session_state['rep_df_resumen_thd_a'] = df_resumen_thd
        st.session_state['rep_fig_arm_corriente'] = fig_arm_corriente
        st.session_state['rep_fig_arm_heatmap_a'] = fig_arm_heatmap

    # ==========================================
    # 4. RENDERIZADO VISUAL
    # ==========================================
    
    # --- Pestaña de Gráficos ---
    with tab_graficos:
        st.header("Armónicos de corriente")
        
        st.subheader("1. Distorsión armónica total de corriente (THDi)")
        with st.container(border=True):
            st.plotly_chart(fig_arm_corriente, width="stretch")
            
        st.subheader("2. Matriz de correlación")
        with st.container(border=True):
            st.plotly_chart(fig_arm_heatmap, width="stretch")

    # --- Pestaña de Tablas ---
    with tab_tablas:
        st.header("Estadísticos descriptivos de distorsión armónica total de corriente (THDi)")
        st.dataframe(df_resumen_thd, width="stretch")
        st.divider()

        st.header("Registro de Anomalías")

        # ==========================
        # 1. Distorsión armónica total (THDi)
        # ==========================
        st.subheader("1. Distorsión armónica total de corriente (THDi)")
        
        if not usar_lim_sup:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_thd.empty:
            st.error(f"Se detectaron {len(df_eventos_thd)} eventos fuera de norma.")
            st.dataframe(df_eventos_thd, width="stretch")
            
        else:
            st.success("No se detectaron anomalías. El suministro se mantuvo dentro de los parámetros.")

        st.divider()

else:
    st.warning(
        "Por favor, procesá el archivo CSV desde la página de Inicio primero."
    )