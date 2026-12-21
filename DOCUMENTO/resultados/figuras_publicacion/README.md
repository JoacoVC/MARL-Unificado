# Figuras de publicación — estudio SARSA (fase corregida)

Versión editorial de las figuras del manuscrito (Figuras 7, 8, 10–14) y cinco
figuras suplementarias (S1–S5) generadas desde la fase corregida del vector de
fase. Sustituyen visualmente a los PNG de
`DOCUMENTO/resultados/figuras_fase_corregida/`, que **no se modifican ni se
eliminan**. Esta carpeta es nueva y autónoma.

- Script reproducible: `scripts/figuras_publicacion.py`
- Estilo/exportación: `scripts/publication_style.py`
- Datos de entrada: solo lectura (no se altera ningún CSV, modelo o figura previa)
- Fecha de generación de esta versión: 2026-12-19

## Reproducción

Desde la raíz del repositorio (`MARL-Unificado/`), con el entorno
`traffic-rl` (Python 3.10.22; `numpy`, `pandas`, `matplotlib`, `scipy`):

```powershell
& "C:\Users\Joaco\miniconda3-pbe\envs\traffic-rl\python.exe" scripts\figuras_publicacion.py
```

Por defecto escribe en `DOCUMENTO/resultados/figuras_publicacion/` (se puede
cambiar con `--output-dir`). No requiere SUMO ni volver a entrenar modelos: lee
los resultados consolidados ya existentes. La ejecución tarda unos segundos y
es determinista (jitter con semilla fija `JITTER_SEED = 20261219`).

El script verifica antes de dibujar:

- 350 filas en el consolidado, sin duplicados `(method, train_seed, test_seed)`;
- 50 filas por método RL (semillas de entrenamiento 42–46 × rutas 42–51) y 10 por
  baseline (solo rutas 42–51);
- ausencia de NaN y de valores no positivos en las cinco métricas; `n_steps`
  igual a 1440 en todas las filas;
- 300 filas de entrenamiento (`2 arquitecturas × 3 recompensas × 5 semillas × 10 episodios`),
  cada CSV de episodio con 1440 pasos;
- que `mean_a`, `mean_b` y el p-valor de Wilcoxon de `comparaciones.csv`
  coincidan con los recalculados desde `medias_por_ruta.csv`;
- límites de escala logarítmica siempre sobre datos positivos y con límites
  explícitos de eje.

## Fuentes de datos y procedencia

| Fuente (relativa a la raíz) | Uso | Filas |
|---|---|---:|
| `output/experimentos_fase_corregida/resultados_consolidados.csv` | Datos primarios de todas las figuras de evaluación, S1–S5 excepto curvas | 350 |
| `output/experimentos_fase_corregida/estadisticas/comparaciones.csv` | p-valores, Holm, `r_rb` y contraste usado en figS4 y `datos/` | — |
| `output/experimentos_fase_corregida/multi__*/train/seed_*/run/run_conn0_ep*.csv` | Curvas de entrenamiento descentralizado reentrenado | 150 CSV |
| `output/experimentos/single__*/train/seed_*/run/run_conn0_ep*.csv` | Curvas de entrenamiento centralizado **reutilizadas** (no usan `_phase_vector`) | 150 CSV |

Composición del consolidado:

- 150 filas de `multi` reentrenado con el vector de fase corregido (3 recompensas × 5 semillas × 10 rutas);
- 150 filas de `single` reutilizadas (3 recompensas × 5 semillas × 10 rutas);
- 50 filas de baselines reutilizados (5 controles × 10 rutas);
- sin valores faltantes ni ejecuciones fallidas. Todos los episodios de prueba duran 1440 pasos.

Hashes SHA-256 de las entradas principales (snapshot de esta generación):

```
14505adff913b1293bf6c7a8f19d3138edf834a1be9d182b86947e8797705ddd  resultados_consolidados.csv
8f49415c112fb6d104d664b2cfbe3907f877b1bfe2084ec1ad6e4e420abce048  estadisticas/comparaciones.csv
```

`manifest.csv` (en esta carpeta) lista todos los archivos de salida con tamaño,
SHA-256 y dimensiones; es una fotografía de integridad de la versión generada.

## Métricas, unidades y diseño

Unidad experimental: **ruta de prueba** (`test_seed` 42–51). Semillas 42–46 son
rutas *vistas* durante el entrenamiento; 47–51 son *no vistas*. Semillas de
entrenamiento: 42–46.

