"""
03_graficas.py
Genera las figuras principales del proyecto a partir de la base limpia
y la tabla de resultados MCO:
  1) resultados/fig1_coeficientes_mco.png
  2) resultados/fig2_distribucion_duracion.png

Compatible con: Google Colab, Jupyter, VS Code y terminal.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def encontrar_archivo(nombre: str, subcarpetas=("datos", "resultados")) -> Path:
    """Busca el archivo en rutas habituales (Colab, Jupyter, consola, VS Code)."""
    bases = [Path.cwd()]
    if "__file__" in globals():
        bases.insert(0, Path(__file__).resolve().parents[1])

    for base in bases:
        candidatos = [base / nombre]
        for sub in subcarpetas:
            candidatos.extend([base / sub / nombre, base.parent / sub / nombre])
        for c in candidatos:
            if c.exists():
                return c
    raise FileNotFoundError(
        f"No se encontró '{nombre}'. Ejecuta primero 01_limpieza.py y 02_estimacion_mco.py."
    )


def carpeta_resultados() -> Path:
    if "__file__" in globals():
        out = Path(__file__).resolve().parents[1] / "resultados"
    else:
        out = Path.cwd() / "resultados"
    out.mkdir(parents=True, exist_ok=True)
    return out


def configurar_estilo() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def graficar_coeficientes(tabla: pd.DataFrame, ruta_salida: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.0, 5.2), dpi=150)

    modelos_orden = ["M1_simple", "M2_controles", "M3_ef_estatales"]
    etiquetas_modelos = [
        "M1: Simple\n(sin controles)",
        "M2: + Controles\nsociodemográficos",
        "M3: + Controles\ny EF estatales (32)",
    ]
    y_base = np.arange(len(modelos_orden))[::-1]

    estilos = {
        "uno_prof": {
            "label": "Uno profesionista",
            "color": "#1f5a8a",
            "marker": "o",
            "offset": 0.15,
        },
        "ambos_prof": {
            "label": "Ambos profesionistas",
            "color": "#c0392b",
            "marker": "s",
            "offset": -0.15,
        },
    }

    for var, cfg in estilos.items():
        sub = tabla[tabla["variable"] == var].set_index("modelo").loc[modelos_orden]
        y_pos = y_base + cfg["offset"]
        x_vals = sub["coef"].values
        err_low = x_vals - sub["ic95_inf"].values
        err_high = sub["ic95_sup"].values - x_vals

        ax.errorbar(
            x_vals,
            y_pos,
            xerr=[err_low, err_high],
            fmt=cfg["marker"],
            color=cfg["color"],
            ecolor=cfg["color"],
            elinewidth=2,
            capsize=4,
            markersize=7,
            label=cfg["label"],
            zorder=3,
        )

        for x, y, lo, hi in zip(x_vals, y_pos, sub["ic95_inf"].values, sub["ic95_sup"].values):
            ax.annotate(
                f"{x:.2f} [{lo:.2f}, {hi:.2f}]",
                xy=(x, y),
                xytext=(0, 8 if cfg["offset"] > 0 else -14),
                textcoords="offset points",
                ha="center",
                fontsize=8.5,
                color=cfg["color"],
                fontweight="bold",
            )

    ax.axvline(0, color="#555555", linestyle="--", linewidth=1.1, zorder=1)
    ax.set_yticks(y_base)
    ax.set_yticklabels(etiquetas_modelos, fontsize=9.5)
    ax.set_xlim(-6.2, 0.5)
    ax.set_ylim(-0.6, 2.65)
    ax.set_xlabel(
        "Diferencia estimada en duración legal del matrimonio (años) respecto a ningún profesionista",
        fontsize=9.5,
    )
    ax.set_title(
        "Diferencia condicional en duración del matrimonio según escolaridad superior (MCO)",
        fontsize=11,
        fontweight="bold",
        pad=12,
        loc="left",
    )
    ax.grid(axis="x", linestyle=":", alpha=0.5, zorder=0)
    ax.legend(frameon=True, facecolor="white", edgecolor="#dddddd", loc="lower left", fontsize=9.5)

    n_obs = int(tabla["n_obs"].iloc[0])
    fig.text(
        0.02,
        0.015,
        f"Fuente: Elaboración propia con microdatos de Estadística de Divorcios 2025 (INEGI, N = {n_obs:,}).\n"
        "Intervalos de confianza al 95 % con errores estándar agrupados por entidad federativa (32 clústeres). Alcance descriptivo (no causal).",
        fontsize=8,
        color="#555555",
    )

    plt.tight_layout(rect=[0, 0.08, 1, 1])
    plt.savefig(ruta_salida, dpi=200)
    plt.close()


def graficar_distribucion(df: pd.DataFrame, ruta_salida: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.0, 5.0), dpi=150)

    grupos = [
        df.loc[df["num_prof"] == 0, "dura_anios"].values,
        df.loc[df["num_prof"] == 1, "dura_anios"].values,
        df.loc[df["num_prof"] == 2, "dura_anios"].values,
    ]
    etiquetas_g = [
        f"Ninguno profesionista\n(n = {len(grupos[0]):,})",
        f"Uno profesionista\n(n = {len(grupos[1]):,})",
        f"Ambos profesionistas\n(n = {len(grupos[2]):,})",
    ]
    colores_g = ["#6c7a89", "#1f5a8a", "#c0392b"]

    bp = ax.boxplot(
        grupos,
        positions=[0, 1, 2],
        widths=0.42,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "white", "linewidth": 2},
        whiskerprops={"color": "#444444", "linewidth": 1.2},
        capprops={"color": "#444444", "linewidth": 1.2},
    )

    for patch, color in zip(bp["boxes"], colores_g):
        patch.set_facecolor(color)
        patch.set_alpha(0.84)
        patch.set_edgecolor("#333333")

    for i, g in enumerate(grupos):
        media = np.mean(g)
        mediana = np.median(g)
        ax.scatter(
            [i],
            [media],
            marker="D",
            color="#f1c40f",
            edgecolor="#222222",
            s=55,
            zorder=5,
            label="Media" if i == 0 else None,
        )
        ax.text(
            i + 0.25,
            media,
            f"Media: {media:.2f}\nMediana: {mediana:.0f}",
            va="center",
            ha="left",
            fontsize=8.5,
            color="#222222",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#cccccc", alpha=0.92),
        )

    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(etiquetas_g, fontsize=9.5)
    ax.set_xlim(-0.48, 2.82)
    ax.set_ylabel("Duración legal del matrimonio (años)", fontsize=9.5)
    ax.set_title(
        "Distribución de la duración legal del matrimonio por escolaridad superior (2025)",
        fontsize=11,
        fontweight="bold",
        pad=12,
        loc="left",
    )
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(frameon=True, facecolor="white", edgecolor="#dddddd", loc="upper right", fontsize=9.5)

    fig.text(
        0.02,
        0.015,
        f"Fuente: Elaboración propia con microdatos de Estadística de Divorcios 2025 (INEGI, N = {len(df):,}).\n"
        "Cajas: rango intercuartílico (P25–P75); línea blanca: mediana; rombo amarillo: media. Valores atípicos omitidos para claridad visual.",
        fontsize=8,
        color="#555555",
    )

    plt.tight_layout(rect=[0, 0.08, 1, 1])
    plt.savefig(ruta_salida, dpi=200)
    plt.close()


def main() -> None:
    configurar_estilo()
    ruta_limpio = encontrar_archivo("divorcios_2025_limpio.csv")
    ruta_tabla = encontrar_archivo("tabla_regresion_mco.csv")
    out_dir = carpeta_resultados()

    df = pd.read_csv(ruta_limpio)
    tabla = pd.read_csv(ruta_tabla)

    fig1 = out_dir / "fig1_coeficientes_mco.png"
    fig2 = out_dir / "fig2_distribucion_duracion.png"

    graficar_coeficientes(tabla, fig1)
    graficar_distribucion(df, fig2)

    print(f"Gráficas guardadas en:\n  - {fig1}\n  - {fig2}")


if __name__ == "__main__":
    main()
