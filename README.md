# proyecto-divorcios-2025

# Duración legal del matrimonio y escolaridad superior en México (2025)

Proyecto final de **Econometría I** · Facultad de Ciencias, UNAM.  
**Integrantes:** José David López García
**Entrega:** 20 de diciembre de 2026


---

## 1. Pregunta empírica

> Entre las parejas que se divorciaron en México en 2025, ¿qué diferencia existe en la duración legal del matrimonio (en años) cuando uno o ambos cónyuges cuentan con escolaridad superior (profesionistas) frente a parejas donde ninguno cuenta con dicho nivel educativo?

---

## 2. Ficha de especificación

| Elemento | Especificación |
|---|---|
| **Datos y fuente** | Microdatos de la *Estadística de Divorcios 2025*, INEGI (`datos/conjunto_de_datos_ed2025.csv`, 155,254 registros). |
| **Unidad de observación** | Cada divorcio registrado en México durante 2025 (pareja). |
| **Muestra analítica** | **82,855 observaciones** (divorcios judiciales y administrativos en las 32 entidades federativas), tras excluir registros con duración legal no especificada (`dura_leg == 99`), escolaridad no especificada en cualquiera de los cónyuges (`escol_div1 == 9` o `escol_div2 == 9`), edad al casarse no especificada (`edad_mdiv1 == 99` o `edad_mdiv2 == 99`) e hijos menores no especificados (`hij_men == 99`). En divorcios administrativos (`tipo_div == 2`), la clave `hij_men == 98` (*No aplica*) se recodifica a `0`, dado que legalmente este trámite solo procede sin hijos menores. |
| **Variable dependiente ($Y$)** | `dura_anios`: duración legal del matrimonio en años. Las claves `93` a `98` del catálogo del INEGI (matrimonios menores a 1 año) se recodifican a `0` años en la especificación principal y a su fracción de año (`dura_anios_frac`) como prueba de robustez. |
| **Regresores principales ($X$)** | Indicadoras de escolaridad superior (`clave == 6` del catálogo del INEGI): `uno_prof` ($1$ si exactamente un cónyuge tiene nivel superior) y `ambos_prof` ($1$ si ambos tienen nivel superior). Categoría base: ningún cónyuge con escolaridad superior (`num_prof == 0`). |
| **Controles** | Edad promedio de la pareja al contraer matrimonio (`edad_mat_prom`) y su cuadrado (`edad_mat_prom_sq`), indicador de tener hijos menores (`tiene_hij_men`), indicador de divorcio administrativo (`div_administrativo`), indicador de localidad urbana (`urbano`, `tloc_regis >= 4`) y efectos fijos por entidad federativa (`ent_regis`, 32 estados). Se excluye la edad al divorciarse por colinealidad mecánica con la duración. |
| **Modelo y estimador** | Modelo lineal estimado por **Mínimos Cuadrados Ordinarios (MCO)** en tres especificaciones progresivas: M1 (simple), M2 (+ controles sociodemográficos) y M3 (+ efectos fijos estatales). |
| **Errores estándar** | Errores estándar **agrupados (*clustered*) por entidad federativa** (`ent_regis`, 32 clústeres) y errores **robustos a heterocedasticidad (HC3)**. |
| **Qué se reporta** | Coeficientes puntuales, errores estándar agrupados y HC3, intervalos de confianza al 95 %, $R^2$ ajustado, prueba de heterocedasticidad de Breusch-Pagan, pruebas de robustez y verificación independiente. |

---

## 3. Estrategia de identificación

### Alcance descriptivo (sin interpretación causal)
Este estudio tiene un **alcance estrictamente descriptivo**. Estima diferencias condicionales en la duración legal promedio del matrimonio entre parejas divorciadas con distinta escolaridad, manteniendo constantes controles observables del registro administrativo. En consecuencia, los coeficientes se interpretan como **asociaciones condicionales** y no como efectos causales.

### Supuesto necesario para interpretación causal y amenazas
Interpretar los coeficientes de escolaridad superior como efectos causales requeriría **exogeneidad condicional**, $E[\varepsilon_i \mid \text{Profesionista}_i, X_i] = 0$, además de observar a la población completa de matrimonios expuestos al riesgo de divorcio. Este supuesto no se cumple por cuatro razones principales:

1. **Muestreo condicionado al divorcio:** La base solo observa parejas que se divorciaron en 2025 y excluye a quienes continúan casados (censura a la derecha).
2. **Efecto cohorte y horizonte de exposición:** La expansión de la educación superior en México implica que las parejas sin estudios universitarios pertenecen en mayor proporción a cohortes más antiguas, con más décadas expuestas a acumular duración. Controlar por edad al casarse mitiga parcialmente este fenómeno, pero no elimina el efecto de cohorte de nacimiento.
3. **Variables omitidas:** El registro no incluye ingreso del hogar, patrimonio, origen socioeconómico, división del trabajo ni nivel de conflicto.
4. **Faltantes no aleatorios en escolaridad:** Alrededor del 39 % de los registros carece de escolaridad en al menos uno de los cónyuges (`clave == 9`). En los datos brutos, quienes tienen escolaridad completa registran una duración media de 15.61 años frente a 16.93 años en los registros incompletos. Para evaluar su impacto se incluye una prueba de robustez conservando los registros incompletos como categoría explícita (`N = 124,444`).

