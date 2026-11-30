import locale
import pandas as pd
import janitor
import streamlit as st

@st.cache_data
def procesar_datos_fluke(archivo):
    """
    Lee y procesa el archivo CSV generado por el analizador Fluke 435.
    Limpia los nombres de las columnas, formatea el índice temporal, calcula 
    los metadatos de la medición (duración, intervalos, muestras) y segmenta 
    los datos en subtablas específicas por magnitud (tensiones, corrientes, 
    frecuencia y armónicos). Retorna un diccionario con los DataFrames resultantes.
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

    # ==========================================
    # CÁLCULO DE METADATOS
    # ==========================================
    
    try:
        locale.setlocale(locale.LC_TIME, "es_ES.utf8") 
    except locale.Error:
        pass # Falla silenciosamente y usa el idioma por defecto si el español no está instalado
    
    inicio_dt = df_fluke.index.min()
    fin_dt = df_fluke.index.max()
    duracion_dias = (fin_dt - inicio_dt) / pd.Timedelta(days=1)
    muestras = len(df_fluke)
    dt_minutos = df_fluke.index.diff().min().total_seconds()/60
    dt_str = f"{dt_minutos:.1f} min"
    # %A: Día de la semana, %d: Día del mes, %B: Mes, %Y: Año, %H:%M:%S: Hora
    formato = "%A %d de %B de %Y, %H:%M:%S hs"
    
    metadata = {
        "Medidor:": "Fluke435",
        "Inicio:": inicio_dt.strftime(formato).capitalize(),
        "Fin:": fin_dt.strftime(formato).capitalize(),
        "Duración:": f"{duracion_dias:.3f} días",
        "Muestras:": str(muestras),
        "dT:": dt_str
    }
    
    df_metadata = pd.Series(metadata, name="Valor").to_frame()

    # Armar las subtablas seleccionando las columnas correspondientes

    df_tensiones = df_fluke.filter(regex=r'^tension_(l[123]n|ng)_') 
    df_corrientes = df_fluke.filter(regex=r'^corriente_(l[123]|n)_')
    df_frecuencia = df_fluke.filter(regex=r'^frecuencia_')
    df_potencias = df_fluke.filter(regex=r'^(potencia_activa|va_full_clasico|var_clas|pf_clasico)_total_')
    df_arm_tension = df_fluke.filter(regex=r'^(?!.*ng)(thd_v|armonicos_tension)')
    df_arm_corriente = df_fluke.filter(regex=r'^(?!.*_n_)(thd_a|armonicos_corriente)')

    # Retornar todo empaquetado en un diccionario
    return {
        'df_tensiones': df_tensiones,
        'df_corrientes': df_corrientes,
        'df_frecuencia': df_frecuencia,
        'df_potencias': df_potencias,
        'df_arm_tension': df_arm_tension,
        'df_arm_corriente': df_arm_corriente,
        'df_metadata': df_metadata
    }

def detectar_anomalias(
    df: pd.DataFrame,
    fases: list[dict],
    prefijo: str | None = "",
    label_unidad: str | None = "",
    lim_inf: float | None = None,
    lim_sup: float | None = None,
    label_lim_inf: str | None = "",
    label_lim_sup: str | None = ""
) -> pd.DataFrame:
    """
    Escanea las series temporales de un DataFrame para identificar las mediciones 
    que superan el límite superior o caen por debajo del límite inferior definidos. 
    Devuelve un DataFrame estructurado y ordenado cronológicamente con el registro 
    detallado de cada evento (fecha, fase afectada, valor registrado y límite sobrepasado).
    """
    anomalias = []
    
    for f in fases:
        fase_nombre = f['nombre']
        col_min = f"{prefijo}{f['id']}_min"
        col_max = f"{prefijo}{f['id']}_max"
        
        # 1. Detectar valores por debajo del limite
        if lim_inf is not None:
            df_sub = df[df[col_min] < lim_inf]
            for fecha, row in df_sub.iterrows():
                anomalias.append({
                    "Fecha y Hora": fecha,
                    "Fase afectada": fase_nombre,
                    f"Valor {label_unidad}": round(row[col_min], 2),
                    f"Límite {label_unidad}": lim_inf,
                    "Tipo evento": label_lim_inf
                })
                
        # 2. Detectar valores por encima del limite
        if lim_sup is not None:
            df_sobre = df[df[col_max] > lim_sup]
            for fecha, row in df_sobre.iterrows():
                anomalias.append({
                    "Fecha y Hora": fecha,
                    "Fase afectada": fase_nombre,
                    f"Valor {label_unidad}": round(row[col_max], 2),
                    f"Límite {label_unidad}": lim_sup,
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

def resumir_series(
    df: pd.DataFrame,
    fases: list[dict],
    prefijo: str | None = "",
    label_unidad: str | None = ""
) -> pd.DataFrame:
    """
    Calcula estadísticos descriptivos clave (mínimo, máximo, promedio, 
    desviación estándar, coeficiente de variación y percentiles 90/95/99) 
    para los valores medios de las fases especificadas. Retorna un DataFrame 
    formateado para la interfaz, con los estadísticos como filas y las fases como columnas.
    """
    resumen = {}
    
    for f in fases:

        col_id = f"{prefijo}{f['id']}_med"
        if col_id in df.columns:
            s = df[col_id].dropna()
            if s.empty:
                continue
            col_name = f"{f['nombre']} med {label_unidad}"
            
            # Cálculo de los estadísticos de interés
            resumen[col_name] = {
                "Valor Mínimo": round(s.min(), 3),
                "Fecha Mínimo": s.idxmin().strftime("%d-%m %H:%M:%S"),
                "Valor Máximo": round(s.max(), 3),
                "Fecha Máximo": s.idxmax().strftime("%d-%m %H:%M:%S"),
                "Valor Promedio": round(s.mean(), 3),
                "Desv. Est.": round(s.std(), 3),
                "Coef. Variación [%]": round((s.std() / s.mean()) * 100, 3) if s.mean() != 0 else 0.0,
                "Percentil 90": round(s.quantile(0.90), 3),
                "Percentil 95": round(s.quantile(0.95), 3),
                "Percentil 99": round(s.quantile(0.99), 3),
            }
            
    # Conversión del diccionario a DataFrame
    return pd.DataFrame(resumen)
    