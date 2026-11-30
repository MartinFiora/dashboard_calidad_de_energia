import streamlit as st
from utils.data_processing import procesar_datos_fluke

# Configuración global de la página
st.set_page_config(
    page_title="Dashboard de Calidad de Energía",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título y bienvenida
st.title("⚡ Dashboard de Calidad de Energía")
st.markdown("Bienvenido a la plataforma de análisis de redes eléctricas.")

# ESTADO 1: Ya hay un archivo procesado en memoria
if 'tablas_procesadas' in st.session_state:
    st.success("Archivo cargado y procesado exitosamente.")
    
    st.subheader("Resumen de la medición")
    st.table(st.session_state['tablas_procesadas']['df_metadata'])
    
    st.info("👈 Utiliza el menú lateral para explorar Tensiones, Corrientes, Potencia y Armónicos.")
    
    # Botón para limpiar todo y subir un archivo nuevo
    if st.button("Cargar un archivo nuevo"):
        st.session_state.clear() # Borra todo de la memoria
        st.rerun()               # Recarga la página instantáneamente

# ESTADO 2: No hay archivo cargado aún
else:
    st.markdown("Para comenzar a analizar los datos, cargá tu archivo CSV generado por el analizador de redes Fluke 435:")
    
    archivo = st.file_uploader("Subir reporte de Fluke 435 (CSV)", type=["csv"])

    # --------- Botón de archivo de prueba ------------
    st.markdown("**¿No tenés un archivo?**")
    if st.button("Cargar archivo de prueba"):
        with st.spinner("Procesando datos de prueba..."):
            # Ruta local local en lugar del archivo subido
            tablas_procesadas = procesar_datos_fluke("data/original_fluke.csv")
            st.session_state['tablas_procesadas'] = tablas_procesadas
            st.rerun()
    # -------------------------------------------------

    st.markdown("""
    Una vez cargados los datos, podrás explorar las siguientes secciones:
    - **Tensiones:** Perfiles de voltaje y anomalías.
    - **Corrientes:** Comportamiento de las cargas y desbalances.
    - **Potencia y Energía:** Análisis de potencias activa, reactiva y aparente.
    - **Armónicos:** Distorsión armónica (THD) y espectro de frecuencias.
    """)

    if archivo is not None:
        with st.spinner("Procesando datos..."):
            tablas_procesadas = procesar_datos_fluke(archivo)
            st.session_state['tablas_procesadas'] = tablas_procesadas
            st.rerun()