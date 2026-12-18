"""
02_estimacion_mco.py
Estimación MCO progresiva, diagnósticos de heterocedasticidad,
verificación independiente (statsmodels vs numpy) y pruebas de robustez.

Compatible con: Google Colab, Jupyter, VS Code y terminal.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.diagnostic import het_breuschpagan


def encontrar_archivo(nombre: str) -> Path:
    """Busca el archivo en rutas habituales (Colab, Jupyter, consola, VS Code)."""
    bases = [Path.cwd()]
    if "__file__" in globals():
        bases.insert(0, Path(__file__).resolve().parents[1])

    for base in bases:
        for candidato in [base / "datos" / nombre, base.parent / "datos" / nombre, base / nombre]:
            if candidato.exists():
                return candidato
    raise FileNotFoundError(
        f"No se encontró '{nombre}'. Colócalo en 'datos/' o en el directorio actual."
    )


def carpeta_resultados() -> Path:
    if "__file__" in globals():
        out = Path(__file__).resolve().parents[1] / "resultados"
    else:
        out = Path.cwd() / "resultados"
    out.mkdir(parents=True, exist_ok=True)
    return out


def estimar_modelos(df: pd.DataFrame) -> dict:
    formulas = {
        "M1_simple": "dura_anios ~ uno_prof + ambos_prof",
        "M2_controles": (
            "dura_anios ~ uno_prof + ambos_prof + edad_mat_prom + edad_mat_prom_sq "
            "+ tiene_hij_men + div_administrativo + urbano"
        ),
        "M3_ef_estatales": (
            "dura_anios ~ uno_prof + ambos_prof + edad_mat_prom + edad_mat_prom_sq "
            "+ tiene_hij_men + div_administrativo + urbano + C(ent_regis)"
        ),
    }

    resultados = {}
    for nombre, formula in formulas.items():
        base = smf.ols(formula, data=df)
        resultados[nombre] = {
            "ols": base.fit(),
            "hc3": base.fit(cov_type="HC3"),
            "cluster": base.fit(cov_type="cluster", cov_kwds={"groups": df["ent_regis"]}),
        }
    return resultados


def construir_tabla_resumen(resultados: dict) -> pd.DataFrame:
    vars_clave = [
        "Intercept", "uno_prof", "ambos_prof",
        "edad_mat_prom", "edad_mat_prom_sq",
        "tiene_hij_men", "div_administrativo", "urbano",
    ]
    filas = []
    for nombre, mods in resultados.items():
        m_cl = mods["cluster"]
        m_hc3 = mods["hc3"]
        ic = m_cl.conf_int()
        for v in vars_clave:
            if v in m_cl.params:
                filas.append({
                    "modelo": nombre,
                    "variable": v,
                    "coef": m_cl.params[v],
                    "ee_hc3": m_hc3.bse[v],
                    "ee_cluster": m_cl.bse[v],
                    "p_cluster": m_cl.pvalues[v],
                    "ic95_inf": ic.loc[v, 0],
                    "ic95_sup": ic.loc[v, 1],
                    "n_obs": int(m_cl.nobs),
                    "r2": m_cl.rsquared,
                    "r2_adj": m_cl.rsquared_adj,
                })
    return pd.DataFrame(filas)


def verificar_mco_independiente(modelo_ols) -> dict:
    """
    Requisito 4: Verificación independiente.
    1) Dos implementaciones: statsmodels.OLS vs solución matricial (X'X)^(-1) X'y en numpy.
    2) Identidad matemática del MCO: ortogonalidad de residuos X'e = 0 y suma(e) = 0.
    """
    X = modelo_ols.model.exog
    y = modelo_ols.model.endog
    beta_sm = modelo_ols.params.values
    beta_np = np.linalg.solve(X.T @ X, X.T @ y)
    residuos_np = y - X @ beta_np

    max_diff = float(np.max(np.abs(beta_sm - beta_np)))
    max_ortog = float(np.max(np.abs(X.T @ residuos_np)))
    suma_res = float(np.sum(residuos_np))

    assert max_diff < 1e-10, f"Discrepancia inesperada entre implementaciones: {max_diff}"
    assert max_ortog < 1e-5, f"Fallo en ortogonalidad X'e = 0: {max_ortog}"

    return {
        "n_parametros": X.shape[1],
        "max_diff_beta": max_diff,
        "max_ortogonalidad_Xe": max_ortog,
        "suma_residuos": suma_res,
    }


def main():
    ruta_limpio = encontrar_archivo("divorcios_2025_limpio.csv")
    df = pd.read_csv(ruta_limpio)
    print(f"Datos cargados: {ruta_limpio} ({len(df):,} observaciones)")

    resultados = estimar_modelos(df)
    tabla = construir_tabla_resumen(resultados)

    # Prueba de heterocedasticidad (Breusch-Pagan) sobre M3
    m3_ols = resultados["M3_ef_estatales"]["ols"]
    bp_lm, bp_p, bp_f, bp_fp = het_breuschpagan(m3_ols.resid, m3_ols.model.exog)
    print(f"\nPrueba Breusch-Pagan (M3): LM = {bp_lm:.2f} (p = {bp_p:.4e}), F = {bp_f:.2f}")

    # Verificación independiente sobre M3
    verif = verificar_mco_independiente(m3_ols)
    print("\nVerificación independiente (M3):")
    for k, v in verif.items():
        print(f"  {k}: {v}")

    # Robustez: duración en fracción de año para matrimonios < 1 año
    f3_frac = (
        "dura_anios_frac ~ uno_prof + ambos_prof + edad_mat_prom + edad_mat_prom_sq "
        "+ tiene_hij_men + div_administrativo + urbano + C(ent_regis)"
    )
    m3_frac = smf.ols(f3_frac, data=df).fit(
        cov_type="cluster", cov_kwds={"groups": df["ent_regis"]}
    )
    print("\nRobustez (dura_anios_frac):")
    for v in ["uno_prof", "ambos_prof"]:
        print(f"  {v:10s}: {m3_frac.params[v]:.4f} (EE clúster = {m3_frac.bse[v]:.4f})")

    # Guardar tabla de resultados
    out_dir = carpeta_resultados()
    ruta_tabla = out_dir / "tabla_regresion_mco.csv"
    tabla.to_csv(ruta_tabla, index=False)
    print(f"\nTabla guardada en: {ruta_tabla}")
    print("\nResumen M3 (+ EF estatales):")
    print(
        tabla[tabla["modelo"] == "M3_ef_estatales"][
            ["variable", "coef", "ee_hc3", "ee_cluster", "p_cluster", "ic95_inf", "ic95_sup"]
        ].to_string(index=False)
    )

    print(resultados["M1_simple"]["cluster"].summary())
    print(resultados["M2_controles"]["cluster"].summary())
    print(resultados["M3_ef_estatales"]["cluster"].summary())

if __name__ == "__main__":
    main()