Para cada método RL, el valor por ruta es el promedio sobre las 5 semillas de
entrenamiento; los baselines no dependen de semilla (un valor por ruta). Por
tanto, en todas las vistas por ruta con RL y baseline juntos, cada punto es una
media de ruta (promedio de 5 semillas en RL) y `n = 10` rutas.

| Columna del consolidado | Significado | Unidad |
|---|---|---|
| `mean_waiting_time` (**primaria**) | Media temporal de `system_total_waiting_time` de sumo-rl: en cada paso suma la espera actual de los vehículos presentes; luego se promedia sobre los pasos del episodio | veh·s |
| `max_stopped` (secundaria) | Máximo de `system_total_stopped` en el episodio (vehículos detenidos simultáneamente) | veh |
| `mean_stopped` (apoyo) | Media temporal de `system_total_stopped` | veh |
| `mean_waiting_time_per_vehicle` (apoyo) | Media temporal de `system_mean_waiting_time` | s |
| `mean_speed` (apoyo) | Media temporal de `system_mean_speed` | m/s |
| `n_steps` | Pasos del episodio (todos 1440) | pasos |

Advertencias de interpretación (sin cambios respecto del protocolo):

- `mean_waiting_time` es una suma por paso del tiempo de espera de los vehículos
  presentes (veh·s), **no** demora por viaje ni espera media por vehículo.
- `mean_waiting_time_per_vehicle` sí es una espera media por vehículo (s).
- No se excluyen atípicos, no se recortan ejes ni se oculta la saturación. La
  recompensa de presión alcanza valores de ~10^5–10^6 veh·s; por eso se muestra
  en escala logarítmica en todos los paneles donde aparece, con advertencia
  explícita en la etiqueta del eje y en el pie. `figS3(b)` anota la semilla 44
  de presión descentralizada, que queda muy por debajo del resto (~1,5×10^4
  frente a ~3×10^5 veh·s), mostrándola sin excluirla.

## Estadística y codificación visual

- **Intervalos de las figuras:** media entre rutas ± IC 95 % de Student-t
  (`t_{0.975, n-1} · s / sqrt(n)`), con `n = 10` rutas en las vistas generales
  (fig07, fig08, fig10, fig11, fig12–14, figS1, figS3, figS4, figS5) y `n = 5`
  rutas por subconjunto en figS2.
- **Puntos por ruta:** cada punto es la media de una ruta (en RL, promedio de 5
  semillas). En fig08/11/S1/S2/S5 los puntos de métodos distintos con la misma
  ruta comparten `test_seed`; en fig08/11/S1/S2/S5 las líneas/posición no
  conectan rutas distintas como si fueran pareadas. En figS4 sí se muestra la
  diferencia pareada por ruta (descentralizado − centralizado).
- **Curvas de entrenamiento (fig07, fig10):** línea gruesa con marcadores =
  media de las 5 semillas; líneas finas = cada semilla; banda sombreada = rango
  mínimo–máximo entre semillas en cada episodio (**no** es IC ni desviación
  estándar). Eje y logarítmico.
- **Sensibilidad entre semillas (figS3):** cada punto es la media de un modelo
  (una semilla de entrenamiento) sobre las 10 rutas de prueba; línea negra =
  media de las 5 semillas. No se conectan puntos entre métodos.
- **Dispersión (figS5):** cada punto es una observación modelo-ruta (50 por
  método RL = 5 semillas × 10 rutas; 10 por baseline). Cajas: cuartiles,
  mediana y bigotes 1,5 × IQR, sin ocultar puntos extremos (`showfliers=False`
  porque todos los puntos se dibujan con jitter). Es una figura descriptiva: la
  inferencia primaria no usa estas observaciones como réplicas independientes.
- **Prueba primaria (citada en figS4 y en `comparaciones.csv`):** Wilcoxon de
  rangos con signo **pareado por ruta** sobre las medias por ruta (`n = 10`),
  con corrección de Holm dentro de la familia `rl` (15 contrastes por métrica y
  subconjunto). `r_rb` = correlación rank-biserial (valores negativos indican
  menos espera con la arquitectura descentralizada en el contraste `multi − single`).
  Las anotaciones de figS4 se leen de `comparaciones.csv` y se contrastan con el
  recálculo directo desde los datos; no se introducen p-valores a mano.
- **Pruebas secundarias (no dibujadas):** Mann-Whitney y modelo mixto
  `valor ~ método + (1|ruta) [+ (1|semilla)]` (o OLS agrupado de respaldo) están
  en `output/experimentos_fase_corregida/estadisticas/comparaciones.csv` y se
  copian íntegras en `datos/contrastes_primarios_rl.csv` (15 contrastes por
  pares de métodos RL, métrica primaria, subconjunto `todas`). Mann-Whitney se
  considera secundaria porque las observaciones modelo-ruta son dependientes.

