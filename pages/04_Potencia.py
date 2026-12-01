import streamlit as st

from utils.charts import plot_bandas_trifasico
from utils.data_processing import detectar_anomalias, resumir_series


st.title("Análisis de Potencias")

if 'tablas_procesadas' in st.session_state:
    df_potencias = st.session_state['tablas_procesadas']['df_potencias']
    
    # Configuración base
    fases = [
        {"id": "va_full_clasico_total", "nombre": "S Total [VA]", "color": "#1f77b4"},
        {"id": "potencia_activa_total", "nombre": "P Total [W]", "color": "#d62728"},
        {"id": "var_clas_total", "nombre": "Q Total [VAr]", "color": "#2ca02c"},
        {"id": "pf_clasico_total", "nombre": "FP", "color": "#9467bd"},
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

        st.subheader("Potencia Aparente (S)")
        usar_lim_pot_aparente = st.toggle("Evaluar exceso de potencia aparente (lim. superior)", value=False)
        val_lim_pot_aparente= st.number_input(
            "Límite superior Potencia Aparente (VA)", 
            value=50000.0, 
            step=1000.0, 
            format="%.0f",
            disabled=not usar_lim_pot_aparente
        )
        lim_sup_pot_aparente = val_lim_pot_aparente if usar_lim_pot_aparente else None

        st.divider()
        
        st.subheader("Potencia Activa (P)")
        usar_lim_pot_activa = st.toggle("Evaluar exceso de potencia activa (lim. superior)", value=False)
        val_lim_pot_activa= st.number_input(
            "Límite superior Potencia Activa (W)", 
            value=50000.0, 
            step=1000.0, 
            format="%.0f",
            disabled=not usar_lim_pot_activa
        )
        lim_sup_pot_activa = val_lim_pot_activa if usar_lim_pot_activa else None

        st.divider()

        st.subheader("Potencia Reactiva (Q)")
        usar_lim_pot_reactiva = st.toggle("Evaluar exceso de potencia reactiva (lim. superior)", value=False)
        val_lim_pot_reactiva= st.number_input(
            "Límite superior Potencia Reactiva (VAr)", 
            value=50000.0, 
            step=1000.0, 
            format="%.0f",
            disabled=not usar_lim_pot_reactiva
        )
        lim_sup_pot_reactiva = val_lim_pot_reactiva if usar_lim_pot_reactiva else None

        st.divider()

        st.subheader("Factor de potencia")
        usar_lim_fdp = st.toggle("Evaluar bajo factor de potencia (lim. inferior)", value=False)
        val_lim_fdp= st.number_input(
            "Límite inferior factor de potencia",
            min_value=0.00,
            max_value=1.00,
            value=0.85, 
            step=0.05, 
            format="%.2f",
            disabled=not usar_lim_fdp
        )
        lim_inf_fdp = val_lim_fdp if usar_lim_fdp else None

    # ==========================================
    # 3. CÁLCULOS BACKEND
    # ==========================================
    with st.spinner("Procesando gráficos y tablas..."):
        # Tabla estadísticos de resumen
        
        df_resumen_potencias = resumir_series(
            df=df_potencias,
            fases=fases,
        )

        # Gráfico Potencia Aparente
        fig_pot_aparente = plot_bandas_trifasico(
            df=df_potencias, 
            fases=fases[0:1], 
            lim_sup=lim_sup_pot_aparente,
        )
        fig_pot_aparente.update_layout(
            yaxis_title="Potencia Aparente (VA)",
            yaxis={"hoverformat": ".0f", "ticksuffix": " VA"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla Potencia Aparente
        df_eventos_pot_aparente = detectar_anomalias(
            df=df_potencias, 
            fases=fases[0:1],  
            label_unidad="[VA]",
            lim_sup=lim_sup_pot_aparente, 
            label_lim_sup="Sobrecarga",
        )

        # Gráfico Potencia Activa
        fig_pot_activa = plot_bandas_trifasico(
            df=df_potencias, 
            fases=fases[1:2], 
            lim_sup=lim_sup_pot_activa,
        )
        fig_pot_activa.update_layout(
            yaxis_title="Potencia Activa (W)",
            yaxis={"hoverformat": ".0f", "ticksuffix": " W"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla Potencia Activa
        df_eventos_pot_activa = detectar_anomalias(
            df=df_potencias, 
            fases=fases[1:2],  
            label_unidad="[W]",
            lim_sup=lim_sup_pot_activa, 
            label_lim_sup="Sobrecarga",
        )
        
        # Gráfico Potencia Reactiva
        fig_pot_reactiva = plot_bandas_trifasico(
            df=df_potencias, 
            fases=fases[2:3], 
            lim_sup=lim_sup_pot_reactiva,
        )
        fig_pot_reactiva.update_layout(
            yaxis_title="Potencia Reactiva (VAr)",
            yaxis={"hoverformat": ".0f", "ticksuffix": " VAr"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla Potencia Reactiva
        df_eventos_pot_reactiva = detectar_anomalias(
            df=df_potencias, 
            fases=fases[2:3],  
            label_unidad="[VAr]",
            lim_sup=lim_sup_pot_reactiva, 
            label_lim_sup="Sobrecarga",
        )

        # Gráfico Factor de Potencia
        fig_fdp = plot_bandas_trifasico(
            df=df_potencias, 
            fases=fases[3:], 
            lim_inf=lim_inf_fdp,
        )
        fig_fdp.update_layout(
            yaxis_title="Factor de potencia",
            yaxis={"hoverformat": ".0f"},
            margin=dict(l=0, r=0, t=30, b=0),
        )

        # Tabla Factor de Potencia
        df_eventos_fdp = detectar_anomalias(
            df=df_potencias, 
            fases=fases[3:],  
            lim_inf=lim_inf_fdp, 
            label_lim_inf="Bajo factor de potencia",
        )

        # Guardar caché para el reporte automático
        st.session_state['rep_df_resumen_potencias'] = df_resumen_potencias
        st.session_state['rep_fig_pot_aparente'] = fig_pot_aparente
        st.session_state['rep_fig_pot_activa'] = fig_pot_activa
        st.session_state['rep_fig_pot_reactiva'] = fig_pot_reactiva 
        st.session_state['rep_fig_fdp'] = fig_fdp 


    # ==========================================
    # 4. RENDERIZADO VISUAL
    # ==========================================
    
    # --- Pestaña de Gráficos ---
    with tab_graficos:
        st.header("Perfiles de potencias")
        
        st.subheader("1. Potencia Aparente")
        with st.container(border=True):
            st.plotly_chart(fig_pot_aparente, width="stretch")
            
        st.subheader("2. Potencia Activa")
        with st.container(border=True):
            st.plotly_chart(fig_pot_activa, width="stretch")

        st.subheader("3. Potencia Reactiva")
        with st.container(border=True):
            st.plotly_chart(fig_pot_reactiva, width="stretch")

        st.subheader("4. Factor de potencia")
        with st.container(border=True):
            st.plotly_chart(fig_fdp, width="stretch")

    # --- Pestaña de Tablas ---
    with tab_tablas:
        st.header("Estadísticos descriptivos de la potencia")
        st.dataframe(df_resumen_potencias, width="stretch")
        st.divider()

        st.header("Registro de Anomalías")
                
        # ==========================
        # 1. Potencia Aparente
        # ==========================
        st.subheader("1. Potencia Aparente")
        
        if not usar_lim_pot_aparente:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_pot_aparente.empty:
            st.error(f"Se detectaron {len(df_eventos_pot_aparente)} eventos fuera de norma.")
            st.dataframe(df_eventos_pot_aparente, width="stretch")
            
        else:
            st.success("No se detectaron anomalías.El suministro se mantuvo dentro de los parámetros.")

        st.divider()

        # ==========================
        # 2. Potencia Activa
        # ==========================
        st.subheader("2. Potencia Activa")
        
        if not usar_lim_pot_activa:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_pot_activa.empty:
            st.error(f"Se detectaron {len(df_eventos_pot_activa)} eventos fuera de norma.")
            st.dataframe(df_eventos_pot_activa, width="stretch")
            
        else:
            st.success("No se detectaron anomalías.El suministro se mantuvo dentro de los parámetros.")

        st.divider()

        # ==========================
        # 3. Potencia Reactiva
        # ==========================
        st.subheader("3. Potencia Reactiva")
        
        if not usar_lim_pot_reactiva:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_pot_reactiva.empty:
            st.error(f"Se detectaron {len(df_eventos_pot_reactiva)} eventos fuera de norma.")
            st.dataframe(df_eventos_pot_reactiva, width="stretch")
            
        else:
            st.success("No se detectaron anomalías.El suministro se mantuvo dentro de los parámetros.")

        st.divider()

        # ==========================
        # 4. Factor de potencia
        # ==========================
        st.subheader("4. Factor de potencia")
        
        if not usar_lim_fdp:
            st.warning("⚠️ Control de anomalías desactivado. Podés habilitarlo en la pestaña de Configuración.")
            
        elif not df_eventos_fdp.empty:
            st.error(f"Se detectaron {len(df_eventos_fdp)} eventos fuera de norma.")
            st.dataframe(df_eventos_fdp, width="stretch")
            
        else:
            st.success("No se detectaron anomalías.El suministro se mantuvo dentro de los parámetros.")

        st.divider()

else:
    st.warning("Por favor, procesá el archivo CSV desde la página de Inicio primero.")