# omnistay-ml

Implementa la Tabla 16 del protocolo. Estructura prevista:

| Módulo | Contenido |
| --- | --- |
| `metrics.py` | WAPE, pinball, sesgo (listo) |
| `baselines.py` | Promedio del mismo día de la semana y otros métodos de referencia |
| `classification.py` | ABC-XYZ por temporada |
| `decomposition.py` | STL |
| `models/poisson.py` | GLM de Poisson con huéspedes-noche como exposición |
| `models/lgbm_quantile.py` | LightGBM cuantílico global (P50, P75, P90) |
| `models/intermittent.py` | Croston / TSB |
| `validation.py` | Validación temporal (entrenar con el pasado, probar con las semanas siguientes) |
| `explain.py` | SHAP en lenguaje de gerente |
| `replenishment.py` | Punto de reorden y newsvendor |
| `anomalies.py` | Alertas de merma (residuo > 2σ) |

Regla: las funciones reciben y devuelven DataFrames. La lectura de la base de datos vive en `apps/worker`.
