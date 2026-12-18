# Duración legal del matrimonio y escolaridad superior en México (2025)

**Econometría I — Facultad de Ciencias, UNAM · Semestre 2027-I**

**Equipo:** [José David López García]

---

## Pregunta empírica

> Entre las parejas que se divorciaron en México en 2025, ¿qué diferencia existe en la duración legal del matrimonio (en años) cuando uno o ambos cónyuges cuentan con escolaridad superior (profesionistas) frente a parejas donde ninguno cuenta con dicho nivel educativo?

## Datos

| | |
|---|---|
| Fuente | Instituto Nacional de Estadística y Geografía (INEGI), *Estadística de Divorcios 2025* (microdatos y catálogos oficiales: https://www.inegi.org.mx/programas/nupcialidad/) |
| Archivo | `datos/conjunto_de_datos_ed2025.zip` (o `.csv`, base original) y `datos/divorcios_2025_limpio.csv` (base limpia generada por `01_limpieza.py`) |
| Unidad de observación | Pareja divorciada registrada en México (divorcio judicial o administrativo) |
| N | 82,855 observaciones en la muestra analítica (de 155,254 registros originales) |
| Periodo | 2025 (corte transversal) |

| Variable | Significado | Unidades |
|---|---|---|
| `dura_anios` | Duración legal del matrimonio (`dura_leg`; claves `93–98`, menores a 1 año, recodificadas a `0`; `99` excluida) | Años |
| `dura_anios_frac` | Duración legal del matrimonio con claves `93–98` expresadas como fracción de año (robustez) | Años |
| `uno_prof` | Indicadora igual a 1 si exactamente uno de los cónyuges tiene escolaridad superior (`clave == 6` en `escol_div1` o `escol_div2`) | Binaria (0/1) |
| `ambos_prof` | Indicadora igual a 1 si ambos cónyuges tienen escolaridad superior (`escol_div1 == 6` y `escol_div2 == 6`) | Binaria (0/1) |
| `edad_mat_prom` | Edad promedio de ambos cónyuges al contraer matrimonio (`(edad_mdiv1 + edad_mdiv2) / 2`) | Años |
| `edad_mat_prom_sq` | Cuadrado de la edad promedio al contraer matrimonio | Años² |
| `tiene_hij_men` | Indicadora igual a 1 si la pareja tiene al menos un hijo menor (`hij_men > 0`; en divorcios administrativos `98` se recodifica a `0`) | Binaria (0/1) |
| `div_administrativo` | Indicadora igual a 1 si el divorcio es administrativo (`tipo_div == 2`) y 0 si es judicial (`tipo_div == 1`) | Binaria (0/1) |
| `urbano` | Indicadora igual a 1 si el registro ocurrió en localidad urbana (`tloc_regis >= 4`, 2,500 habitantes o más) | Binaria (0/1) |
| `ent_regis` | Entidad federativa de registro del divorcio (32 entidades; usada para efectos fijos y agrupamiento de errores estándar) | Categórica (1–32) |

## Modelo y estimador

Se estima un modelo lineal mediante **Mínimos Cuadrados Ordinarios (MCO)** en tres especificaciones progresivas: M1 (simple), M2 (con controles sociodemográficos) y M3 (especificación principal con efectos fijos por entidad federativa):

$$\text{dura\_anios}_{is} = \beta_0 + \beta_1\,\text{uno\_prof}_{is} + \beta_2\,\text{ambos\_prof}_{is} + \gamma'\mathbf{X}_{is} + \alpha_s + \varepsilon_{is}$$

donde $i$ indexa a cada pareja divorciada y $s$ a la entidad federativa de registro (`ent_regis`); $\mathbf{X}_{is}$ contiene `edad_mat_prom`, `edad_mat_prom_sq`, `tiene_hij_men`, `div_administrativo` y `urbano`; y $\alpha_s$ representa los efectos fijos estatales (31 indicadores). La categoría base es ningún cónyuge profesionista (`num_prof == 0`). Se excluye la edad al divorciarse para evitar colinealidad mecánica con la duración legal.

* **Elección del estimador:** La variable dependiente es continua (años de matrimonio, rango de 0 a 71 años) y el interés recae en estimar la diferencia condicional en la duración media, por lo que **MCO** es el estimador directo y transparente del bloque *Modelo lineal*. Al tratarse de un modelo lineal, los coeficientes $\hat{\beta}_1$ y $\hat{\beta}_2$ son directamente los efectos marginales (en años) respecto a la categoría base.
* **Errores estándar:** Se agrupan (*clustered*) a nivel de **entidad federativa (`ent_regis`, 32 clústeres)** porque la legislación civil, los procedimientos de divorcio y la dinámica sociodemográfica inducen correlación intragrupo en los errores dentro de cada estado. Adicionalmente se reportan errores estándar **robustos a heterocedasticidad (HC3)**, dado que la prueba de Breusch-Pagan sobre M3 rechaza homocedasticidad ($\text{LM} = 10{,}542.45$, $p < 10^{-16}$; $F = 317.73$).

## Estrategia de identificación

Este trabajo tiene un **alcance estrictamente descriptivo**; por lo tanto, no se realiza ninguna afirmación causal y los coeficientes se interpretan únicamente como **diferencias condicionales promedio** entre parejas divorciadas.

Para interpretar $\beta_1$ y $\beta_2$ como efectos causales de la escolaridad superior sobre la duración del matrimonio se requeriría cumplir el supuesto de **exogeneidad condicional**, $E[\varepsilon_{is} \mid \text{Profesionista}_{is}, \mathbf{X}_{is}, \alpha_s] = 0$, así como observar a toda la población de matrimonios expuestos al riesgo de divorcio. Este supuesto no se sostiene en estos datos por cuatro razones:

1. **Muestreo condicionado al divorcio:** La base solo observa a quienes se divorciaron en 2025 y excluye a las parejas que siguen casadas (censura a la derecha).
2. **Efecto cohorte y horizonte de exposición:** Debido a la expansión histórica de la educación superior en México, las parejas sin estudios universitarios que se divorcian en 2025 pertenecen en mayor proporción a cohortes más antiguas con más décadas expuestas a acumular duración. Controlar por edad al casarse reduce este sesgo, pero no elimina el efecto de cohorte de nacimiento.
3. **Variables omitidas:** Los registros administrativos no capturan ingreso del hogar, patrimonio, origen socioeconómico, división del trabajo ni nivel de conflicto.
4. **Faltantes no aleatorios en escolaridad:** Alrededor del 39 % de los registros carece de escolaridad en al menos uno de los cónyuges (`clave == 9`), con una duración media mayor en los registros incompletos (16.93 frente a 15.61 años). Como prueba de robustez, se reestima M3 conservando esos registros como categoría explícita (`N = 124,444`), obteniendo resultados estables.

## Resultados principales

1. **Menor duración condicional cuando uno o ambos cónyuges son profesionistas:** En la especificación principal con controles y efectos fijos estatales (M3, $N = 82{,}855$, $R^2_{\text{adj}} = 0.2799$), las parejas divorciadas donde **uno** de los cónyuges es profesionista registran una duración legal promedio **1.48 años menor** que las parejas sin profesionistas (EE agrupado $= 0.12$ años; IC 95 %: $[-1.72,\,-1.23]$ años; $p < 0.001$). Cuando **ambos** son profesionistas, la diferencia condicional es de **-1.80 años** (EE agrupado $= 0.17$ años; IC 95 %: $[-2.12,\,-1.47]$ años; $p < 0.001$).
2. **Más de 60 % de la brecha bruta se explica por controles observables:** Sin controles (M1), la diferencia bruta frente a ningún profesionista (media de 17.09 años) es de **-3.46 años** (EE $= 0.18$) cuando uno es profesionista y **-4.73 años** (EE $= 0.37$) cuando ambos lo son. Al incorporar la edad al casarse, hijos menores, tipo de trámite y entidad federativa (M3), la brecha se reduce en más de tres quintas partes. Aunque intuitivamente podría esperarse que mayor escolaridad se asocie con matrimonios más largos, el signo negativo de `uno_prof`, `ambos_prof` y `edad_mat_prom` ($-1.57$ años) es coherente en una muestra condicionada únicamente a divorcios de un solo año: quienes estudiaron universidad o se casaron a mayor edad pertenecen en promedio a cohortes más recientes y han tenido menos años de exposición para acumular duración antes de divorciarse en 2025.
3. **Estabilidad ante pruebas de robustez:** Al medir los matrimonios menores a un año en fracciones de año (`dura_anios_frac`), los coeficientes de M3 permanecen prácticamente sin cambios (`uno_prof = -1.47` años, `ambos_prof = -1.79` años). Al incluir los registros con escolaridad no especificada como categoría explícita ($N = 124{,}444$), las asociaciones siguen siendo consistentes (`uno_prof = -1.38` años, `ambos_prof = -1.64` años) y la categoría de escolaridad no especificada no difiere estadísticamente de cero (`-0.03` años, $p = 0.877$).

Las figuras y la tabla completa de regresión se guardan en `resultados/tabla_regresion_mco.csv`, `resultados/fig1_coeficientes_mco.png` y `resultados/fig2_distribucion_duracion.png`.

## Verificación

Se combinaron **dos verificaciones independientes** sobre la especificación principal (M3, $k = 39$ parámetros), automatizadas con `assert` en `codigo/02_estimacion_mco.py`:

* **Dos implementaciones independientes que coinciden:** Se contrastó el vector $\hat{\beta}$ estimado por `statsmodels.formula.api.ols` (descomposición matricial) contra la solución directa de las ecuaciones normales $\hat{\beta} = (X'X)^{-1}X'y$ mediante `numpy.linalg.solve`. La diferencia máxima absoluta entre ambos vectores fue **$2.245 \times 10^{-12}$** (tolerancia exigida: $< 10^{-10}$).
* **Identidad matemática comprobada:** Se verificaron las condiciones de primer orden del MCO con constante sobre los residuos de M3: ortogonalidad respecto a los 39 regresores ($\max \vert{}X'e\vert{} = 5.747 \times 10^{-7}$, tolerancia $< 10^{-5}$) y suma de residuos igual a cero ($\sum_{i=1}^{N} e_i = -1.170 \times 10^{-9}$).

**Conclusión de la verificación:** Las discrepancias residuales del orden de $10^{-12}$ en los coeficientes y $10^{-7}$ en $X'e$ corresponden exclusivamente al error de redondeo de punto flotante de 64 bits (IEEE 754) al comparar ecuaciones normales contra factorización matricial con $N = 82{,}855$. Con ello se confirma que la estimación principal coincide numéricamente entre implementaciones independientes y satisface las propiedades algebraicas exactas del estimador MCO.

## Cómo reproducir

```bash
git clone [https://github.com/](https://github.com/)[DavidLoGar09]/proyecto-divorcios-2025-.git
cd proyecto-divorcios-2025-
pip install -r requirements.txt
```

Después, ejecutar en este orden desde la raíz del repositorio:

1. `codigo/01_limpieza.py` — lee `datos/conjunto_de_datos_ed2025.zip` (o `.csv`), limpia claves de no especificado y genera `datos/divorcios_2025_limpio.csv` ($N = 82{,}855$).
2. `codigo/02_estimacion_mco.py` — estima M1, M2 y M3 con errores HC3 y agrupados por estado, ejecuta Breusch-Pagan, corre la verificación independiente (`statsmodels` vs. `numpy`) y guarda `resultados/tabla_regresion_mco.csv`.
3. `codigo/03_graficas.py` — genera y guarda `resultados/fig1_coeficientes_mco.png` y `resultados/fig2_distribucion_duracion.png`.

Los cuadros y figuras se escriben en `resultados/`.

**Versión de Python:** 3.13. **Semilla aleatoria:** No aplica (el flujo de limpieza y estimación MCO es completamente determinista). **Tiempo de ejecución:** ~10 segundos en total.

## Declaración del uso de inteligencia artificial

Se utilizó un asistente de inteligencia artificial (Gemini) para: discutir la reformulación de la pregunta empírica y los límites de identificación en registros administrativos, estructurar y depurar los scripts de limpieza, estimación y visualización en Python, y apoyar en la redacción del `README.md`.

Confirmamos que toda referencia y catálogo de variables fue verificado contra la fuente real del INEGI, que ningún resultado numérico proviene de un modelo generativo (todos los números se obtienen al ejecutar el código sobre los microdatos) y que cada integrante del equipo puede explicar cada línea del código entregado.

Lista de verificación de `05_Reproducibilidad/lista_de_verificacion.md`: **recorrida y adjunta**.

## Contribuciones

| Integrante | Qué hizo |
|---|---|
| [José David López García] | Formulación de pregunta, limpieza de datos (`01_limpieza.py`) y verificación de catálogos INEGI |
| [José David López García] | Estimación MCO (`02_estimacion_mco.py`), pruebas de robustez y verificación independiente |
| [José David López García] | Gráficas (`03_graficas.py`), reproducibilidad (`requirements.txt`, lista de verificación) y redacción del `README.md` |

## Referencias

* Instituto Nacional de Estadística y Geografía (INEGI) (2025). *Estadística de Divorcios 2025: Microdatos y Catálogos de Variables*. México: INEGI. Disponible en: https://www.inegi.org.mx/programas/nupcialidad/
* Notas de Clase de *Econometría I* (caps. 1, 2 y 4), Facultad de Ciencias, UNAM.
