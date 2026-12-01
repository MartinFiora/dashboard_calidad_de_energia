import streamlit as st

from utils.charts import plot_bandas_trifasico
from utils.data_processing import detectar_anomalias, resumir_series

st.title("Análisis de Corrientes")

if 'tablas_procesadas' in st.session_state:
    df_corrientes = st.session_state['tablas_procesadas']['df_corrientes']
    
    # Configuración base
    fases_l = [
        {"id": "l1", "nombre": "L1", "color": "#d62728"},
        {"id": "l2", "nombre": "L2", "color": "#1f77b4"},
        {"id": "l3", "nombre": "L3", "color": "#2ca02c"},
        {"id": "n", "nombre": "N", "color": "#9467bd"},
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
        
        st.subheader("Corrientes de Fase (L1, L2, L3)")
        usar_lim_sup_fase = st.toggle("Evaluar sobrecorrientes en línea (lím. superior)", value=False)
        val_lim_sup_fase = st.number_input(
            "Límite superior (A)", 
            value=100.0, 
            step=1.0, 
            format="%.2f",
            disabled=not usar_lim_sup_fase
        )
        lim_sup_fase = val_lim_sup_fase if usar_lim_sup_fase else None
            
        st.divider()
        
        st.subheader("Corriente de Neutro (N)")
        usar_lim_neutro = st.toggle("Evaluar sobrecorriente en neutro", value=False)
        val_lim_neutro = st.number_input(
            "Límite superior Neutro (A)", 
            value=20.0, 
            step=1.0, 
            format="%.2f",
            disabled=not usar_lim_neutro
        )
        lim_sup_neutro = val_lim_neutro if usar_lim_neutro else None

    # ==========================================
    # 3. CÁLCULOS BACKEND
    # ==========================================
    with st.spinner("Procesando gráficos y tablas..."):
        # Tabla estadísticos de resumen
        df_resumen_corriente = resumir_series(
            df=df_corrientes,
            fases=fases_l,
            prefijo="corriente_",
            label_unidad="[A]"
        )

        # Gráfico Fase
        fig_corriente_linea = plot_bandas_trifasico(
            df=df_corrientes, 
            fases=fases_l[0:3], 
            prefijo="corriente_", 
            lim_sup=lim_sup_fase,
        )
        fig_corriente_linea.update_layout(
            yaxis_title="Corriente (A)",
            yaxis={"hoverformat": ".2f", "ticksuffix": " A"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla Fase
        df_eventos_linea = detectar_anomalias(
            df=df_corrientes, 
            fases=fases_l[0:3], 
            prefijo="corriente_", 
            label_unidad="[A]",
            lim_sup=lim_sup_fase, 
            label_lim_sup="Sobrecorriente",
        )

        # Gráfico Neutro
        fig_corriente_neutro = plot_bandas_trifasico(
            df=df_corrientes, 
            fases=fases_l[3:], 
            prefijo="corriente_", 
            lim_sup=lim_sup_neutro,
        )
        fig_corriente_neutro.update_layout(
            yaxis_title="Corriente (A)",
            yaxis={"hoverformat": ".2f", "ticksuffix": " A"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla Neutro
        df_eventos_neutro = detectar_anomalias(
            df=df_corrientes, 
            fases=fases_l[3:], 
            label_unidad="[A]",
            prefijo="corriente_", 
            lim_sup=lim_sup_neutro, 
            label_lim_sup="Sobrecorriente",
        )

        # Guardar caché para el reporte automático
        st.session_state['rep_df_resumen_corriente'] = df_resumen_corriente
        st.session_state['rep_fig_corriente_linea'] = fig_corriente_linea
        st.session_state['rep_fig_corriente_neutro'] = fig_corriente_neutro

    # ==========================================
    # 4. RENDERIZADO VISUAL
    # ==========================================
    
    # --- Pestaña de Gráficos ---
    with tab_graficos:
        st.header("Perfiles de Corriente")
        
        st.subheader("1. Corriente de línea")
        with st.container(border=True):
            st.plotly_chart(fig_corriente_linea, width="stretch")
            
        st.subheader("2. Corriente de neutro")
        with st.container(border=True):
            st.plotly_chart(fig_corriente_neutro, width="stretch")

    # --- Pestaña de Tablas ---
    with tab_tablas:
        st.header("Estadísticos descriptivos de la corriente")
        st.dataframe(df_resumen_corriente, width="stretch")
        st.divider()

        st.header("Registro de Anomalías")

        # ==========================
        # 1. Corriente de línea
        # ==========================
        st.subheader("1. Corriente de línea")
        
        if not usar_lim_sup_fase:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_linea.empty:
            st.error(
                f"Se detectaron {len(df_eventos_linea)} eventos fuera de norma en las fases de línea."
            )
            st.dataframe(df_eventos_linea, width="stretch")
                
        else:
            st.success(
                "No se detectaron anomalías en corrientes de fase. "
                "El suministro se mantuvo dentro de los parámetros."
            )
                
        st.divider()
        
        # ==========================
        # 2. Corriente de neutro
        # ==========================
        st.subheader("2. Corriente de neutro")
        
        if not usar_lim_neutro:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_neutro.empty:
            st.error(
                f"Se detectaron {len(df_eventos_neutro)} eventos fuera de norma en el neutro."
            )
            st.dataframe(df_eventos_neutro, width="stretch")
            
        else:
            st.success(
                "No se detectaron anomalías en corrientes de neutro. "
                "El suministro se mantuvo dentro de los parámetros."
            )

else:
    st.warning(
        "Por favor, procesá el archivo CSV desde la página de Inicio primero."
    )