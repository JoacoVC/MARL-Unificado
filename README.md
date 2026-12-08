# MARL-Unificado

Control semafórico con SARSA sobre una intersección SUMO de dos semáforos
(`J17`, `J18`). Unifica los proyectos `MARL2a2i` (multiagente) y `MARL-TC`
(un solo agente) en un único código; la arquitectura se elige desde el YAML.

Para revisar el código, `GUIA_REVISION.md` resume el recorrido recomendado, las
decisiones de diseño y las preguntas abiertas. Este README cubre instalación,
ejecución y el protocolo experimental completo.

## Instalación

Probado con Python 3.10, SUMO 1.29 y las versiones fijadas en
`requirements.txt`. Para revisar el código no hace falta ejecutar el protocolo
completo: con los pasos de "Verificar la instalación" basta.

### 1. SUMO

Descarga e instala SUMO desde <https://eclipse.dev/sumo/>:

- **Windows**: instalador `.msi` (por defecto en `C:\Program Files\SUMO`).
- **Linux (Ubuntu/Debian)**:
  ```bash
  sudo add-apt-repository ppa:sumo/stable
  sudo apt update
  sudo apt install sumo sumo-tools sumo-doc
  ```
- **macOS**: paquete `.pkg` del sitio de SUMO.

Después define `SUMO_HOME`:

```powershell
# Windows (una vez; luego reinicia la terminal)
[Environment]::SetEnvironmentVariable('SUMO_HOME', 'C:\Program Files\SUMO', 'User')
```

```bash
# Linux / macOS (añádelo a ~/.bashrc o ~/.zshrc)
export SUMO_HOME=/usr/share/sumo          # Linux con apt
export PATH="$SUMO_HOME/bin:$PATH"
```

En macOS la ruta depende del paquete instalado; `echo $SUMO_HOME` tras la
instalación o el propio instalador la indican.

Comprueba que responde:

```bash
echo $SUMO_HOME          # PowerShell: $env:SUMO_HOME
sumo --version
```

### 2. Entorno de Python

Con conda (recomendado, crea el entorno `traffic-rl` a partir de
`environment.yml`):

```bash
conda env create -f environment.yml
conda activate traffic-rl
```

O con `venv` si ya tienes Python 3.10:

```bash
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

`conda` no usa el canal `defaults` (evita el aviso de condiciones de uso de
Anaconda). Si `conda` no se reconoce en PowerShell, abre **Anaconda Prompt** o
ejecuta `conda init powershell` una vez y reinicia la terminal.

### 3. Verificar la instalación

```bash
python -c "import sumo_rl, gymnasium, linear_rl, statsmodels; print('dependencias OK')"
```

Y una corrida corta de extremo a extremo (un episodio de 200 s en un
directorio aparte, no toca los resultados del artículo):

```bash
python experimentos.py --config configs/experimento_estadistico.yaml --phase train --arch multi --reward combined --episodes 1 --num-seconds 200 --output-root output/verificacion
```

Debe terminar sin errores y dejar un CSV en
`output/verificacion/multi__combined/train/`. Si SUMO no arranca, casi siempre
es `SUMO_HOME` sin definir o `sumo` fuera del `PATH`.

## Estructura del repositorio

```
MARL-Unificado/
├── control_de_trafico.py   # punto de entrada: entrena/evalúa desde un YAML
├── experimentos.py         # protocolo del artículo por fases, con --jobs
├── configs/                # YAML de entrenamiento, prueba y protocolo
├── scripts/
│   ├── agents.py           # SarsaAgent, MaxPressureAgent, FixedCycle
│   ├── runner.py           # bucle de entrenamiento/evaluación
│   ├── custom_environment.py
│   ├── generate_routes.py  # genera las 10 rutas de prueba
│   ├── analisis_estadistico.py
│   ├── plotter.py
│   └── diagnostico_presion_invertida.py
├── interseccion/           # red SUMO y rutas (demanda)
├── scripts graficar/       # utilidades de gráficas antiguas (legado)
├── DOCUMENTO/              # manuscrito y material de resultados
└── output/                 # resultados generados (no versionado)
```

`output/` está en `.gitignore`: ocupa más de 1 GB y se regenera con
`experimentos.py`. Los CSV y figuras del protocolo se conservan fuera del
repositorio.

## Ejecutar

Siempre desde la carpeta `MARL-Unificado` (las rutas de `interseccion/`,
`configs/` y `output/` son relativas):

```powershell
# Entrenamiento multiagente (2 agentes, uno por semáforo)
python control_de_trafico.py --config configs/entrenamiento.yaml

