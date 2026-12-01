import streamlit as st

from utils.charts import plot_bandas_trifasico
from utils.data_processing import detectar_anomalias, resumir_series


st.title("Análisis de Tensiones")

if 'tablas_procesadas' in st.session_state:
    df_tensiones = st.session_state['tablas_procesadas']['df_tensiones']
    
    # Configuración base
    fases_ln = [
        {"id": "l1n", "nombre": "L1", "color": "#d62728"},
        {"id": "l2n", "nombre": "L2", "color": "#1f77b4"},
        {"id": "l3n", "nombre": "L3", "color": "#2ca02c"},
        {"id": "ng", "nombre": "NG", "color": "#9467bd"},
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
        
        st.subheader("Tensiones de Fase (L1, L2, L3)")
        col1, col2 = st.columns(2)
        with col1:
            usar_lim_inf = st.toggle("Evaluar subtensiones (lím. inferior)", value=False)
            val_lim_inf = st.number_input(
                "Límite inferior (V)", 
                value=198.0, 
                step=1.0, 
                format="%.2f",
                disabled=not usar_lim_inf # Se pone gris si el toggle está apagado
            )
            # Si está habilitado usa el valor, si no, le pasa None al backend
            lim_inf_fase = val_lim_inf if usar_lim_inf else None
            
        with col2:
            usar_lim_sup = st.toggle("Evaluar sobretensiones (lím. superior)", value=False)
            val_lim_sup = st.number_input(
                "Límite superior (V)", 
                value=242.0, 
                step=1.0, 
                format="%.2f",
                disabled=not usar_lim_sup
            )
            lim_sup_fase = val_lim_sup if usar_lim_sup else None
            
        st.divider()
        
        st.subheader("Tensión de Neutro (NG)")
        usar_lim_neutro = st.toggle("Evaluar sobretensión en neutro", value=False)
        val_lim_neutro = st.number_input(
            "Límite superior Neutro (V)", 
            value=4.4, 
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
            prefijo="tension_", 
            lim_inf=lim_inf_fase, 
            lim_sup=lim_sup_fase,
        )
        fig_tension_linea.update_layout(
            yaxis_title="Tensión (V)",
            yaxis={"hoverformat": ".2f", "ticksuffix": " V"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla Fase
        df_eventos_linea = detectar_anomalias(
            df=df_tensiones, 
            fases=fases_ln[0:3], 
            prefijo="tension_",
            label_unidad="[V]",
            lim_inf=lim_inf_fase, 
            lim_sup=lim_sup_fase, 
            label_lim_inf="Subtensión", 
            label_lim_sup="Sobretensión",
        )

        # Gráfico Neutro
        fig_tension_neutro = plot_bandas_trifasico(
            df=df_tensiones, 
            fases=fases_ln[3:], 
            prefijo="tension_", 
            lim_sup=lim_sup_neutro,
        )
        fig_tension_neutro.update_layout(
            yaxis_title="Tensión (V)",
            yaxis={"hoverformat": ".2f", "ticksuffix": " V"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla Neutro
        df_eventos_neutro = detectar_anomalias(
            df=df_tensiones, 
            fases=fases_ln[3:], 
            prefijo="tension_", 
            label_unidad="[V]",
            lim_sup=lim_sup_neutro, 
            label_lim_sup="Sobretensión",
        )

        # Guardar caché para el reporte automático
        st.session_state['rep_df_resumen_tension'] = df_resumen_tension
        st.session_state['rep_fig_tension_linea'] = fig_tension_linea
        st.session_state['rep_fig_tension_neutro'] = fig_tension_neutro

    # ==========================================
    # 4. RENDERIZADO VISUAL
    # ==========================================
    
    # --- Pestaña de Gráficos ---
    with tab_graficos:
        st.header("Perfiles de Tensión")
        
        st.subheader("1. Tensión de linea")
        with st.container(border=True):
            st.plotly_chart(fig_tension_linea, width="stretch")
            
        st.subheader("2. Tensión de neutro")
        with st.container(border=True):
            st.plotly_chart(fig_tension_neutro, width="stretch")

    # --- Pestaña de Tablas ---
    with tab_tablas:
        st.header("Estadísticos descriptivos de la tensión")
        st.dataframe(df_resumen_tension, width="stretch")
        st.divider()

        st.header("Registro de Anomalías")

        # ==========================
        # 1. Tensión de línea
        # ==========================
        st.subheader("1. Tensión de línea")
        
        if not usar_lim_inf and not usar_lim_sup:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_linea.empty:
            st.error(
                f"Se detectaron {len(df_eventos_linea)} eventos fuera de norma en las fases de línea."
            )
            st.dataframe(df_eventos_linea, width="stretch")
            # Aviso de desactivación parcial si hubo eventos de un tipo pero el otro estaba apagado
            if not usar_lim_inf:
                st.warning("Nota: Las subtensiones no se están evaluando.")
            elif not usar_lim_sup:
                st.warning("Nota: Las sobretensiones no se están evaluando.")
                
        else:
            # No hay eventos, pero se avisa si falta evaluar una mitad
            if not usar_lim_inf:
                st.warning("No se detectaron sobretensiones (Control de subtensiones desactivado).")
            elif not usar_lim_sup:
                st.warning("No se detectaron subtensiones (Control de sobretensiones desactivado).")
            else:
                st.success(
                    "No se detectaron anomalías en tensiones de fase. "
                    "El suministro se mantuvo dentro de los parámetros."
                )
                
        st.divider()
        
        # ==========================
        # 2. Tensión de neutro
        # ==========================
        st.subheader("2. Tensión de neutro")
        
        if not usar_lim_neutro:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_neutro.empty:
            st.error(
                f"Se detectaron {len(df_eventos_neutro)} eventos fuera de norma en el neutro."
            )
            st.dataframe(df_eventos_neutro, width="stretch")
            
        else:
            st.success(
                "No se detectaron anomalías en tensiones de neutro. "
                "El suministro se mantuvo dentro de los parámetros."
            )

else:
    st.warning(
        "Por favor, procesá el archivo CSV desde la página de Inicio primero."
    )