### Elección del Modelo: Regresión Logística Multinomial vs. Regresión Lineal

Para estimar las probabilidades de **Victoria Local (`H`)**, **Empate (`D`)** y **Victoria Visitante (`A`)**, el sistema utiliza un modelo de **Regresión Logística Multinomial** (*Softmax Regression*) entrenado sobre los datos históricos de la Liga MX (`database/liga_mx.db`), descartando la regresión lineal ordinaria por tres razones matemáticas fundamentales:

1.  **Acotamiento probabilístico $\[0, 1\]$:** Una regresión lineal produce salidas continuas en $(-\\infty, +\\infty)$, lo que puede generar porcentajes negativos o mayores al 100%. La regresión logística multinomial garantiza $0 < P(Y = k \\mid \\mathbf{x}) < 1$ para cada resultado $k \\in \\{H, D, A\\}$.

2.  **Suma exacta al 100%:** Mediante la función *Softmax*, las tres probabilidades son mutuamente excluyentes y exhaustivas:

    $$P(Y = H \\mid \\mathbf{x}) + P(Y = D \\mid \\mathbf{x}) + P(Y = A \\mid \\mathbf{x}) = 1$$

3.  **Ausencia de orden numérico artificial:** Los resultados de un partido (`H`, `D`, `A`) son categorías nominales, no una escala numérica continua donde el empate sea exactamente el punto medio aritmético entre local y visitante.

# Formulación Matemática del Modelo

Dado un partido representado por su vector estandarizado de 22 características históricas $\mathbf{x} \in \mathbb{R}^{22}$ (forma en los últimos 5 partidos, efectividad como local/visitante, promedios de goles anotados/recibidos e historial directo H2H):

## 1. Estandarización de variables (Z-score)

Cada variable $x_j$ se centra y escala usando la media $\mu_j$ y la desviación estándar $\sigma_j$ calculadas exclusivamente sobre el conjunto de entrenamiento:

$$
\tilde{x}_j = \frac{x_j - \mu_j}{\sigma_j}
$$

## 2. Cálculo de puntajes lineales (logits)

Para cada clase $k \in \{H, D, A\}$, el modelo evalúa una combinación lineal con sus pesos aprendidos $\mathbf{w}_k$ y sesgo $b_k$:

$$
z_k = \mathbf{w}_k^\top \tilde{\mathbf{x}} + b_k
$$

## 3. Transformación Softmax a probabilidades

Los *logits* se convierten en probabilidades calibradas mediante:

$$
P(Y = k \mid \tilde{\mathbf{x}}) =
\frac{e^{z_k}}
{e^{z_H} + e^{z_D} + e^{z_A}}
$$

## 4. Regularización $L_2$

Se aplica una penalización Ridge ($C = 0.5$) sobre la magnitud de los coeficientes $\mathbf{w}_k$ para evitar sobreajuste (*overfitting*) ante rachas cortas de 5 jornadas y controlar la colinealidad entre goles totales y goles por sede.

# Validación Histórica y Métricas de Desempeño

Para medir la capacidad predictiva real sin fuga temporal (*data leakage*), los encuentros históricos almacenados en `matches` dentro de `database/liga_mx.db` se ordenan cronológicamente por fecha (`date ASC`).

## 1. Descarte de arranque (*warm-up*)

Se omiten los primeros 30 partidos cronológicos de 2016 para que todos los clubes acumulen un historial inicial válido antes de evaluar el modelo.

## 2. División temporal 80% / 20%

El **80% más antiguo** de los encuentros conforma el conjunto de entrenamiento (*train*), mientras que el **20% más reciente** conforma el conjunto de prueba (*test*). Esta estrategia simula el escenario real de predecir jornadas futuras a partir de información histórica.

## 3. Métricas reportadas en `model_evaluation_report.json`

### Accuracy

Porcentaje de aciertos totales al seleccionar como predicción final la clase con mayor probabilidad estimada por el modelo.

### Log Loss (Entropía Cruzada Multiclase)

Evalúa la calidad de las probabilidades asignadas, penalizando severamente las predicciones incorrectas realizadas con alta confianza:

$$
\text{LogLoss}
=
-\frac{1}{N}
\sum_{i=1}^{N}
\sum_{k \in \{H,D,A\}}
y_{i,k}\ln(p_{i,k})
$$

### Multiclass Brier Score

Mide el error cuadrático medio de calibración probabilística en el rango $[0,2]$, donde:

