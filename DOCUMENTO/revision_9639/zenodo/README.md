# Control semafórico centralizado y descentralizado con True Online SARSA(λ) en un corredor SUMO de dos intersecciones

**Código, configuración, rutas, resultados, estadísticas, modelos y figuras del Manuscrito 9639**

- **Versión del depósito:** `v1.0-revision-9639` (borrador)
- **Autores:** `[COMPLETAR POR LOS AUTORES: Nombre Apellido1; Nombre Apellido2; Nombre Apellido3]`
- **Afiliaciones:** `[COMPLETAR POR LOS AUTORES]`
- **Fecha de publicación:** `[COMPLETAR POR LOS AUTORES: AAAA-MM-DD]`
- **DOI de Zenodo:** `[COMPLETAR POR LOS AUTORES: 10.5281/zenodo.XXXXXXX]`
- **URL de Zenodo:** `[COMPLETAR POR LOS AUTORES: https://doi.org/10.5281/zenodo.XXXXXXX]`
- **Repositorio de desarrollo:** `[COMPLETAR POR LOS AUTORES: URL del repositorio]`
- **Licencia recomendada:** MIT para el código y CC BY 4.0 para datos y figuras
  `[COMPLETAR POR LOS AUTORES: confirmar licencia y añadir archivo LICENSE]`

Este depósito acompaña al manuscrito revisado **9639** y reúne todo el material
necesario para reproducir el protocolo experimental, el análisis estadístico y
las figuras de publicación del estudio sobre control semafórico con True Online
SARSA(λ) en un corredor de dos intersecciones modelado en SUMO (`J17`, `J18`).

## Contenido del depósito

| Ruta | Descripción |
|---|---|
| `control_de_trafico.py`, `experimentos.py` | Ejecución de un experimento y orquestador del protocolo completo (rutas, entrenamiento, prueba, controles y análisis). |
| `scripts/` | Entorno, agentes SARSA y Max-Pressure, generación de rutas, análisis estadístico y figuras. |
| `configs/` | Configuraciones YAML del protocolo, entrenamiento, evaluación y pesos. |
| `interseccion/` | Red SUMO (`nueva_interseccion.net.xml`), diez rutas reproducibles (`rutas/ruta_seed_42.rou.xml` a `ruta_seed_51.rou.xml`) y su manifiesto. |
| `output/experimentos_fase_corregida/` | Resultados del protocolo corregido: `resultados_consolidados.csv` (350 filas), `resultados.csv`, `comparacion_interna_multi*.csv`, `estadisticas/` (pruebas, descriptivos y figuras) y directorios `multi__*/` con modelos, entrenamiento y prueba. |
| `output/experimentos/single__*/` | Modelos y resultados de la arquitectura centralizada reutilizados (sus trayectorias no usan el vector de fase del vecino). |
| `output/experimentos/baseline__*/` | Resultados de los cinco controles: cuatro ciclos fijos y Max-Pressure. |
| `output/_diag_presion_invertida/` | Diagnóstico auxiliar del signo de la recompensa de presión. |
| `DOCUMENTO/resultados/figuras_publicacion/` | Figuras de publicación en PNG, PDF y SVG, tablas derivadas (datos) y manifiesto. |
| `DOCUMENTO/resultados/figuras_fase_corregida/` | Figuras de resultados de la fase corregida. |
| `DOCUMENTO/resultados/nota_presion.md` | Nota técnica sobre la recompensa de presión. |
| `CITATION.cff` | Metadatos de citación sugeridos (actualizar DOI y autores). |

### Protocolo y resultados principales

- **Arquitecturas:** centralizada (`single`: un agente, 16 acciones conjuntas)
  y descentralizada (`multi`: dos agentes, 4 acciones por agente, cada uno
  observa la fase activa del semáforo vecino).
- **Recompensas:** diferencia de tiempo de espera (ΔW), presión nativa de
  sumo-rl y recompensa combinada ponderada.
- **Calibración:** malla de 11 × 11 combinaciones de \((w_1, w_2)\), cinco
  repeticiones por combinación y por arquitectura (1210 corridas en total),
  sobre la ruta de entrenamiento (semilla 42, 7200 s). Pesos congelados:
  \((3{,}0; 0{,}0)\) en la arquitectura centralizada y \((6{,}0; 0{,}3)\) en la
  descentralizada.
- **Entrenamiento:** cinco semillas (42–46), diez episodios de 7200 s por
  semilla.