Codificación de color/forma (redundante, apta para daltonismo y escala de grises):

| Arquitectura | Color Okabe-Ito | ΔW | Combinada | Presión |
|---|---|---|---|---|
| Descentralizada (`multi`) | azul `#0072B2` | círculo, línea sólida | cuadrado, línea discontinua | triángulo, línea punteada |
| Centralizada (`single`) | bermellón `#D55E00` | círculo, línea sólida | cuadrado, línea discontinua | triángulo, línea punteada |
| Max-Pressure (control) | negro | — | — | diamante |
| Ciclos fijos 10/20/30/40 s (control) | grises crecientes | — | — | círculos/cuadrados/triángulos/diamantes |

En la arquitectura centralizada `w₂ = 0`, por lo que ΔW y combinada producen
exactamente las mismas decisiones y métricas; sus trazos se superponen y se
indica en el pie de fig07, fig08, fig11 y figS1.

## Catálogo de figuras

Todas las figuras existen en tres formatos con el mismo nombre base:
`editable/<stem>.pdf`, `editable/<stem>.svg` y `png/<stem>.png` (600 dpi).
Tamaño físico aproximado: 7,1–7,2 × 3,2–4,0 pulgadas (el `bbox_inches="tight"`
ajusta levemente el lienzo PNG).

| Stem | Corresponde a | Paneles / contenido | Columnas y transformaciones |
|---|---|---|---|
| `fig07_entrenamiento_centralizado` | Figura 7 | Entrenamiento SARSA centralizado; 3 recompensas superpuestas; media + 5 semillas + rango; escala log y | `system_total_waiting_time` de CSV de episodios single; promedio temporal por episodio (1440 pasos); ejes episode 0–9 vs espera (veh·s) |
| `fig08_pruebas_centralizado` | Figura 8 | Evaluación a 10 rutas: (a) espera total ΔW/combinada/Max-Pressure (lin); (b) espera total presión/Max-Pressure (log); (c) máximo de detenidos de 4 métodos (lin) | `mean_waiting_time` (a,b) y `max_stopped` (c) por ruta; puntos + media ± IC95 % t |
| `fig10_entrenamiento_descentralizado` | Figura 10 | Igual a fig07 para SARSA descentralizado | CSV de episodios multi reentrenados |
| `fig11_pruebas_descentralizado` | Figura 11 | Igual a fig08 para SARSA descentralizado | `mean_waiting_time`, `max_stopped` |
| `fig12_comparacion_combinada` | Figura 12 | Recompensa combinada: (a) espera total, (b) máximo de detenidos, (c) espera media por vehículo; descentralizado vs centralizado vs Max-Pressure, líneas grises por ruta | `mean_waiting_time`, `max_stopped`, `mean_waiting_time_per_vehicle`; ejes lineales |
| `fig13_comparacion_diff_waiting` | Figura 13 | Igual a fig12 para recompensa ΔW | `mean_waiting_time`, `max_stopped`, `mean_waiting_time_per_vehicle`; ejes lineales |
| `fig14_comparacion_presion` | Figura 14 | Igual a fig12 para recompensa de presión; (a) y (c) en escala logarítmica por saturación; (b) lineal | `mean_waiting_time` (log), `max_stopped` (lin), `mean_waiting_time_per_vehicle` (log); sin recortes |
| `figS1_resultados_globales` | Suplementaria nueva | Todos los métodos con espera total: (a) RL + Max-Pressure (lin), (b) ciclos fijos (lin, miles en formato es), (c) recompensa de presión (log) | `mean_waiting_time`; puntos por ruta + media/IC95 % |
| `figS2_generalizacion_rutas` | Suplementaria nueva | Rutas vistas (42–46, círculo) vs no vistas (47–51, triángulo): (a) ΔW/combinada/Max-Pressure (lin), (b) presión/Max-Pressure (log); sin conectar subconjuntos | `mean_waiting_time`; n = 5 rutas por subconjunto; media ± IC95 % t |
| `figS3_sensibilidad_semillas` | Suplementaria nueva | Variación entre semillas de entrenamiento: (a) ΔW/combinada (lin), (b) presión (log, anota semilla 44 de multi) | `mean_waiting_time_seed` = media de las 10 rutas por modelo; 5 puntos por método; línea negra = media |
| `figS4_diferencias_arquitectura` | Suplementaria nueva | Diferencia pareada por ruta descentralizado − centralizado para ΔW, combinada y presión, con anotación de Δ, % vs centralizado, Wilcoxon, Holm y `r_rb` | `medias_por_ruta.csv` (`multi__r − single__r` por ruta); banda gris = rutas no vistas 47–51; panel presión con eje y amplio para incluir −273 692 veh·s |
| `figS5_dispersion_observaciones` | Suplementaria nueva | Distribución de observaciones modelo-ruta: (a) ΔW/combinada/Max-Pressure (lin), (b) presión/Max-Pressure (log) | 350 observaciones `mean_waiting_time`; puntos con jitter + cajas (Q1, mediana, Q3, bigotes 1,5 IQR); escala log en (b) |

