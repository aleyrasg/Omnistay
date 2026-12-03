# ml/

Exploración, preparación de datos, entrenamiento y evaluación de los modelos de OmniStay
(sección 5.8 del documento de stack). Lo que llega a producción se copia como código a
`backend/app/modules/analytics/` y lo ejecutan las tareas de Celery; aquí se experimenta.

| Carpeta | Contenido |
| --- | --- |
| `notebooks/` | Análisis exploratorio, ABC-XYZ, STL, comparación de modelos |
| `data/` | Datos locales (historial del hotel piloto, datos sintéticos). **No se versiona.** |

## Entorno

Usa las mismas dependencias que el worker:

```bash
cd backend
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[ml,dev]" jupyterlab
jupyter lab ../ml/notebooks
```

## Criterios de evaluación

- Validación temporal (nunca se entrena con datos posteriores a los de prueba).
- Métricas: WAPE, pérdida pinball (P50/P75/P90) y sesgo.
- Referencia: promedio del mismo día de la semana (insumos) y mismo mes del año anterior (ingresos).
- Un modelo nuevo solo reemplaza al anterior si mejora las tres métricas.
