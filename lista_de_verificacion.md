# Lista de verificación antes de entregar

Unidad 4.d del temario. Aplica a los ejercicios del semestre y al proyecto final.

---

## 1. El cuaderno corre

- [ ] **Reiniciar el kernel y ejecutar todo de principio a fin.** (Comprobar corriendo en limpio `01_limpieza.py` → `02_estimacion_mco.py` → `03_graficas.py` antes del último commit).
- [x] Ninguna celda depende de una variable que se definió y luego se borró de una celda que ya no existe. *(El flujo está en tres scripts `.py` autocontenidos).*
- [x] Las rutas de datos son **relativas** (`datos/`, `resultados/`), nunca absolutas.
- [x] Los datos que el código necesita están en el repositorio (`datos/`).

## 2. El ambiente está declarado

- [x] `requirements.txt` incluye las bibliotecas usadas, con versión exacta (`==`).
- [ ] La versión de Python está anotada en el `README.md`. *(Agregar versión exacta tras la prueba final).*
- [x] Si hay aleatoriedad, la semilla está fija y declarada en el texto. *(No aplica: el flujo de limpieza y estimación MCO es determinista, declarado en el `README.md`).*

## 3. Los datos son los que se cree

- [x] `N` reportado (`82,855`) coincide con el `N` que el modelo usó de verdad (`assert` de cero nulos en `01_limpieza.py`).
- [x] Los faltantes están contados y reportados en cada paso del filtrado (`155,254 → 82,855`), no descartados en silencio.
- [x] Las variables categóricas están codificadas **explícitamente**, nombrando la categoría que vale 1 (`uno_prof`, `ambos_prof`, `tiene_hij_men`, `div_administrativo`, `urbano`; base: ningún profesionista). No se usa `pd.factorize`, `cat.codes` ni `LabelEncoder`.
- [x] Al comparar los modelos (M1, M2 y M3), todos se estimaron sobre **la misma muestra** (`N = 82,855`).

## 4. El estimador es el que se quería

- [ ] Ninguna variable dummy está incluida junto con todas sus categorías y la constante. *(Confirmar `Cond. No.` en `.summary()` de M3 << 10¹⁶).*
- [x] Los errores estándar están al **nivel de agrupamiento** correcto (`ent_regis`, 32 entidades federativas; además de HC3 y prueba Breusch-Pagan).
- [x] Los efectos marginales de un modelo no lineal están promediados (AME). *(No aplica: el modelo es lineal estimado por MCO).*
- [x] Los coeficientes con dependiente en logaritmos se interpretan con `exp(b) − 1`. *(No aplica: `dura_anios` está en niveles, años).*
- [x] No se comparan `R²` entre modelos con distinta variable dependiente. *(M1, M2 y M3 comparten exactamente la misma `dura_anios`).*

## 5. Hay al menos una verificación independiente

- [ ] El resultado se contrasta contra un número publicado. *(No aplicada).*
- [x] El mismo objeto se calcula por **dos vías independientes** que deben coincidir: `statsmodels.OLS` vs. solución matricial `(X'X)^(-1) X'y` en `numpy.linalg.solve` sobre los 39 parámetros de M3 (`max |diff| = 2.245e-12 < 1e-10`).
- [x] Se comprueba una **identidad matemática** que el objeto debe cumplir: en los residuos de M3 con constante, ortogonalidad `max |X'e| = 5.747e-07` y `sum(e) = -1.170e-09`.

## 6. Los signos y las magnitudes tienen sentido

- [x] Se compararon los signos estimados contra la intuición inicial y se documentó el efecto de muestreo condicionado al divorcio y de cohorte en el `README.md`.
- [x] Las magnitudes son plausibles en años de duración legal (`-1.48` y `-1.80` años frente a una media de `17.09` años en la categoría base).
- [x] Se explica explícitamente por qué el signo negativo en escolaridad superior y edad al casarse no contradice la teoría sobre estabilidad matrimonial, al tratarse de registros de divorcios de un solo año (alcance descriptivo, no causal).

## 7. El uso de IA está documentado

- [x] El `README.md` declara explícitamente en qué se usó el asistente de IA (reformulación, depuración de código y apoyo en redacción).
- [ ] **Toda cita bibliográfica fue verificada contra la fuente real** (abrir la liga del INEGI y las Notas de Clase antes de entregar).
- [x] Ningún resultado numérico proviene de un modelo generativo; todos salen de ejecutar el código sobre los microdatos de INEGI 2025.
- [ ] Cada integrante del equipo **puede explicar cada línea** del código entregado.
