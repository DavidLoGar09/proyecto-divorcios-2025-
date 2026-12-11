"""
01_limpieza.py
Limpieza y construcción de variables para el proyecto de Econometría I:
Duración legal del matrimonio y escolaridad superior en México (INEGI, 2025).

Entrada:  datos/conjunto_de_datos_ed2025.csv
Salida:   datos/divorcios_2025_limpio.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd

def encontrar_entrada() -> Path:
    bases = [Path.cwd()]
    if "__file__" in globals():
        bases.insert(0, Path(__file__).resolve().parents[1])

    nombres = ["conjunto_de_datos_ed2025.csv", "conjunto_de_datos_ed2025.zip"]
    for base in bases:
        for sub in [base / "datos", base.parent / "datos", base]:
            for nombre in nombres:
                candidato = sub / nombre
                if candidato.exists():
                    return candidato

    raise FileNotFoundError(
        "No se encontró 'conjunto_de_datos_ed2025.csv' ni '.zip'. "
        f"Archivos visibles en {Path.cwd()}: {[p.name for p in Path.cwd().iterdir()]}"
    )


ARCHIVO_ENTRADA = encontrar_entrada()
ARCHIVO_SALIDA = ARCHIVO_ENTRADA.parent / "divorcios_2025_limpio.csv"
ARCHIVO_SALIDA.parent.mkdir(parents=True, exist_ok=True)

# Equivalencia aproximada en fracción de año para matrimonios < 1 año (claves 93-98)
MAPA_FRACCION_ANIO = {
    93: 1.0 / 12.0,   # ~1 mes
    94: 2.5 / 12.0,   # ~2-3 meses
    95: 3.5 / 12.0,   # ~3-4 meses
    96: 5.0 / 12.0,   # ~4-6 meses
    97: 6.5 / 12.0,   # ~6-7 meses
    98: 9.5 / 12.0,   # ~7-12 meses
}


def limpiar_datos(ruta_entrada: Path) -> pd.DataFrame:
    df = pd.read_csv(ruta_entrada, low_memory=False)
    n0 = len(df)

    # 1. Duración legal del matrimonio (93-98 = < 1 año; 99 = No especificado)
    df = df[df["dura_leg"] != 99].copy()
    n1 = len(df)
    df["dura_anios"] = np.where(df["dura_leg"] >= 93, 0.0, df["dura_leg"].astype(float))
    df["dura_anios_frac"] = df["dura_leg"].replace(MAPA_FRACCION_ANIO).astype(float)

    # 2. Escolaridad (catálogo INEGI: 6 = Superior, 9 = No especificada)
    df = df[(df["escol_div1"] != 9) & (df["escol_div2"] != 9)].copy()
    n2 = len(df)
    df["div1_prof"] = (df["escol_div1"] == 6).astype(int)
    df["div2_prof"] = (df["escol_div2"] == 6).astype(int)
    df["num_prof"] = df["div1_prof"] + df["div2_prof"]  # 0 = ninguno, 1 = uno, 2 = ambos
    df["uno_prof"] = (df["num_prof"] == 1).astype(int)
    df["ambos_prof"] = (df["num_prof"] == 2).astype(int)
    df["al_menos_uno_prof"] = (df["num_prof"] >= 1).astype(int)

    # 3. Edad al contraer matrimonio (99 = No especificado)
    df = df[(df["edad_mdiv1"] != 99) & (df["edad_mdiv2"] != 99)].copy()
    n3 = len(df)
    df["edad_mat_prom"] = (df["edad_mdiv1"] + df["edad_mdiv2"]) / 2.0
    df["edad_mat_prom_sq"] = df["edad_mat_prom"] ** 2

    # 4. Hijos menores (98 = No aplica en administrativos -> 0; 99 = No especificado)
    df["hij_men_clean"] = df["hij_men"].replace({98: 0, 99: np.nan})
    df = df[df["hij_men_clean"].notna()].copy()
    n4 = len(df)
    df["hij_men_clean"] = df["hij_men_clean"].astype(int)
    df["tiene_hij_men"] = (df["hij_men_clean"] > 0).astype(int)

    # Hijos totales (solo para robustez en divorcios judiciales; 98 y 99 -> NaN)
    df["hijos_clean"] = df["hijos"].replace({98: np.nan, 99: np.nan})

    # 5. Controles adicionales
    df["div_administrativo"] = (df["tipo_div"] == 2).astype(int)
    df["urbano"] = (df["tloc_regis"] >= 4).astype(int)  # >= 2,500 hab. en catálogo INEGI

    # Selección de columnas finales
    cols_finales = [
        "dura_anios", "dura_anios_frac",
        "num_prof", "uno_prof", "ambos_prof", "al_menos_uno_prof",
        "escol_div1", "escol_div2",
        "edad_mdiv1", "edad_mdiv2", "edad_mat_prom", "edad_mat_prom_sq",
        "hij_men_clean", "tiene_hij_men", "hijos_clean",
        "div_administrativo", "tloc_regis", "urbano", "ent_regis",
    ]
    df_limpio = df[cols_finales].reset_index(drop=True)

    # Verificación rápida de integridad (cero nulos en columnas de estimación)
    cols_modelo = [c for c in cols_finales if c != "hijos_clean"]
    assert df_limpio[cols_modelo].isna().sum().sum() == 0, "Existen valores faltantes inesperados."

    print("Resumen del filtrado de muestra:")
    print(f"  1. Registros originales:                {n0:>7,}")
    print(f"  2. Con dura_leg válida (!= 99):         {n1:>7,}  (-{n0 - n1:,})")
    print(f"  3. Con escolaridad válida en ambos:     {n2:>7,}  (-{n1 - n2:,})")
    print(f"  4. Con edad al casarse válida en ambos: {n3:>7,}  (-{n2 - n3:,})")
    print(f"  5. Con hij_men válido (!= 99):          {n4:>7,}  (-{n3 - n4:,})")

    return df_limpio


if __name__ == "__main__":
    df_limpio = limpiar_datos(ARCHIVO_ENTRADA)
    df_limpio.to_csv(ARCHIVO_SALIDA, index=False)
    print(f"\nArchivo guardado en: {ARCHIVO_SALIDA} ({len(df_limpio):,} filas)")
