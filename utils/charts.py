import pandas as pd
import plotly.graph_objects as go

def plot_bandas_trifasico(
    df: pd.DataFrame,
    fases: list[dict],
    prefijo: str | None = "",
    lim_inf: float | None = None,
    lim_sup: float | None = None,
) -> go.Figure:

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