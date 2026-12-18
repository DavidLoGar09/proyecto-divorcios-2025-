# Ficha de especificación

**Proyecto final · Econometría I · Facultad de Ciencias, UNAM · Semestre 2027-I**

Especificación econométrica del proyecto: **Duración legal del matrimonio y escolaridad superior en México (2025)**.

---

### 1. Pregunta empírica

Entre las parejas que se divorciaron en México en 2025, ¿qué diferencia existe en la duración legal del matrimonio (en años) cuando uno o ambos cónyuges cuentan con escolaridad superior (profesionistas) frente a parejas donde ninguno cuenta con dicho nivel educativo?

El alcance del estudio es **estrictamente descriptivo**: se buscan diferencias condicionales promedio en la población de divorcios registrados, sin realizar afirmaciones causales sobre la estabilidad de todos los matrimonios.

### 2. Datos

| | |
|---|---|
| Fuente | Instituto Nacional de Estadística y Geografía (INEGI), *Estadística de Divorcios 2025* (microdatos oficiales) |
| Archivo | `datos/conjunto_de_datos_ed2025.zip` (o `.csv`); el script `codigo/01_limpieza.py` genera `datos/divorcios_2025_limpio.csv` |
| Formato | CSV (comprimido en `.zip` o plano); se lee con `pandas.read_csv(..., low_memory=False)` |
| Unidad de observación | Pareja divorciada registrada en México en 2025 (divorcio judicial o administrativo, corte transversal) |
| N esperado | 155,254 registros originales; **82,855 observaciones** en la muestra analítica tras depurar claves de no especificado |

| Variable | Significado | Unidades |
|---|---|---|
| `dura_anios` | Duración legal del matrimonio (`dura_leg`; claves `93–98`, menores a 1 año, recodificadas a `0`; `99` excluida) | Años |
| `dura_anios_frac` | Duración legal con claves `93–98` expresadas como fracción de año (para prueba de robustez) | Años |
| `uno_prof` | Indicadora igual a 1 si exactamente uno de los cónyuges tiene escolaridad superior (`clave == 6` en `escol_div1` o `escol_div2`) | Binaria (0/1) |
| `ambos_prof` | Indicadora igual a 1 si ambos cónyuges tienen escolaridad superior (`escol_div1 == 6` y `escol_div2 == 6`) | Binaria (0/1) |
| `edad_mat_prom` | Edad promedio de ambos cónyuges al contraer matrimonio (`(edad_mdiv1 + edad_mdiv2) / 2`) | Años |
| `edad_mat_prom_sq` | Cuadrado de la edad promedio al contraer matrimonio | Años² |
| `tiene_hij_men` | Indicadora igual a 1 si la pareja tiene al menos un hijo menor (`hij_men > 0`; clave `98` en divorcios administrativos recodificada a `0`; `99` excluida) | Binaria (0/1) |
| `div_administrativo` | Indicadora igual a 1 si el divorcio es administrativo (`tipo_div == 2`) y 0 si es judicial (`tipo_div == 1`) | Binaria (0/1) |
| `urbano` | Indicadora igual a 1 si el registro ocurrió en localidad urbana (`tloc_regis >= 4`, 2,500 habitantes o más) | Binaria (0/1) |
| `ent_regis` | Entidad federativa de registro del divorcio (32 entidades; usada para efectos fijos y agrupamiento de errores estándar) | Categórica (1–32) |

### 3. Modelo

Se estiman tres especificaciones lineales progresivas sobre la misma muestra analítica (`N = 82,855`): **M1** (simple, solo escolaridad), **M2** (con controles sociodemográficos) y **M3** (especificación principal con controles y efectos fijos por entidad federativa):

```text
dura_anios = b0 + b1·uno_prof + b2·ambos_prof
             + g1·edad_mat_prom + g2·edad_mat_prom_sq
             + g3·tiene_hij_men + g4·div_administrativo + g5·urbano
             + alpha_ent_regis + e
```

* **Estimador:** Mínimos Cuadrados Ordinarios (**MCO**) en niveles.
* **Justificación frente a alternativas:**
  * *Frente a logaritmos (`ln(dura_anios)`):* existen ceros exactos en matrimonios menores a un año (`dura_anios == 0`), y en niveles los coeficientes $\hat{\beta}_1$ y $\hat{\beta}_2$ se interpretan directamente como efectos marginales en años.
  * *Frente a modelos de selección (Heckman) o censura (Tobit):* los registros administrativos del INEGI observan únicamente divorcios ocurridos en 2025; no contienen información de matrimonios vigentes ni una variable que funcione como restricción de exclusión válida.
