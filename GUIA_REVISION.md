# Guía de revisión

Documento de apoyo para revisar el código y el diseño experimental de este
proyecto. No sustituye al `README.md`, que describe la instalación y el uso.

## Qué es el proyecto

Control semafórico con aprendizaje por refuerzo (SARSA con trazas de
elegibilidad y aproximación lineal de Fourier) sobre una red SUMO fija de dos
intersecciones (`J17`, `J18`). El trabajo compara dos arquitecturas:

- **centralizada** (`Mode: single`): un único agente con acción conjunta sobre
  los dos semáforos;
- **descentralizada** (`Mode: multi`): un agente por semáforo que comparte la
  fase del vecino como parte del estado.

La misma base de código soporta ambas; la arquitectura se elige en el YAML, no
en el código Python.

## Cómo fluye una ejecución

```
control_de_trafico.py  ->  scripts/runner.py  ->  scripts/custom_environment.py
                              |                        (subclase de sumo_rl)
                              +-> scripts/agents.py (SarsaAgent / MaxPressureAgent / FixedCycle)
```

`experimentos.py` es el orquestador del protocolo del artículo: genera las
rutas, entrena las 5 semillas por configuración, evalúa cada modelo en las 10
rutas, corre los controles y llama al análisis estadístico. Cada unidad de
trabajo es independiente, por eso se puede paralelizar con `--jobs N` y
reanudar por fases.

## Por dónde empezar

En este orden, que va de lo estructural a lo específico:

1. `scripts/custom_environment.py` (3 KB). Es la pieza más pequeña y fija el
   contrato con sumo-rl: cómo se inyectan la recompensa y los pesos.
2. `scripts/agents.py` (~21 KB). Las tres políticas. Interesa revisar
   `SarsaAgent._joint_state` / `_decode_action` (modo `single`),
   `_apply_max_green` y `MaxPressureAgent._select_phase`.
3. `scripts/runner.py` (~9 KB). Bucle de entrenamiento y evaluación; aquí vive
   el manejo de observaciones parciales de sumo-rl y la carga de modelos.
4. `experimentos.py` (~27 KB). Protocolo, reanudación, paralelización y
   manifest de procedencia.
5. `scripts/analisis_estadistico.py` (~24 KB). Pruebas y correcciones.

Los YAML de `configs/` son la interfaz: `experimento_estadistico.yaml` define
la matriz `2 arquitecturas × 3 recompensas × 5 semillas`.

## Cómo ejecutarlo sin gastar horas

El protocolo completo son ~5 h con 8 procesos en un equipo de escritorio. Para
una revisión funcional alcanza con:

```bash
# 1) Dependencias (ver README para SUMO)
python -c "import sumo_rl, gymnasium, linear_rl, statsmodels; print('OK')"

# 2) Un episodio de 200 s, en un directorio aparte
python experimentos.py --config configs/experimento_estadistico.yaml \
  --phase train --arch multi --reward combined \
  --episodes 1 --num-seconds 200 --output-root output/verificacion

# 3) Un control de referencia, igual de corto
python experimentos.py --config configs/experimento_estadistico.yaml \
  --phase baselines --num-seconds 200 --output-root output/verificacion
```

Tarda alrededor de un minuto y medio el primero y unos dos minutos el segundo.
Si se quiere ver SUMO en pantalla:

```bash
python control_de_trafico.py --config configs/prueba.yaml --gui
```

## Decisiones que pueden parecer errores y no lo son

Estas son las que más preguntas suelen generar al leer el código:

1. **`Max_green` se impone en el agente, no en sumo-rl.** sumo-rl 1.4.5
   conserva el parámetro pero lo ignora. Sin este parche un agente podía
   mantener un verde de 200 s con `Max_green: 60`. La restricción se aplica en
   `SarsaAgent._apply_max_green` y en `MaxPressureAgent._select_phase`, y la
   acción forzada es la que se envía al entorno y con la que se aprende.
2. **`single` no usa el flag `single_agent` de sumo-rl.** El entorno se
   construye siempre con `single_agent=False` y la acción conjunta se arma y se
   decodifica a mano (`_joint_state`, `_decode_action`). Así el estado
   concatenado y el decodificado son explícitos y auditables.
3. **Los pesos `w1/w2` solo afectan a `combined`.** Las recompensas nativas
   `pressure` y `diff-waiting-time` no los leen; el manifest lo registra como
   `weights_applied: false` para que no parezca una inconsistencia.
4. **La recompensa de presión usa el signo opuesto a Max-Pressure.**
   `pressure` de sumo-rl es `N_sal − N_ent`; Max-Pressure elige la fase que
   maximiza `N_ent − N_sal`. La combinada suma `+w2·P`. Está documentado y es
   intencional; ver la nota de limitaciones.
5. **`FIXED` y `SARSA` no se mezclan en un mismo Runner.** El entorno se cachea
   y `fixed_ts` no se puede cambiar después; el código lanza `ValueError` en vez
   de reutilizar el entorno equivocado.
