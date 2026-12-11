# proyecto-divorcios-2025

# Duración legal del matrimonio y escolaridad superior en México (2025)

Proyecto final de **Econometría I** · Facultad de Ciencias, UNAM.  
**Integrantes:** José David López García
**Entrega:** 20 de diciembre de 2026



## Pregunta empírica

> Entre las parejas que se divorciaron en México en 2025, ¿qué diferencia existe en la duración legal del matrimonio (en años) cuando uno o ambos cónyuges cuentan con escolaridad superior (profesionistas) frente a parejas donde ninguno cuenta con dicho nivel educativo?

## Datos

| | |
|---|---|
| Fuente | Instituto Nacional de Estadística y Geografía (INEGI), *Estadística de Divorcios 2025* (microdatos y catálogos oficiales: https://www.inegi.org.mx/programas/nupcialidad/) |
| Archivo | `datos/conjunto_de_datos_ed2025.csv` (base original) y `datos/divorcios_2025_limpio.csv` (base limpia generada por `01_limpieza.py`) |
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

*(Nota: si el archivo `datos/conjunto_de_datos_ed2025.csv` no se versiona por tamaño en GitHub, debe descargarse desde la liga oficial del INEGI en la tabla anterior y colocarse en la carpeta `datos/` antes de correr el código).*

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
2. **Más de 60 % de la brecha bruta se explica por controles observables:** Sin controles (M1), la diferencia bruta frente a ningún profesionista (media de 17.09 años) es de **-3.46 años** (EE $= 0.18$) cuando uno es profesionista y **-4.73 años** (EE $= 0.37$) cuando ambos lo son. Al incorporar la edad al casarse, hijos menores, tipo de trámite y entidad federativa (M3
    └── fig2_distribucion_duracion.png