- **Evaluación:** diez rutas (semillas 42–51; cinco vistas y cinco no vistas),
  más controles de ciclo fijo (verdes de 10, 20, 30 y 40 s; ciclos de 52, 92,
  132 y 172 s) y Max-Pressure.
- **Métrica primaria:** espera total del sistema, media temporal de
  `system_total_waiting_time` (veh·s).
- **Resultado principal:** con ΔW, la arquitectura descentralizada redujo la
  espera total un 13,04 % frente a la centralizada (290,49 vs 334,06 veh·s;
  Wilcoxon pareado por ruta p = 0,001953; Holm = 0,0293). Con la recompensa
  combinada no se detectó diferencia (p = 0,9219). La recompensa nativa de
  presión saturó la red en ambas arquitecturas y se reporta como resultado
  negativo reproducible.

El depósito incluye los resultados consolidados del protocolo. Los archivos CSV
crudos del barrido de calibración de pesos no forman parte de este depósito;
los resultados y las superficies de respuesta de calibración se reportan en el
manuscrito (Figuras 6 y 9).

## Reproducción

### Requisitos

- Python 3.10 con las versiones fijadas en `requirements.txt` (entorno
  `traffic-rl`; ver `environment.yml`).
- Eclipse SUMO 1.29 instalado y `SUMO_HOME` definido.
- Las figuras y el análisis estadístico no requieren SUMO ni reentrenar.

### Análisis estadístico (sin SUMO)

```bash
python scripts/analisis_estadistico.py \
  --input output/experimentos_fase_corregida/resultados_consolidados.csv \
  --output-dir output/verificacion/estadisticas
```

Los resultados ya generados se encuentran en
`output/experimentos_fase_corregida/estadisticas/`.

### Figuras de publicación (sin SUMO)

```bash
python scripts/figuras_publicacion.py
```

El script lee `output/experimentos_fase_corregida/resultados_consolidados.csv`,
`output/experimentos_fase_corregida/estadisticas/comparaciones.csv` y los CSV de
entrenamiento por episodio; escribe en
`DOCUMENTO/resultados/figuras_publicacion/`. Verifica los recuentos, métricas y
contrastes antes de dibujar. No requiere SUMO.

### Repetición completa del protocolo (requiere SUMO)

```bash
python scripts/generate_routes.py
python experimentos.py --config configs/experimento_estadistico.yaml --phase all --jobs 8
```

El protocolo completo es costoso (7200 s por episodio y cientos de corridas);
los resultados, modelos y figuras ya están incluidos en el depósito. Para
evaluar un modelo guardado con `control_de_trafico.py`, use
`configs/evaluar_modelo.yaml` (la copia del paquete apunta al modelo corregido
`output/experimentos_fase_corregida/multi__diff_waiting/models/seed_42/run.pkl`).

## Notas de versión y trazabilidad

- Los resultados y modelos de `output/experimentos_fase_corregida/multi__*` y
  `resultados_consolidados.csv` corresponden al protocolo con el vector de fase
  corregido; los resultados `single__*` y los controles se reutilizan de
  `output/experimentos/` porque no dependen de ese vector.
- Los modelos `multi__*` de `output/experimentos/` son anteriores a la
  corrección del vector de fase y **no** forman parte de este depósito.
- Para la revisión por pares doble ciega, utilice el manuscrito y los archivos
  anonimizados; este depósito público incluye la identidad de los autores en sus
  metadatos. Los archivos internos de revisión del manuscrito no se incluyen.
- Las rutas absolutas de usuario en `manifest.yaml` y en el README de figuras
  fueron normalizadas en la copia preparada para el depósito (salida de
  `preparar_paquete.py`).

## Citación

Véase `CITATION.cff`. Formato sugerido (completar autores y DOI):

> Autores. *Control semafórico centralizado y descentralizado con True Online
> SARSA(λ) en un corredor SUMO de dos intersecciones: código, datos y resultados*.
> Zenodo, v1.0-revision-9639. doi: `[COMPLETAR: DOI de Zenodo]`.

### BibTeX

```bibtex
@misc{marl_unificado_revision_9639,
  author       = {[COMPLETAR POR LOS AUTORES]},
  title        = {Control semafórico centralizado y descentralizado con True Online SARSA(lambda) en un corredor SUMO de dos intersecciones: código, datos y resultados},
  year         = {[COMPLETAR: AAAA]},
  version      = {v1.0-revision-9639},
  publisher    = {Zenodo},
  doi          = {[COMPLETAR: 10.5281/zenodo.XXXXXXX]},
  url          = {[COMPLETAR: https://doi.org/10.5281/zenodo.XXXXXXX]}
}
```