# Entrenamiento con un único agente conjunto
python control_de_trafico.py --config configs/entrenamiento_single.yaml

# Búsqueda de pesos w1/w2 (recorre Optimization del YAML)
python control_de_trafico.py --config configs/prueba_pesos.yaml --experiment grid

# Evaluar un modelo guardado: primero descomenta Model: en el YAML y luego
python control_de_trafico.py --config configs/prueba.yaml --eval

# Ver SUMO-GUI
python control_de_trafico.py --config configs/prueba.yaml --gui
```

## Elegir la arquitectura desde el YAML

```yaml
Agent_settings:
  Mode: 'multi'    # 2 agentes SARSA, uno por semáforo
  # Mode: 'single' # 1 agente SARSA conjunto para los 2 semáforos
```

- `multi`: cada semáforo tiene su propio `TrueOnlineSarsaLambda`. El estado es
  su observación completa + el one-hot de fase del vecino. Acción: una fase
  por semáforo (espacio `Discrete(n_actions)` por agente).
- `single`: un solo `TrueOnlineSarsaLambda`. El estado concatena las
  observaciones de ambos semáforos y la acción es conjunta
  (`Discrete(n_actions ** n_semaforos)`), decodificada en una fase por
  semáforo.

No hace falta tocar Python para cambiar de modo: usa
`configs/entrenamiento.yaml` o `configs/entrenamiento_single.yaml` (o cambia
`Mode` en cualquier YAML).

## Configuración

`Agent_settings.Environment`:

| Clave | Descripción |
|---|---|
| `Net_file`, `Route_file` | Red y demanda SUMO (rutas relativas al proyecto) |
| `Gui` | `True` abre SUMO-GUI (lento; úsalo para depurar) |
| `Num_seconds` | Duración de cada episodio |
| `Min_green`, `Max_green`, `Yellow_time`, `Delta_time` | Parámetros del semáforo |
| `w1`, `w2` | Pesos de la recompensa: `w1*Δwaiting - w2*pressure` |

`Agent_settings.Instances` acepta `Agent_type: SARSA`, `FIXED`, `FIXED_CYCLE`
o `MAX_PRESSURE`. Para SARSA: `Runs`, `Alpha`, `Gamma`, `Epsilon`,
`FourierOrder`, `Lambda`, opcional `Model` (ruta a un `.pkl`) y opcional `Seed`.
Para `FIXED_CYCLE`, `Cycle_green` (segundos de verde por fase).

`Agent_settings.Optimization` (solo para `--experiment grid`):

```yaml
Optimization:
  w1: [6]
  w2: [0.8, 0.9, 1.0]