- $0$ representa una calibración perfecta.
- Un modelo uniforme aleatorio que asigna $33.3\%$ a cada resultado obtiene aproximadamente $0.667$.

La métrica se calcula como:

$$
\text{BrierScore}
=
\frac{1}{N}
\sum_{i=1}^{N}
\sum_{k \in \{H,D,A\}}
(p_{i,k}-y_{i,k})^2
$$

# Ejemplo Paso a Paso del Cálculo de Porcentajes (Trazabilidad)

Para demostrar durante la sustentación de dónde provienen los porcentajes mostrados en la interfaz, y evidenciar que el LLM no interviene en el cálculo numérico, el flujo para un partido concreto (por ejemplo, **Deportivo Toluca vs. Club América**) puede desglosarse en cuatro etapas completamente auditables.

## 1. Extracción del vector de entrada $\mathbf{x}$

**Componentes:** `DataAgent` y `MatchFeatureBuilder`

Se construye el vector de características históricas a partir de estadísticas de rendimiento recientes, desempeño por sede e historial entre ambos equipos.

### Variables del equipo local

- `home_venue_win_rate = 0.58`
- `home_form_pts_5 = 11.0`
- `home_venue_gf_avg = 1.85`

### Variables del equipo visitante

- `away_road_win_rate = 0.44`
- `away_form_pts_5 = 9.0`
- `away_road_gf_avg = 1.40`

### Historial directo (H2H)

- `h2h_home_wins = 2.0`
- `h2h_draws = 1.0`
- `h2h_away_wins = 2.0`
- `h2h_goal_diff = 1.0`

## 2. Evaluación de *logits* tras la estandarización

**Componentes:** `StandardScaler` + pesos aprendidos $\mathbf{w}_k$

Una vez estandarizado el vector de entrada, la regresión logística multiclase calcula un puntaje lineal (*logit*) para cada posible resultado:

- **Victoria local (H):**

$$
z_H = +0.42
$$

Impulsado principalmente por los efectos positivos de `home_venue_win_rate` y `home_form_pts_5`.

- **Empate (D):**

$$
z_D = -0.15
$$

Refleja el sesgo histórico base del empate en Liga MX, ajustado por la paridad observada en el H2H.

- **Victoria visitante (A):**

$$
z_A = -0.27
$$

Penalizado por la dificultad de jugar como visitante en Toluca.

## 3. Aplicación de la función Softmax

Los *logits* se transforman en probabilidades utilizando la función Softmax.

### Exponenciación de logits

$$
e^{0.42} = 1.5220
$$

$$
e^{-0.15} = 0.8607
$$

$$
e^{-0.27} = 0.7634
$$

### Suma de exponenciales

$$
1.5220 + 0.8607 + 0.7634 = 3.1461
$$

### Cálculo de probabilidades

#### Victoria local (H)

$$
P(H)=\frac{1.5220}{3.1461}=0.4838
$$

$$
P(H)=48.4\%
$$

#### Empate (D)

$$
P(D)=\frac{0.8607}{3.1461}=0.2736
$$

$$
P(D)=27.4\%
$$

#### Victoria visitante (A)

$$
P(A)=1-P(H)-P(D)
$$

$$
P(A)=1-0.4838-0.2736=0.2426
$$

$$
P(A)\approx24.2\%
$$

### Verificación

$$
48.4\%+27.4\%+24.2\%=100.0\%
$$

Por lo tanto, las probabilidades finales mostradas en la interfaz son:

| Resultado | Probabilidad |
|------------|-------------:|
| Victoria local (H) | **48.4%** |
| Empate (D) | **27.4%** |
| Victoria visitante (A) | **24.2%** |

## 4. Cálculo de Confianza

**Componente:** `AnalysisAgent`

La confianza se determina comparando las dos probabilidades más altas.

### Diferencia entre las dos mejores predicciones

$$
48.4\%-27.4\%=21.0\%
$$

### Regla de decisión

Si:

$$
\Delta \ge 20.0\%
$$

entonces:

$$
\text{Confianza = Alta}
$$

Dado que:

$$
21.0\% \ge 20.0\%
$$

la clasificación final es:

> **Confianza: Alta**

---

### Resumen de Trazabilidad

```text
Datos históricos
      ↓
DataAgent / MatchFeatureBuilder
      ↓
Vector de características (22 variables)
      ↓
StandardScaler
      ↓
Regresión Logística Multiclase
      ↓
Logits (zH, zD, zA)
      ↓
Softmax
      ↓
Probabilidades (%)
      ↓
AnalysisAgent
      ↓
Nivel de confianza