* **Categorías base y colinealidad:** La categoría omitida de escolaridad es ningún cónyuge profesionista (`num_prof == 0`). Los efectos fijos estatales (`C(ent_regis)`) omiten automáticamente una entidad base para evitar la trampa de variables dummy junto con la constante.
* **Errores estándar:** Se reportan errores estándar **agrupados (*clustered*) a nivel de entidad federativa (`ent_regis`, 32 clústeres)** porque la legislación civil, los procedimientos de divorcio y la dinámica sociodemográfica inducen correlación intragrupo dentro de cada estado. Adicionalmente se reportan errores **robustos a heterocedasticidad (HC3)**.

### 4. Qué se debe reportar

1. **Trazabilidad de la limpieza:** Conteo explícito de observaciones retenidas y eliminadas en cada filtro (`155,254 → 82,855`), comprobando con `assert` que no existan valores faltantes antes de estimar.
2. **Cuadro comparativo de regresión (`resultados/tabla_regresion_mco.csv`):** Coeficientes de M1, M2 y M3 sobre la misma muestra (`N = 82,855`), con errores estándar HC3, errores estándar agrupados por entidad, valores $p$, intervalos de confianza al 95 %, `N` y `R² ajustada`.
3. **Diagnósticos del modelo principal (M3):** Prueba de heterocedasticidad de **Breusch-Pagan** (estadístico LM, estadístico F y valores $p$) y revisión del **número de condición (`Cond. No.`)** para descartar colinealidad perfecta.
4. **Dos verificaciones independientes automatizadas con `assert` sobre M3 ($k = 39$ parámetros):**
   * *Dos implementaciones independientes:* contraste del vector $\hat{\beta}$ estimado por `statsmodels.formula.api.ols` contra la solución directa de ecuaciones normales $\hat{\beta} = (X'X)^{-1}X'y$ mediante `numpy.linalg.solve` (tolerancia: $\max |\Delta \hat{\beta}| < 10^{-10}$).
   * *Identidades matemáticas de MCO con constante:* ortogonalidad de los residuos respecto a los 39 regresores ($\max |X'e| < 10^{-5}$) y suma de residuos igual a cero ($\sum e_i \approx 0$).
5. **Visualizaciones en `resultados/`:** Comparación de coeficientes de M1, M2 y M3 con intervalos de confianza al 95 % (`fig1_coeficientes_mco.png`) y distribución de la duración legal por escolaridad (`fig2_distribucion_duracion.png`).
6. **Pruebas de robustez:** Reestimación de M3 usando `dura_anios_frac` (matrimonios menores a un año en fracción de año) y reestimación conservando los registros con escolaridad no especificada como categoría explícita (`N = 124,444`).

### 5. Qué NO hay que hacer

* **No incluir la edad al divorciarse (`edad_div1`, `edad_div2`)** como control: introduce colinealidad mecánica con la variable dependiente (`edad_div ≈ edad_mat + dura_leg`).
* **No descartar faltantes en silencio:** cada exclusión por claves de no especificado (`9`, `98`, `99`) debe contarse y reportarse antes de pasar los datos a `statsmodels`.
* **No codificar variables categóricas con `pd.factorize`, `cat.codes` ni `LabelEncoder`:** todas las dummies deben definirse explícitamente nombrando la categoría que vale 1.
* **No incluir todas las dummies estatales junto con la constante** (trampa de variables dummy).
* **No usar lenguaje causal** al interpretar $\hat{\beta}_1$ y $\hat{\beta}_2$ ni afirmar que estudiar una carrera «acorta» el matrimonio.

### 6. Lo que hay que observar en el resultado

* **Signo negativo en escolaridad superior y edad al casarse:** En M3, `uno_prof` ($-1.48$ años), `ambos_prof` ($-1.80$ años) y `edad_mat_prom` ($-1.57$ años) presentan signos negativos. Aunque intuitivamente podría esperarse que mayor escolaridad se asocie con matrimonios más largos, este resultado es coherente en una **muestra condicionada únicamente a divorcios de un solo año**: debido a la expansión histórica de la educación superior, quienes estudiaron universidad o se casaron más grandes pertenecen en promedio a cohortes más recientes con menos décadas de exposición para acumular duración antes de divorciarse en 2025.
* **Peso de los controles observables:** Al pasar de M1 a M3, la brecha bruta ($-3.46$ y $-4.73$ años) se reduce en más de 60 %, lo que muestra que gran parte de la diferencia inicial se explica por la edad al casarse, la presencia de hijos menores, el tipo de trámite y la entidad federativa.
