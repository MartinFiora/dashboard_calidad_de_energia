import streamlit as st
from utils.data_processing import procesar_datos_fluke

# Configuración global de la página
st.set_page_config(
    page_title="Dashboard de Calidad de Energía",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título
st.title("⚡ Dashboard de calidad de energía")
st.markdown(""" 
Esta herramienta está pensada para automatizar el análisis, la exploración y 
la generación de reportes a partir de datos registrados con analizadores **Fluke 435 II**.
""")

# ESTADO 1: Ya hay un archivo procesado en memoria
if 'tablas_procesadas' in st.session_state:
    st.success("Archivo cargado y procesado exitosamente.")
    
    st.subheader("Resumen de la medición")
    st.table(st.session_state['tablas_procesadas']['df_metadata'])
    
    st.info("👈 Usá el menú lateral para explorar las variables eléctricas registradas en tu medición.")
    
    # Botón para limpiar todo y subir un archivo nuevo
    if st.button("Cargar un archivo nuevo"):
        st.session_state.clear() # Borra todo de la memoria
        st.rerun()               # Recarga la página instantáneamente

# ESTADO 2: No hay ningún archivo cargado
else:
    st.markdown("Para comenzar a analizar los datos, cargá tu archivo CSV generado por el analizador de redes Fluke 435:")
    
    archivo = st.file_uploader("Subir reporte de Fluke 435 (CSV)", type=["csv"])

    if archivo is not None:
        with st.spinner("Procesando datos..."):
            try:
                # Intenta procesar el archivo
                tablas_procesadas = procesar_datos_fluke(archivo)
                st.session_state['tablas_procesadas'] = tablas_procesadas
                st.rerun()
            except Exception as e:
                # Si ocurre cualquier error en el parseo, muestra esta alerta
                st.error("⚠️ El archivo cargado no coincide con el formato esperado del analizador Fluke 435. Verificá que sea el archivo correcto.")
                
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
        Una vez cargados los datos vas a poder explorar las siguientes secciones:
        - **Tensiones:** Perfiles de tensión de fase/neutro y registro de anomalías.
        - **Corrientes:** Comportamiento de las cargas y detección de sobrecorrientes.
        - **Frecuencia:** Perfil de la frecuencia del sistema y eventos fuera de norma.
        - **Potencias:** Evolución de la potencia activa, reactiva, aparente y factor de potencia.
        - **Armónicos de tensión:** Distorsión armónica total de tensión (THDv) y matriz de correlación.
        - **Armónicos de corriente:** Distorsión armónica total de corriente (THDi) y matriz de correlación.
        - **Reporte:** Resumen general y exportación del informe de calidad de energía en PDF.
        """)
