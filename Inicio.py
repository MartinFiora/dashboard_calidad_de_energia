import streamlit as st
from utils.data_processing import procesar_datos_fluke

# Configuración global de la página (debe ser el primer comando de Streamlit)
st.set_page_config(
    page_title="Dashboard de Calidad de Energía",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título y bienvenida
st.title("⚡ Dashboard de Calidad de Energía")

st.markdown("""
Bienvenido a la plataforma de análisis de redes eléctricas. 

Para comenzar a analizar los datos, cargá tu archivo CSV generado por el analizador de redes Fluke 435:

""")

archivo = st.file_uploader("Subir reporte de Fluke 435 (CSV)", type=["csv"])

st.markdown("""
Una vez cargados los datos, podrás explorar las siguientes secciones:
* **Tensiones:** Perfiles de voltaje y anomalías.
* **Corrientes:** Comportamiento de las cargas y desbalances.
* **Potencia y Energía:** Análisis de potencias activa, reactiva y aparente.
* **Armónicos:** Distorsión armónica (THD) y espectro de frecuencias.
""")

if archivo is not None:
    tablas_procesadas = procesar_datos_fluke(archivo)
    
    st.session_state['df_tensiones'] = tablas_procesadas['df_tensiones']
    st.session_state['df_corrientes'] = tablas_procesadas['df_corrientes']
    st.session_state['df_frecuencia'] = tablas_procesadas['df_frecuencia']
    st.session_state['df_arm_tension'] = tablas_procesadas['df_arm_tension']
    st.session_state['df_arm_corriente'] = tablas_procesadas['df_arm_corriente']
    
    st.success("Archivo cargado y procesado. Navega a las demás pestañas para el análisis.")