---

## 4. Resultados principales

La categoría base es **ningún cónyuge profesionista** (`n = 54,766`, media bruta de 17.09 años). Entre paréntesis se reportan los errores estándar agrupados por entidad federativa:

| Variable | M1: Simple | M2: + Controles | M3: + EF Estatales | IC 95 % en M3 (clúster) |
|---|---:|---:|---:|---|
| **Uno profesionista (`uno_prof`)** | -3.4553*** (0.1782) | -1.3192*** (0.1522) | **-1.4768*** (0.1245) | [-1.7209, -1.2328] |
| **Ambos profesionistas (`ambos_prof`)** | -4.7340*** (0.3729) | -1.4281*** (0.2961) | **-1.7955*** (0.1651) | [-2.1191, -1.4719] |
| Controles sociodemográficos | No | Sí | Sí | — |
| Efectos fijos estatales (32) | No | No | Sí | — |
| Observaciones ($N$) | 82,855 | 82,855 | 82,855 | — |
| $R^2$ ajustado | 0.0298 | 0.2715 | **0.2799** | — |

*\*\*\* $p < 0.001$.*

* **Lectura empírica:** Al incorporar controles (en especial edad al casarse e hijos menores) y efectos fijos estatales, la brecha bruta de -4.73 años cuando ambos son profesionistas se reduce más de 60 %, situándose en **-1.80 años** (IC 95 %: [-2.12, -1.47]), y en **-1.48 años** (IC 95 %: [-1.72, -1.23]) cuando solo uno lo es.
* **Heterocedasticidad:** La prueba de Breusch-Pagan sobre M3 rechaza homocedasticidad ($\text{LM} = 10{,}542.45$, $p < 10^{-16}$; $F = 317.73$), lo que respalda el uso de errores estándar robustos y agrupados.
* **Robustez:** Al medir matrimonios menores a 1 año en fracciones de año (`dura_anios_frac`), los coeficientes apenas cambian (`uno_prof = -1.4734`, `ambos_prof = -1.7930`). Al reincorporar los registros con escolaridad no especificada como categoría explícita ($N = 124{,}444$), las estimaciones permanecen estables (`uno_prof = -1.3754`, `ambos_prof = -1.6449`) y la categoría de faltantes no resulta estadísticamente distinta de cero ($-0.0265$, $p = 0.877$).

Las figuras generadas por el código se encuentran en `resultados/fig1_coeficientes_mco.png` y `resultados/fig2_distribucion_duracion.png`.

---

## 5. Verificación independiente

## Verificación

Se combinaron **dos verificaciones independientes** sobre la especificación principal (M3, $k = 39$ parámetros), automatizadas con `assert` en `codigo/02_estimacion_mco.py`:

* **Dos implementaciones independientes que coinciden:** Se contrastó el vector $\hat{\beta}$ estimado por `statsmodels.formula.api.ols` (descomposición matricial) contra la solución directa de las ecuaciones normales $\hat{\beta} = (X'X)^{-1}X'y$ mediante `numpy.linalg.solve`. La diferencia máxima absoluta entre ambos vectores fue **$2.245 \times 10^{-12}$** (tolerancia exigida: $< 10^{-10}$).
* **Identidad matemática comprobada:** Se verificaron las condiciones de primer orden del MCO con constante sobre los residuos de M3: ortogonalidad respecto a los 39 regresores ($\max |X'e| = 5.747 \times 10^{-7}$, tolerancia $< 10^{-5}$) y suma de residuos igual a cero ($\sum_{i=1}^{N} e_i = -1.170 \times 10^{-9}$).

**Conclusión de la verificación:** Las discrepancias residuales del orden de $10^{-12}$ en los coeficientes y $10^{-7}$ en $X'e$ corresponden exclusivamente al error de redondeo de punto flotante de 64 bits (IEEE 754) al comparar ecuaciones normales contra factorización matricial con $N = 82{,}855$. Con ello se confirma que la estimación principal coincide numéricamente entre implementaciones independientes y satisface las propiedades algebraicas exactas del estimador MCO.
---

## 6. Estructura del repositorio y reproducibilidad

```text
proyecto-divorcios-2025/
├── README.md
├── requirements.txt
├── .gitignore
├── lista_de_verificacion.md
├── datos/
│   └── conjunto_de_datos_ed2025.zip
├── codigo/
│   ├── 01_limpieza.py
│   ├── 02_estimacion_mco.py
│   └── 03_graficas.py
└── resultados/
    ├── tabla_regresion_mco.csv
    ├── fig1_coeficientes_mco.png
    └── fig2_distribucion_duracion.png