```

## Protocolo estadístico para el artículo

El protocolo entrena cada configuración con **5 semillas** y evalúa cada modelo
en **10 rutas** (las 5 de entrenamiento + 5 no vistas), y añade controles de
ciclo fijo y Max-Pressure sobre exactamente las mismas 10 rutas.

### 1. Generar las rutas

```powershell
python scripts/generate_routes.py
```

Crea `interseccion/rutas/ruta_seed_{42..51}.rou.xml` con los mismos parámetros
que la ruta original (7200 s, `period=1.5`, `binomial=3`). La semilla 42
reproduce exactamente los 4899 viajes de
`nueva_interseccion_entrenamiento(42).rou.xml`.

| Semillas | Uso |
|---|---|
| 42, 43, 44, 45, 46 | entrenamiento |
| 42–51 | prueba (42–46 vistas; 47–51 no vistas) |

El manifest con la correspondencia queda en
`interseccion/rutas/manifest.yaml`.

### 2. Ejecutar el protocolo

```powershell
# Todo de una vez (largo; ver coste estimado abajo)
python experimentos.py --config configs/experimento_estadistico.yaml --phase all --jobs 8

# O por fases, que se pueden relanzar sin repetir trabajo
python experimentos.py --config configs/experimento_estadistico.yaml --phase routes
python experimentos.py --config configs/experimento_estadistico.yaml --phase train --jobs 8
python experimentos.py --config configs/experimento_estadistico.yaml --phase test --jobs 8
python experimentos.py --config configs/experimento_estadistico.yaml --phase baselines --jobs 8
python experimentos.py --config configs/experimento_estadistico.yaml --phase analyze
```

`--jobs N` lanza N procesos independientes, cada uno con una única unidad de
trabajo (un modelo, un par modelo-ruta o un control). Cada hijo fija
`OMP_NUM_THREADS=1` y equivalentes de BLAS para no sobrecargar la máquina. Con
`--jobs 1` todo corre en serie dentro del proceso principal.

Cada fase reanuda: omite modelos y resultados ya existentes salvo que se pase
`--force`. Opciones útiles para dividir el trabajo o hacer pruebas cortas:

```powershell
--arch multi              # solo una arquitectura
--reward pressure,combined
--num-seconds 200         # sobrescribe Environment.Num_seconds
--episodes 1              # sobrescribe Train_episodes
--output-root output/prueba
```

La matriz completa es `2 arquitecturas × 3 recompensas × 5 semillas`:

- `multi__pressure`, `multi__diff_waiting`, `multi__combined`
- `single__pressure`, `single__diff_waiting`, `single__combined`

`combined` usa los pesos ya optimizados: `multi` con `w1=6, w2=0.3` y
`single` con `w1=3, w2=0`. `pressure` y `diff_waiting` usan las recompensas
nativas de sumo-rl. **Los pesos solo intervienen en `combined`**: las
recompensas nativas no leen `w1/w2`, así que los valores que el YAML declara
por arquitectura no afectan a esas corridas (el manifest lo marca con
`weights_applied: false`). Con `single`, `w2=0` deja `combined` proporcional a
`diff_waiting` (×3), por lo que ese par de métodos aprende las mismas
decisiones.

### 3. Controles de referencia

- `baseline__fixed_g{10,20,30,40}`: ciclo fijo con ese verde por fase y 3 s de
  amarillo; ciclo completo de 52, 92, 132 y 172 s respectivamente. Cada verde es
  una línea base independiente: se reportan los cuatro valores y no se elige un
  "mejor verde". El programa se ajusta en tiempo de ejecución y se reaplica en
  cada episodio.
- `baseline__max_pressure`: Max-Pressure estándar por fase. Para cada fase
  verde candidata calcula vehículos entrantes − salientes y elige la de mayor
  presión, respetando `Min_green`, `Max_green` y el amarillo de sumo-rl. Se
  ejecuta con el resto de controles; su inclusión en el artículo se decide
  después de ver los resultados (`Max_pressure.include_in_report: false` en el
  YAML solo marca esa decisión, no afecta a la ejecución).

Ambos controles corren sin aprendizaje y con el mismo `Delta_time` que SARSA.

### 4. Salidas y análisis

- `output/experimentos/resultados.csv`: una fila por método, semilla de
  entrenamiento y semilla de prueba, con espera media, detenidos y velocidad.
- `output/experimentos/estadisticas/descriptivos.csv`: media, desviación e
  IC 95% para `todas`, `vistas` y `no_vistas`.
- `output/experimentos/estadisticas/descriptivos_semillas.csv`: media de cada
  modelo (una semilla) sobre las rutas, para ver la dispersión entre semillas.
- `output/experimentos/estadisticas/comparaciones.csv`: comparaciones por
  pares con Wilcoxon pareado por ruta (prueba principal), Mann-Whitney sobre
  observaciones (secundaria), modelo mixto de robustez, tamaños de efecto y
  p-valores corregidos con Holm.
- `descriptivos.md`, `fig_espera_media.png`, `fig_boxplot_rutas.png`,
  `fig_espera_por_ruta.png`.
- `output/experimentos/manifest.yaml`: procedencia de la ejecución.
- `output/experimentos/_rows/`: una fila JSON por método, semilla y ruta (se
  consolidan en `resultados.csv` al terminar `test` y `baselines`).
- `output/experimentos/_logs/`: un log por unidad de trabajo cuando se usa
  `--jobs > 1`.

### 5. Lectura estadística

- La prueba principal es **Wilcoxon pareado por ruta**: se promedia cada método
  sobre sus modelos y se empareja por `test_seed` (n = 10 rutas; 5 en los
  subconjuntos), con Holm dentro de cada familia, métrica y subconjunto.
- Las comparaciones forman tres familias separadas: entre métodos de RL, entre
  controles, y RL frente a controles. El Holm no mezcla familias.
- El modelo mixto `valor ~ método + (1|ruta) [+ (1|semilla)]` se reporta como
  contraste de robustez; si no es estimable se usa OLS con errores agrupados
  por ruta y se anota.
- Mann-Whitney sobre las observaciones modelo-ruta queda como referencia
  secundaria: esas observaciones no son independientes (cada modelo aparece en
  10 rutas).
- `vistas` mide ajuste a la demanda de entrenamiento; `no_vistas` mide
  generalización a demanda nueva. Con 5 rutas no vistas el menor p bilateral
  posible de Wilcoxon es 0.0625.
- El informe evita afirmaciones de superioridad o veredictos: describe
  diferencias, incertidumbre y tamaño de efecto.

### 6. Coste estimado

En esta máquina, un episodio de entrenamiento de 7200 s tarda ~152 s con
`multi` y ~199 s con `single`. El protocolo completo (300 episodios de
entrenamiento + 300 evaluaciones + 50 corridas de control) ronda las **28 horas
en serie** y unas **5 horas con `--jobs 8`**. Conviene lanzarlo por fases o por
subconjuntos (`--arch`, `--reward`): cada fase reanuda donde quedó.

Al inicio de cada ejecución se escribe `output/experimentos/manifest.yaml` con
el hash del YAML, las versiones (Python, plataforma, SUMO, sumo-rl), las
semillas, los pesos congelados, los parámetros de los controles y el hash de
cada ruta usada. Si el manifest ya existe no se sobrescribe (salvo `--force`),
para que quede constancia de la ejecución que produjo los datos.

### 7. Notas de implementación que condicionan la lectura

- **`Max_green` se impone en el agente.** sumo-rl 1.4.5 guarda el parámetro
  pero lo ignora (su propio docstring dice "Warning: This parameter is currently
  ignored!"), así que el límite se aplica en `SarsaAgent._apply_max_green`
  (ambos modos) y en `MaxPressureAgent._select_phase`. Se mide el verde
  transcurrido como `time_since_last_phase_change - Yellow_time` y, al alcanzar
  `Max_green` (60 s), se pasa a la fase verde siguiente en orden cíclico. La
  acción forzada es la que se envía al entorno y con la que aprende el agente,
  de modo que la política no puede mantener un verde indefinido.
- **Signo de la recompensa de presión.** La recompensa nativa de sumo-rl es
  `r = N_sal − N_ent = −P`, mientras que el control Max-Pressure maximiza
  `P = N_ent − N_sal`; la recompensa combinada suma `+w2·P`. Es decir, la
  variante `pressure` y la variante `combined` usan la presión con signos
  opuestos.
- En una red de dos intersecciones, los carriles de salida de `J17` son los de
  entrada de `J18`, de modo que ambos agentes reciben señales contrapuestas
  sobre los mismos vehículos.

## Datos y modelos incluidos

El repositorio incluye la salida completa del protocolo final para que se pueda
revisar y reproducir sin reentrenar (~630 MB):

- `output/experimentos/resultados.csv`: una fila por método, semilla de
  entrenamiento y ruta (350 filas).
- `output/experimentos/<metodo>/train/`: 300 CSV de entrenamiento, uno por
  semilla, con la curva paso a paso.
- `output/experimentos/<metodo>/test/`: 350 CSV de evaluación, uno por par
  modelo-ruta.
- `output/experimentos/<metodo>/models/seed_<s>/run.pkl`: los 30 modelos.
- `output/experimentos/baseline__*`: las 50 corridas de control.
- `output/experimentos/estadisticas/`: descriptivos, comparaciones y figuras.
- `output/experimentos/_rows/`, `_logs/` y `manifest.yaml`: filas intermedias,
  logs y procedencia de la ejecución.
- `output/_diag_presion_invertida/`: comprobación del signo de la presión.

Reevaluar con los modelos ya entrenados (omite lo que ya existe):

```powershell
python experimentos.py --config configs/experimento_estadistico.yaml --phase test --jobs 8
```

Forzar el recálculo (sobrescribe CSV y resultados):

```powershell
python experimentos.py --config configs/experimento_estadistico.yaml --phase test --force
```

Evaluar un modelo concreto en una ruta concreta con la plantilla incluida:

```powershell
python control_de_trafico.py --config configs/evaluar_modelo.yaml --eval
```

`configs/evaluar_modelo.yaml` apunta a `multi__diff_waiting`, semilla 42, ruta
47; cambia `Mode`, `Route_file`, `Seed` y `Model` para otro caso. Reproduce la
misma corrida que el protocolo porque usa la semilla de la ruta.

Para lanzar semillas propias, edita `Train_seeds`/`Test_seeds` en el YAML y usa
`--output-root output/prueba` para no mezclar los resultados nuevos con los
publicados.

La corrida anterior, sin límite de verde (`output/experimentos_v1_sin_maxgreen/`),
no se incluye: no sustenta el artículo.

## Salidas

- CSV: `output/csv/<grupo>/<instancia>/<instancia>_conn<conn>_ep<n>.csv`
- Modelos: `output/models/<grupo>/<instancia>.pkl`
- Resumen de la grilla: `resumen_optimizacion_pesos.csv` y
  `mapa_optimizacion_pesos.png` dentro de la carpeta `Output_csv`.

El `.pkl` guarda los pesos aprendidos (objetos `TrueOnlineSarsaLambda`
completos), no solo hiperparámetros. Al cargar un `Model:` se valida que el
`Mode` y los IDs de semáforos coincidan.

## Diferencias con los proyectos originales

- La recompensa `combined_reward_weighted` ahora se pasa realmente a
  `SumoEnvironment` (`reward_fn=`). Antes se registraba pero el entorno seguía
  usando `diff-waiting-time`.
- Los pesos `w1/w2` viven en el `SumoEnvironment` y sobreviven a los `reset()`
  (sumo-rl recrea los `TrafficSignal` en cada episodio).
- Se tolera que sumo-rl devuelva observaciones solo de los semáforos que
  actúan en un paso (se conserva la última observación conocida).
- No se pueden mezclar `FIXED` y `SARSA` en el mismo Runner; se lanza un error
  claro en vez de reutilizar silenciosamente el entorno equivocado.
- Un `Agent_type` desconocido lanza `ValueError` (antes terminaba en
  `UnboundLocalError`).
