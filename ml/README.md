# ml/

Notebooks de análisis exploratorio y experimentos. **La lógica vive en `packages/ml`**; el notebook solo la llama y grafica, para que lo evaluado sea lo mismo que corre en producción.

- `make notebooks` abre JupyterLab con el workspace instalado.
- `data/` está fuera de git. Los datos sintéticos se regeneran con `uv run omnistay-synth --seed 42`.
- Cada experimento se registra en MLflow (`mlruns/`, fuera de git); de ahí salen las tablas de comparación de modelos para la tesis.

Convención de nombres: `NN-tema.ipynb` (por ejemplo `01-eda-consumo.ipynb`, `02-abc-xyz.ipynb`, `03-baselines.ipynb`).