6. **El ciclo fijo aplica el verde configurado también en la primera fase.**
   Sin reescribir el programa SUMO tras cada `reset()`, el primer verde de 42 s
   del programa por defecto contamina el ciclo.

## Resultados principales (protocolo final, 5 semillas × 10 rutas)

Espera media acumulada en vehículos·segundo; menor es mejor.

| Método | Espera media | Detenidos | Velocidad (m/s) |
|---|---:|---:|---:|
| Max-Pressure | 474,0 | — | — |
| Descentralizado · ΔW | 282,2 | 20,4 | 5,70 |
| Descentralizado · combinada | 327,6 | — | — |
| Centralizado · combinada | 334,1 | — | — |
| Ciclo fijo 30 s | 6.430,1 | — | — |
| Descentralizado · presión | 335.497,3 | 146,8 | 1,29 |
| Centralizado · presión | 487.616,7 | 198,7 | 0,77 |

Las celdas con «—» se omiten por brevedad; las cifras completas, con
desviación e intervalo de confianza, están en
`DOCUMENTO/resultados/tabla_principal.md`.

## Limitaciones conocidas

- La recompensa de presión nativa produce saturación. Se comprobó que el
  problema no es el signo: entrenar con `N_ent − N_sal` (lo que maximiza
  Max-Pressure) es incluso peor, porque premia tener los accesos llenos. La
  presión funciona como criterio relativo entre fases, no como suma escalar.
  Detalle en `DOCUMENTO/resultados/nota_presion.md`.
- Con 5 rutas no vistas, el menor p bilateral posible de Wilcoxon es 0,0625.
  Por eso la prueba principal es Wilcoxon pareado sobre las 10 rutas y el
  modelo mixto se reporta como robustez, no como confirmación.
- `single` con `w2 = 0` hace que `combined` sea proporcional a `diff_waiting`
  (×3), así que ambos métodos aprenden las mismas decisiones. Se reporta tal
  cual, sin presentarlo como dos resultados independientes.
- La calibración de pesos (`--experiment grid`) requirió 1210 corridas y se
  ejecutó fuera del protocolo final; el repositorio incluye el código, no los
  resultados de esa malla.

## Preguntas concretas para la revisión

1. ¿La formulación del estado en `single` (concatenación de observaciones +
   one-hot de fase) es defendible frente a alternativas como un estado
   agregado por intersección?
2. ¿El límite de verde impuesto en el agente (fuera de SUMO) introduce algún
   sesgo en la comparación con Max-Pressure, que usa el mismo criterio?
3. ¿El esquema estadístico (Wilcoxon pareado por ruta con Holm, y modelo mixto
   como robustez) es adecuado para 5 semillas y 10 rutas?
4. ¿Conviene reportar la recompensa de presión como limitación o retirarla de
   la comparación principal?

## Contenido del repositorio

Se versiona el código, los YAML, la red y las rutas SUMO, los resultados
completos del protocolo (CSV, modelos y estadísticas) y las tablas y figuras
del artículo. Quedan fuera únicamente el manuscrito en `.docx`, el registro
interno de cambios y la corrida anterior sin límite de verde.

- `output/experimentos/`: protocolo final completo (~630 MB).
- `output/_diag_presion_invertida/`: comprobación del signo de la presión.
- `DOCUMENTO/resultados/`: tablas, figuras y notas generadas desde los CSV.

## Datos para el análisis

Todas las cifras del artículo salen de estos archivos:

- `output/experimentos/resultados.csv`: una fila por método × semilla de
  entrenamiento × ruta. Columnas: `method`, `architecture`, `reward`,
  `train_seed`, `test_seed`, `mean_waiting_time` (espera acumulada en
  vehículos·segundo, media sobre los pasos de la simulación),
  `mean_stopped`, `mean_speed` y `n_steps`.
- `output/experimentos/<metodo>/test/model_<s>__route_<r>/run/*.csv`: la serie
  paso a paso (cada 5 s de simulación) de esa evaluación. Sirve para calcular
  cualquier métrica derivada: distribuciones, percentiles o ventanas temporales.
  Columnas: `step`, `system_total_stopped`, `system_total_waiting_time`
  (suma de la espera de los vehículos presentes, en vehículos·segundo),
  `system_mean_waiting_time` (espera media por vehículo),
  `system_mean_speed`, y las mismas tres métricas por cruce
  (`J17_stopped`, `J17_accumulated_waiting_time`, `J17_average_speed`, e
  igual para `J18`) más los agregados de `agents_*`.
- `output/experimentos/<metodo>/train/`: la curva de aprendizaje, un CSV por
  semilla y episodio.
- `output/experimentos/baseline__*/`: los controles sobre las mismas rutas.
- `output/experimentos/estadisticas/`: descriptivos y comparaciones ya
  calculados, con la misma nomenclatura que `scripts/analisis_estadistico.py`.

El manifest de procedencia (`output/experimentos/manifest.yaml`) registra
versiones, semillas, pesos y hash de cada ruta, por si hace falta citarlo.
