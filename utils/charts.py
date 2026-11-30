import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform

def plot_bandas_trifasico(
    df: pd.DataFrame,
    fases: list[dict],
    prefijo: str | None = "",
    lim_inf: float | None = None,
    lim_sup: float | None = None,
) -> go.Figure:
    """
    Genera un gráfico interactivo temporal (Plotly) de variables eléctricas por fase. 
    Dibuja el valor medio como línea continua y sombrea el área entre los registros 
    mínimos y máximos de cada intervalo. Si se definen límites normativos, traza 
    líneas de referencia horizontales y resalta los valores atípicos (outliers) con marcadores.
    """
    fig = go.Figure()

    for f in fases:
        col_max = f"{prefijo}{f['id']}_max"
        col_min = f"{prefijo}{f['id']}_min"
        col_med = f"{prefijo}{f['id']}_med"
        grupo = f["nombre"]

        # 1. Límite superior de la banda
        fig.add_trace(
            go.Scatter(
                x=df.index,  
                y=df[col_max],
                mode="lines",
                line={"width": 0},
                legendgroup=grupo,
                showlegend=False,
                name=f"{grupo} Max",
            )
        )

        # 2. Límite inferior + banda sombreada
        fig.add_trace(
            go.Scatter(
                x=df.index,  
                y=df[col_min],
                mode="lines",
                line={"width": 0},
                fill="tonexty",
                fillcolor=f"{f['color']}4D",
                legendgroup=grupo,
                showlegend=False,
                name=f"{grupo} Min",
            )
        )

        # 3. Línea de valor medio
        fig.add_trace(
            go.Scatter(
                x=df.index,  
                y=df[col_med],
                mode="lines",
                name=f"{grupo} Media",
                legendgroup=grupo,
                line={"color": f["color"], "width": 1.8},
            )
        )

        # 4. Outliers inferiores
        if lim_inf is not None:
            df_outlier = df[df[col_min] < lim_inf]
            if not df_outlier.empty:
                fig.add_trace(
                    go.Scatter(
                        x=df_outlier.index,  
                        y=df_outlier[col_min],
                        mode="markers",
                        marker={
                            "color": f["color"],
                            "size": 10,
                            "symbol": "triangle-down",
                        },
                        legendgroup=grupo,
                        showlegend=False,
                        name=f"Evento en {grupo}",
                    )
                )

        # 5. Outliers superiores
        if lim_sup is not None:
            df_outlier = df[df[col_max] > lim_sup]
            if not df_outlier.empty:
                fig.add_trace(
                    go.Scatter(
                        x=df_outlier.index,  
                        y=df_outlier[col_max],
                        mode="markers",
                        marker={
                            "color": f["color"],
                            "size": 10,
                            "symbol": "triangle-up",
                        },
                        legendgroup=grupo,
                        showlegend=False,
                        name=f"Evento en {grupo}",
                    )
                )

    if lim_inf:
        fig.add_hline(y=lim_inf, line_dash="dash", line_color="crimson", line_width=1.5)

    if lim_sup:
        fig.add_hline(y=lim_sup, line_dash="dash", line_color="crimson", line_width=1.5)

    fig.update_layout(
        hovermode="x unified",
        template="plotly_white",
        legend={"orientation": "h", "y": 1.05, "x": 0},
        dragmode="pan",
    )

    fig.update_xaxes(tickformat="%d/%m %H:%M")

    return fig


def plot_matriz_correlacion(
    df: pd.DataFrame,
    prefijo: str = "",
) -> go.Figure:
    """
    Genera un mapa de calor interactivo de Plotly que representa la matriz 
    de correlación de Pearson para las variables filtradas (ej. armónicos). Aplica 
    clustering jerárquico para reordenar la matriz automáticamente, agrupando 
    visualmente las variables que presentan comportamientos correlacionados.
    """
    # 1. Filtrar variables y descartar columnas con ceros
    df_arm = df.filter(regex=rf"^(?!.*ng){prefijo}.*med").loc[:, lambda x: (x != 0).any()]

    # 2. Limpieza y formato de nombres de columnas
    df_arm.columns = (
        df_arm.columns
        .str.replace(prefijo, "H", regex=False)
        .str.replace("_med", "", regex=False)
        .str.upper()
    )
    
    # 3. Cálculo de la matriz de correlación
    corr = df_arm.corr(method="pearson")

    # 4. Clustering jerárquico para ordenar la matriz
    dist = 1 - corr.abs()
    z_cluster = linkage(squareform(dist, checks=False), method="complete")
    orden = corr.columns[leaves_list(z_cluster)]
    corr_ordenada = corr.loc[orden, orden]

    # 5. Generación del heatmap
    fig = px.imshow(
        corr_ordenada,
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        text_auto=".2f",
        aspect="equal",
    )
    
    fig.update_coloraxes(showscale=False)

    return fig