## Datos derivados (`datos/`)

Generados por el mismo script a partir de las fuentes (sin ediciones manuales):

| Archivo | Filas | Columnas | Contenido |
|---|---:|---|---|
| `medias_por_ruta.csv` | 110 | `method, test_seed, mean_waiting_time, max_stopped, mean_stopped, mean_waiting_time_per_vehicle, mean_speed, architecture, reward, control, subset` | Media por método y ruta; en RL promedio de 5 semillas; `subset` = `vistas`/`no_vistas`; base de las figuras de evaluación |
| `medias_por_semilla_entrenamiento.csv` | 30 | `method, train_seed, mean_waiting_time_seed` | Media sobre las 10 rutas para cada modelo/semilla; base de figS3 |
| `entrenamiento_por_semilla_episodio.csv` | 300 | `architecture, reward, train_seed, episode, mean_waiting_time` | Media temporal de `system_total_waiting_time` por episodio; base de fig07/fig10 |
| `resumen_por_metodo_medias_por_ruta.csv` | 55 | `method, architecture, reward, control, metric, n_routes, n_observations, mean_route_mean, sd_route_means, ci95_low_t, ci95_high_t, ci95_half_t` | Resumen media entre rutas ± IC95 % t por método y métrica (55 = 11 métodos × 5 métricas) |
| `contrastes_primarios_rl.csv` | 15 | mismo esquema que `comparaciones.csv` (25 columnas) | 15 contrastes por pares de métodos RL en la métrica primaria (`mean_waiting_time`, subconjunto `todas`), con Wilcoxon, Holm, Mann-Whitney, Cliff y modelo mixto |

## Formatos y control de calidad

- **PDF:** 12 archivos, una página, vectoriales, cabecera `%PDF-1.4`, fuentes
  DejaVu Sans / DejaVu Sans-Bold incrustadas como subconjuntos Type 42
  (`pdf.fonttype = 42`), sin fecha en metadatos (`CreationDate: None`).
- **SVG:** 12 archivos, XML válido, texto editable (`svg.fonttype = none`,
  `font-family: DejaVu Sans`). Si el sistema de composición no tiene DejaVu Sans,
  el visor sustituirá la fuente; para trazados idénticos usar el PDF o instalar
  la fuente.
- **PNG:** 12 archivos a 600 dpi (metadato ≈ 600 dpi), fondo blanco opaco
  (canal alfa todo 255), ancho 4221–4318 px y alto 1971–2382 px (véase `manifest.csv`).
- Cada figura incluye pie con definición de puntos, intervalos, tamaño de
  muestra y notas de escala/transformación; los títulos de panel están en dos
  líneas para evitar solapes; los paneles comparables comparten escala cuando
  procede (p. ej. fig08/11 y fig12/13 usan los mismos límites en espera total).
- Comprobado en las 12 figuras: sin textos recortados, sin leyendas fuera del
  lienzo, sin solapes de títulos/etiquetas, ejes con unidades y escala
  explícitas. Las curvas de entrenamiento usan rango, no IC, y así se indica.

## Diferencias respecto de las figuras antiguas

- Las figuras 7, 8, 10–14 sustituyen a los PNG de `figuras_fase_corregida/`
  (misma fuente de datos, nueva maquetación y exportación vectorial). Las
  Figuras 6 y 9 (superficies de calibración de pesos) no se regeneran aquí.
- S1–S5 son nuevas y no tienen equivalente previo en el manuscrito.
- No se reentrenó ni re-evaluó nada para generar estas figuras; se leen los
  resultados ya consolidados de la fase corregida.
- Decisión editorial aplicada: en las vistas de evaluación se mantienen todos
  los puntos (incluida la presión con valores enormes) y se usa escala
  logarítmica en lugar de recortar u ocultar; en figS4/figS5 se conserva el
  rango completo de las diferencias/observaciones.
- Decisión editorial aplicada: los colores de arquitectura son Okabe-Ito y la
  recompensa se distingue además por marcador y estilo de línea; los baselines
  usan negro/grises y Max-Pressure un diamante negro.
