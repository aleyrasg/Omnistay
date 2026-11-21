# omnistay-synth

Genera historial de ocupación y consumo para entrenar los modelos mientras no haya meses de datos reales (riesgo principal del plan, sección 3).

Capas del generador, en orden:

1. Ocupación diaria por hotel: estacionalidad anual, día de la semana, feriados de Jalisco y eventos.
2. Huéspedes-noche, llegadas y salidas derivadas de la ocupación.
3. Consumo por tipo de insumo según la Tabla 16 (Poisson para amenities, recetas para F&B, intermitente para refacciones, ciclos de lavado para blancos).
4. Ruido y merma inyectada en fechas conocidas, para medir si las alertas la detectan.

Los parámetros se calibran con las entrevistas OE1 y, si existe, con los datos del hotel piloto. Usar siempre `--seed` para que los experimentos sean reproducibles.
