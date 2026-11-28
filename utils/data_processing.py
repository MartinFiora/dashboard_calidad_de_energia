import pandas as pd
import janitor
import streamlit as st

@st.cache_data
def procesar_datos_fluke(archivo):
    """
    Lee el archivo CSV subido, ajusta el índice temporal y devuelve un diccionario con las subtablas.
    """
    df_fluke = pd.read_csv(
        archivo,
        encoding="latin1",
        sep=";",
        decimal=",",
        parse_dates=["date"],
        date_format="%d.%m.%Y %H:%M:%S",
        index_col=["date"]
    ).clean_names(strip_underscores=True)

    # Armar las subtablas seleccionando las columnas correspondientes

    df_tensiones = df_fluke.filter(regex=r'^tension_(l[123]n|ng)_') 
    df_corrientes = df_fluke.filter(regex=r'^corriente_(l[123]|n)_')
    df_frecuencia = df_fluke.filter(regex=r'^frecuencia_')
    df_arm_tension = df_fluke.filter(regex=r'^armonicos_tension')
    df_arm_corriente = df_fluke.filter(regex=r'^armonicos_corriente')

    # Retornar todo empaquetado en un diccionario
    return {
        'df_tensiones': df_tensiones,
        'df_corrientes': df_corrientes,
        'df_frecuencia': df_frecuencia,
        'df_arm_tension': df_arm_tension,
        'df_arm_corriente': df_arm_corriente
    }

def detectar_anomalias(
    df: pd.DataFrame,
    fases: list[dict],
    prefijo: str | None = "",
    lim_inf: float | None = None,
    lim_sup: float | None = None,
    label_lim_inf: str | None = "",
    label_lim_sup: str | None = ""
) -> pd.DataFrame:
    
    anomalias = []
    
    for f in fases:
        fase_nombre = f['nombre']
        col_min = f"{prefijo}{f['id']}_min"
        col_max = f"{prefijo}{f['id']}_max"
        
        # 1. Detectar Subtensiones (evaluando los mínimos)
        if lim_inf is not None:
            df_sub = df[df[col_min] < lim_inf]
            for fecha, row in df_sub.iterrows():
                anomalias.append({
                    "Fecha y Hora": fecha,
                    "Fase afectada": fase_nombre,
                    "Valor (V)": round(row[col_min], 2),
                    "Límite (V)": lim_inf,
                    "Tipo evento": label_lim_inf
                })
                
        # 2. Detectar Sobretensiones (evaluando los máximos)
        if lim_sup is not None:
            df_sobre = df[df[col_max] > lim_sup]
            for fecha, row in df_sobre.iterrows():
                anomalias.append({
                    "Fecha y Hora": fecha,
                    "Fase afectada": fase_nombre,
                    "Valor (V)": round(row[col_min], 2),
                    "Límite (V)": lim_sup,
                    "Tipo evento": label_lim_sup
                })
                
    # 3. Convertir a DataFrame y dar formato
    df_anomalias = pd.DataFrame(anomalias)
    
    if not df_anomalias.empty:
        # Ordenar cronológicamente
        df_anomalias = df_anomalias.sort_values("Fecha y Hora").reset_index(drop=True)
        # Ajustar el índice para que arranque en 1 y se llame "Nro evento"
        df_anomalias.index += 1
        df_anomalias.index.name = "Nro evento"
        
        # Formatear la fecha como string para que se lea mejor en la tabla
        df_anomalias["Fecha y Hora"] = df_anomalias["Fecha y Hora"].dt.strftime('%d/%m/%Y %H:%M:%S')
        
    return df_anomalias