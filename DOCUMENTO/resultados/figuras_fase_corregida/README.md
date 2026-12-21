# Figuras de la fase corregida

Generadas desde:

- `output/experimentos_fase_corregida/resultados_consolidados.csv`
- `output/experimentos_fase_corregida/estadisticas/`
- `output/experimentos_fase_corregida/multi__*/train/...` y
  `output/experimentos/single__*/train/...` para las curvas de entrenamiento.

El consolidado tiene 350 filas:

- 150 filas de los modelos `multi` reentrenados con el vector de fase corregido.
- 150 filas de `single`, reutilizadas porque esa arquitectura no usa `_phase_vector`.
- 50 filas de baselines, reutilizadas porque tampoco dependen de `_phase_vector`.

## Métricas

- **Principal:** `mean_waiting_time` = media temporal de `system_total_waiting_time`
  (`System Total Waiting Time`, veh·s). Es la columna nativa de `sumo-rl` que
  suma, en cada paso, el tiempo de detención actual de los vehículos presentes.
- **Secundaria:** `max_stopped` = máximo de `system_total_stopped`
  (`System Total Stopped`, vehículos). Representa el pico de vehículos
  detenidos simultáneamente.
- **Apoyo:** `mean_stopped` = media temporal de `system_total_stopped`,
  `mean_waiting_time_per_vehicle` = media temporal de `system_mean_waiting_time`
  y `mean_speed` = media temporal de `system_mean_speed`.

La comparación entre los modelos `multi` anteriores y los corregidos se guarda
solo en `output/experimentos_fase_corregida/comparacion_interna_multi*.csv`;
no forma parte del manuscrito.

## Figuras insertadas en el manuscrito

Generadas con `scripts/figuras_fase_corregida.py`:

- `fig_manuscrito_entrenamiento_centralizado.png` → Figura 7
- `fig_manuscrito_pruebas_centralizado.png` → Figura 8
- `fig_manuscrito_entrenamiento_descentralizado.png` → Figura 10
- `fig_manuscrito_pruebas_descentralizado.png` → Figura 11
- `fig_manuscrito_comparacion_combined.png` → Figura 12
- `fig_manuscrito_comparacion_diff_waiting.png` → Figura 13
- `fig_manuscrito_comparacion_pressure.png` → Figura 14

Las Figuras 6 y 9 son las superficies de calibración de los pesos, que no
cambiaron. El resto de PNG (`fig_boxplot_rutas.png`, `fig_espera_media.png`,
etc.) son salidas crudas del análisis estadístico y no se insertan en el
manuscrito.
