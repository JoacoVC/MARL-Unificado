"""Protocolo experimental para el artículo.

Fases:
  routes     genera las 10 rutas (seeds 42..51) y verifica la demanda
  train      entrena 5 modelos por (arquitectura, recompensa)
  test       evalúa cada modelo en las 10 rutas
  baselines  4 ciclos fijos (verde 10/20/30/40 s) + Max-Pressure
  analyze    descriptivos, Wilcoxon por ruta, modelo mixto y figuras

Cada unidad de trabajo (un modelo, un par modelo-ruta, un baseline) se ejecuta
en su propio proceso, de modo que `--jobs 8` lanza 8 simulaciones simultáneas.
Las filas resumen se guardan en `_rows/` y se consolidan al final de la fase,
lo que evita escrituras concurrentes sobre `resultados.csv`.

Ejemplos:
  python experimentos.py --config configs/experimento_estadistico.yaml --phase all --jobs 8
  python experimentos.py --config configs/experimento_estadistico.yaml --phase train --jobs 8
  python experimentos.py --config configs/experimento_estadistico.yaml --phase baselines --jobs 8
  python experimentos.py --config configs/experimento_estadistico.yaml --phase analyze
"""

import argparse
import glob
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from collections import deque

import pandas as pd
import yaml


# --------------------------------------------------------------------- #
# Configuración
# --------------------------------------------------------------------- #

def _runner():
    """Importa Runner solo cuando hace falta (evita exigir SUMO_HOME al analizar)."""
    from scripts.runner import Runner
    return Runner


def load_settings(path: str) -> dict:
    with open(path, encoding='utf-8') as f:
        config = yaml.load(f, Loader=yaml.FullLoader)
    return config['Experiment']


def route_path(exp: dict, seed: int) -> str:
    name = exp.get('Route_pattern', 'ruta_seed_{seed}.rou.xml').format(seed=seed)
    return os.path.join(exp.get('Route_dir', 'interseccion/rutas'), name)


def method_name(architecture: str, reward: str) -> str:
    return f"{architecture}__{reward}"


def output_root(exp: dict) -> str:
    return exp.get('Output_root', 'output/experimentos')


def base_environment(exp: dict, seed: int, reward_fn: str,
                     w1: float, w2: float) -> dict:
    env = dict(exp.get('Environment', {}))
    env.update({
        'Gui': False,
        'Route_file': route_path(exp, seed),
        'Sumo_seed': seed,
        'Reward_fn': reward_fn,
        'w1': w1,
        'w2': w2,
    })
    return env


def make_config(exp: dict, mode: str, seed: int, reward_fn: str,
                w1: float, w2: float, output_csv: str,
                output_model: str, runs: int,
                agent_type: str = 'SARSA',
                model: str = None, extra: dict = None) -> dict:
    instance = {
        'Agent_type': agent_type,
        'Runs': runs,
        'Seed': seed,
        **exp['Hyperparameters'],
    }
    if model:
        instance['Model'] = model
    if extra:
        instance.update(extra)

    return {
        'Mode': mode,
        'Output_csv': output_csv,
        'Output_model': output_model,
        'Environment': base_environment(exp, seed, reward_fn, w1, w2),
        'Instances': {'run': instance},
    }


def find_csv(directory: str) -> str:
    files = sorted(glob.glob(os.path.join(directory, '*.csv')))
    if not files:
        raise FileNotFoundError(f"No se generó ningún CSV en {directory}")
    return files[-1]


def summarize_csv(path: str) -> dict:
    df = pd.read_csv(path)
    return {
        'mean_waiting_time': float(df['system_total_waiting_time'].mean()),
        'max_stopped': float(df['system_total_stopped'].max()),
        'mean_stopped': float(df['system_total_stopped'].mean()),
        'mean_waiting_time_per_vehicle': float(
            df['system_mean_waiting_time'].mean()
        ),
        'mean_speed': float(df['system_mean_speed'].mean()),
        'n_steps': int(len(df)),
    }


# --------------------------------------------------------------------- #
# Filas de resultados (una por método/semilla/ruta)
# --------------------------------------------------------------------- #

def rows_dir(exp: dict) -> str:
    return os.path.join(output_root(exp), '_rows')


def row_path(exp: dict, method: str, train_seed: int, test_seed: int) -> str:
    return os.path.join(
        rows_dir(exp), f"{method}__t{train_seed}__r{test_seed}.json"
    )


def write_row(exp: dict, row: dict) -> None:
    path = row_path(exp, row['method'], row['train_seed'], row['test_seed'])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(row, f, ensure_ascii=False, indent=2)


def load_rows(exp: dict) -> list:
    rows = []
    for path in sorted(glob.glob(os.path.join(rows_dir(exp), '*.json'))):
        try:
            with open(path, encoding='utf-8') as f:
                rows.append(json.load(f))
        except (json.JSONDecodeError, OSError) as exc:
            print(f"[warn] fila ilegible {path}: {exc}")
    return rows


def done_keys(exp: dict) -> set:
    keys = {(r['method'], r['train_seed'], r['test_seed'])
            for r in load_rows(exp)}
    legacy = os.path.join(output_root(exp), 'resultados.csv')
    if os.path.exists(legacy):
        df = pd.read_csv(legacy)
        if {'method', 'train_seed', 'test_seed'} <= set(df.columns):
            keys |= set(zip(df['method'], df['train_seed'], df['test_seed']))
    return keys


def collect_rows(exp: dict) -> None:
    """Consolida las filas JSON en `resultados.csv` (sin escrituras concurrentes)."""
    rows = load_rows(exp)
    if not rows:
        return
    df = pd.DataFrame(rows)
    df = df.drop_duplicates(
        subset=['method', 'train_seed', 'test_seed'], keep='last'
    )
    sort_cols = [c for c in ('control', 'method', 'train_seed', 'test_seed')
                 if c in df.columns]
    df = df.sort_values(sort_cols, kind='stable')
    path = os.path.join(output_root(exp), 'resultados.csv')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"[results] {len(df)} filas -> {path}")


# --------------------------------------------------------------------- #
# Tareas
# --------------------------------------------------------------------- #

def describe_task(task: dict) -> str:
    if task['kind'] == 'train':
        return (f"train {task['method']} seed={task['train_seed']} "
                f"({task.get('runs', 1)} ep.)")
    return (f"{task['kind']} {task['method']} "
            f"train={task['train_seed']} ruta={task['test_seed']}")


def task_key(task: dict) -> tuple:
    return (task['method'], task['train_seed'], task['test_seed'])


def config_from_task(exp: dict, task: dict) -> dict:
    seed = task['train_seed'] if task['kind'] == 'train' else task['test_seed']
    return make_config(
        exp,
        mode=task['mode'],
        seed=seed,
        reward_fn=task['reward_fn'],
        w1=task['w1'],
        w2=task['w2'],
        output_csv=task['output_csv'],
        output_model=task['output_model'],
        runs=task.get('runs', 1),
        agent_type=task.get('agent_type', 'SARSA'),
        model=task.get('model'),
        extra=task.get('extra'),
    )


def run_task(exp: dict, task: dict) -> None:
    Runner = _runner()
    cfg = config_from_task(exp, task)

    if task['kind'] == 'train':
        Runner(cfg, learn=True).run()
        return

    paths = Runner(cfg, learn=False).run()
    csv_path = find_csv(next(iter(paths.values())))
    row = {
        'method': task['method'],
        'architecture': task['architecture'],
        'reward': task['reward'],
        'train_seed': task['train_seed'],
        'test_seed': task['test_seed'],
        'control': task['control'],
        'optional': bool(task.get('optional', False)),
        **summarize_csv(csv_path),
    }
    write_row(exp, row)


def build_train_tasks(exp: dict, force: bool) -> list:
    root = output_root(exp)
    episodes = int(exp.get('Train_episodes', 10))
    tasks = []
    for arch_name, arch in exp['Architectures'].items():
        for reward_name, reward in exp['Rewards'].items():
            method = method_name(arch_name, reward_name)
            for seed in exp['Train_seeds']:
                model_dir = os.path.join(root, method, 'models', f'seed_{seed}')
                model_path = os.path.join(model_dir, 'run.pkl')
                if os.path.exists(model_path) and not force:
                    print(f"[skip train] {method} seed={seed}")
                    continue
                tasks.append({
                    'kind': 'train',
                    'method': method,
                    'architecture': arch_name,
                    'reward': reward_name,
                    'control': 'rl',
                    'train_seed': seed,
                    'test_seed': -1,
                    'mode': arch['Mode'],
                    'reward_fn': reward['Reward_fn'],
                    'w1': float(arch.get('w1', reward.get('w1', 0.0))),
                    'w2': float(arch.get('w2', reward.get('w2', 1.0))),
                    'runs': episodes,
                    'output_csv': os.path.join(
                        root, method, 'train', f'seed_{seed}'
                    ),
                    'output_model': model_dir,
                })
    return tasks


def build_test_tasks(exp: dict, force: bool) -> list:
    root = output_root(exp)
    done = done_keys(exp)
    tasks = []
    for arch_name, arch in exp['Architectures'].items():
        for reward_name, reward in exp['Rewards'].items():
            method = method_name(arch_name, reward_name)
            for train_seed in exp['Train_seeds']:
                model_path = os.path.join(
                    root, method, 'models', f'seed_{train_seed}', 'run.pkl'
                )
                if not os.path.exists(model_path):
                    print(f"[skip test] falta modelo {model_path}")
                    continue
                for test_seed in exp['Test_seeds']:
                    key = (method, train_seed, test_seed)
                    if key in done and not force:
                        continue
                    tasks.append({
                        'kind': 'test',
                        'method': method,
                        'architecture': arch_name,
                        'reward': reward_name,
                        'control': 'rl',
                        'train_seed': train_seed,
                        'test_seed': test_seed,
                        'mode': arch['Mode'],
                        'reward_fn': reward['Reward_fn'],
                        'w1': float(arch.get('w1', reward.get('w1', 0.0))),
                        'w2': float(arch.get('w2', reward.get('w2', 1.0))),
                        'model': model_path,
                        'output_csv': os.path.join(
                            root, method, 'test',
                            f'model_{train_seed}__route_{test_seed}',
                        ),
                        'output_model': os.path.join(root, method, 'test_models'),
                    })
    return tasks


def build_baseline_tasks(exp: dict, force: bool) -> list:
    """4 ciclos fijos + Max-Pressure, todos sobre las mismas rutas de prueba."""
    root = output_root(exp)
    done = done_keys(exp)
    fixed_cfg = exp.get('Fixed_cycle', {})
    yellow = int(fixed_cfg.get('Yellow_time', 3))
    greens = fixed_cfg.get('Green_durations', [10, 20, 30, 40])
    max_pressure = exp.get('Max_pressure', {})
    include_mp = bool(max_pressure.get('include_in_report', False))

    tasks = []
    for green in greens:
        method = f"baseline__fixed_g{green}"
        for test_seed in exp['Test_seeds']:
            key = (method, -1, test_seed)
            if key in done and not force:
                continue
            tasks.append({
                'kind': 'baseline',
                'method': method,
                'architecture': 'baseline',
                'reward': 'fixed',
                'control': f'fixed_g{green}',
                'train_seed': -1,
                'test_seed': test_seed,
                'mode': 'multi',
                'reward_fn': 'diff-waiting-time',
                'w1': 0.0,
                'w2': 1.0,
                'agent_type': 'FIXED_CYCLE',
                'extra': {'Cycle_green': int(green), 'Yellow_time': yellow},
                'optional': False,
                'output_csv': os.path.join(
                    root, method, 'test', f'route_{test_seed}'
                ),
                'output_model': os.path.join(root, method, 'models'),
            })

    method = 'baseline__max_pressure'
    for test_seed in exp['Test_seeds']:
        key = (method, -1, test_seed)
        if key in done and not force:
            continue
        tasks.append({
            'kind': 'baseline',
            'method': method,
            'architecture': 'baseline',
            'reward': 'max_pressure',
            'control': 'max_pressure',
            'train_seed': -1,
            'test_seed': test_seed,
            'mode': 'multi',
            'reward_fn': 'diff-waiting-time',
            'w1': 0.0,
            'w2': 1.0,
            'agent_type': 'MAX_PRESSURE',
            'optional': not include_mp,
            'output_csv': os.path.join(
                root, method, 'test', f'route_{test_seed}'
            ),
            'output_model': os.path.join(root, method, 'models'),
        })
    return tasks


# --------------------------------------------------------------------- #
# Ejecución en paralelo (procesos independientes)
# --------------------------------------------------------------------- #

def run_tasks(exp: dict, phase: str, tasks: list, jobs: int,
              child_args: list) -> None:
    if not tasks:
        print(f"[{phase}] nada pendiente")
        return

    if jobs <= 1:
        for i, task in enumerate(tasks, 1):
            print(f"[{i}/{len(tasks)}] {describe_task(task)}", flush=True)
            run_task(exp, task)
        return

    tasks_dir = os.path.join(output_root(exp), '_tasks')
    logs_dir = os.path.join(output_root(exp), '_logs')
    os.makedirs(tasks_dir, exist_ok=True)
    os.makedirs(logs_dir, exist_ok=True)
    tasks_file = os.path.join(tasks_dir, f'{phase}.jsonl')

    with open(tasks_file, 'w', encoding='utf-8') as f:
        for task in tasks:
            f.write(json.dumps(task, ensure_ascii=False) + '\n')

    env = os.environ.copy()
    for var in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS',
                'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
        env[var] = '1'
    env['PYTHONIOENCODING'] = 'utf-8'

    base = [sys.executable, os.path.abspath(__file__)]
    base += [a for a in child_args]
    base += ['--phase', phase, '--tasks-file', tasks_file]

    total = len(tasks)
    pending = deque(range(total))
    running = {}
    done = 0
    failed = []

    try:
        while pending or running:
            while pending and len(running) < jobs:
                idx = pending.popleft()
                log_path = os.path.join(logs_dir, f'{phase}_{idx:04d}.log')
                log = open(log_path, 'w', encoding='utf-8')
                proc = subprocess.Popen(
                    base + ['--task-index', str(idx)],
                    stdout=log, stderr=subprocess.STDOUT, env=env,
                )
                running[proc] = (idx, time.time(), log, log_path)

            time.sleep(0.5)

            for proc in list(running):
                code = proc.poll()
                if code is None:
                    continue
                idx, start, log, log_path = running.pop(proc)
                log.close()
                done += 1
                elapsed = time.time() - start
                if code == 0:
                    print(f"[{done}/{total}] ok ({elapsed:.0f}s) "
                          f"{describe_task(tasks[idx])}", flush=True)
                else:
                    failed.append(idx)
                    print(f"[{done}/{total}] ERROR {code} ({elapsed:.0f}s) "
                          f"{describe_task(tasks[idx])} -> {log_path}",
                          flush=True)
    except KeyboardInterrupt:
        print("\n[cancelado] terminando procesos hijos...")
        for proc in running:
            proc.terminate()
        raise
    finally:
        for proc, (_, _, log, _) in running.items():
            try:
                log.close()
            except OSError:
                pass

    if failed:
        print(f"[{phase}] {len(failed)} tareas fallaron. Revisa los logs en "
              f"{logs_dir} y vuelve a lanzar la fase (se reanuda).")
        sys.exit(1)


# --------------------------------------------------------------------- #
# Manifest
# --------------------------------------------------------------------- #

def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _sumo_version() -> str:
    home = os.environ.get('SUMO_HOME')
    exe = os.path.join(home, 'bin', 'sumo.exe') if home else 'sumo'
    try:
        out = subprocess.run([exe, '--version'], capture_output=True,
                             text=True, timeout=30)
        text = (out.stdout or out.stderr).strip().splitlines()
        return text[0] if text else 'desconocida'
    except Exception as exc:  # noqa: BLE001
        return f'desconocida ({exc})'


def _sumo_rl_version() -> str:
    try:
        from importlib.metadata import version
        return version('sumo-rl')
    except Exception:  # noqa: BLE001
        return 'desconocida'


def write_manifest(exp: dict, config_path: str, jobs: int,
                   force: bool = False) -> None:
    root = output_root(exp)
    path = os.path.join(root, 'manifest.yaml')
    os.makedirs(root, exist_ok=True)
    if os.path.exists(path) and not force:
        print(f"[manifest] {path} (conservado; usa --force para regenerarlo)")
        return

    methods = {}
    for arch_name, arch in exp['Architectures'].items():
        for reward_name, reward in exp['Rewards'].items():
            reward_fn = reward['Reward_fn']
            entry = {
                'mode': arch['Mode'],
                'reward_fn': reward_fn,
                'weights_applied': reward_fn == 'combined_reward_weighted',
            }
            if entry['weights_applied']:
                entry['w1'] = float(arch.get('w1', reward.get('w1', 0.0)))
                entry['w2'] = float(arch.get('w2', reward.get('w2', 1.0)))
            methods[method_name(arch_name, reward_name)] = entry

    routes = {}
    for seed in exp['Test_seeds']:
        route_file = route_path(exp, seed)
        routes[os.path.basename(route_file)] = (
            _sha256(route_file) if os.path.exists(route_file) else 'FALTA'
        )

    fixed = exp.get('Fixed_cycle', {})
    manifest = {
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'config': {
            'path': os.path.abspath(config_path),
            'sha256': _sha256(config_path),
        },
        'software': {
            'python': platform.python_version(),
            'platform': platform.platform(),
            'sumo': _sumo_version(),
            'sumo_rl': _sumo_rl_version(),
            'sumo_home': os.environ.get('SUMO_HOME', ''),
        },
        'design': {
            'train_seeds': list(exp['Train_seeds']),
            'test_seeds': list(exp['Test_seeds']),
            'train_episodes': int(exp.get('Train_episodes', 10)),
            'num_seconds': exp['Environment'].get('Num_seconds'),
            'delta_time': exp['Environment'].get('Delta_time'),
            'yellow_time': exp['Environment'].get('Yellow_time'),
            'min_green': exp['Environment'].get('Min_green'),
            'max_green': exp['Environment'].get('Max_green'),
            'max_green_enforced_by_agent': True,
            'max_green_note': (
                'sumo-rl 1.4.5 guarda max_green pero no lo aplica. El límite '
                'se impone en SarsaAgent._apply_max_green y en '
                'MaxPressureAgent._select_phase: se mide el verde transcurrido '
                '(time_since_last_phase_change - Yellow_time) y al alcanzar '
                'Max_green se pasa a la fase verde siguiente en orden cíclico. '
                'La acción forzada es la que se envía al entorno y con la que '
                'aprende el agente.'
            ),
        },
        'methods': methods,
        'methods_note': (
            'w1/w2 solo intervienen en combined_reward_weighted; las '
            'recompensas nativas de sumo-rl (pressure, diff-waiting-time) '
            'no los leen, aunque el YAML los declare por arquitectura'
        ),
        'baselines': {
            'green_durations': list(fixed.get('Green_durations', [])),
            'yellow_time': int(fixed.get('Yellow_time', 3)),
            'max_pressure': {
                'executed': True,
                'include_in_report': bool(
                    exp.get('Max_pressure', {}).get('include_in_report', False)
                ),
            },
        },
        'routes': routes,
        'jobs': jobs,
    }

    with open(path, 'w', encoding='utf-8') as f:
        yaml.safe_dump(manifest, f, sort_keys=False, allow_unicode=True)
    print(f"[manifest] {path}")


# --------------------------------------------------------------------- #
# Fases
# --------------------------------------------------------------------- #

def phase_routes(exp: dict, force: bool) -> None:
    cmd = [sys.executable, 'scripts/generate_routes.py']
    if force:
        cmd.append('--force')
    subprocess.run(cmd, check=True)

    missing = [s for s in exp['Test_seeds']
               if not os.path.exists(route_path(exp, s))]
    if missing:
        raise FileNotFoundError(f"Faltan rutas para las semillas {missing}")
    print(f"[routes] {len(exp['Test_seeds'])} rutas disponibles")


def phase_analyze(exp: dict) -> None:
    subprocess.run(
        [sys.executable, 'scripts/analisis_estadistico.py',
         '--input', os.path.join(output_root(exp), 'resultados.csv'),
         '--output-dir', os.path.join(output_root(exp), 'estadisticas')],
        check=True,
    )


PHASE_TASKS = {
    'train': build_train_tasks,
    'test': build_test_tasks,
    'baselines': build_baseline_tasks,
}


# --------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------- #

def prepare_experiment(args) -> dict:
    exp = load_settings(args.config)
    if args.num_seconds is not None:
        exp['Environment']['Num_seconds'] = args.num_seconds
    if args.episodes is not None:
        exp['Train_episodes'] = args.episodes
    if args.output_root is not None:
        exp['Output_root'] = args.output_root
    if args.train_seeds:
        exp['Train_seeds'] = [int(s) for s in args.train_seeds.split(',')]
    if args.test_seeds:
        exp['Test_seeds'] = [int(s) for s in args.test_seeds.split(',')]

    if args.arch:
        keep = {a.strip() for a in args.arch.split(',') if a.strip()}
        unknown = keep - set(exp['Architectures'])
        if unknown:
            raise ValueError(f"Arquitecturas desconocidas: {sorted(unknown)}")
        exp['Architectures'] = {
            k: v for k, v in exp['Architectures'].items() if k in keep
        }
    if args.reward:
        keep = {r.strip() for r in args.reward.split(',') if r.strip()}
        unknown = keep - set(exp['Rewards'])
        if unknown:
            raise ValueError(f"Recompensas desconocidas: {sorted(unknown)}")
        exp['Rewards'] = {k: v for k, v in exp['Rewards'].items() if k in keep}
    return exp


def main() -> None:
    parser = argparse.ArgumentParser(description="Experimentos del artículo")
    parser.add_argument('--config', default='configs/experimento_estadistico.yaml')
    parser.add_argument(
        '--phase',
        choices=['routes', 'train', 'test', 'baselines', 'analyze', 'all'],
        default='all',
    )
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--jobs', type=int, default=1,
                        help='Procesos simultáneos (1 = secuencial)')
    parser.add_argument(
        '--num-seconds', type=int, default=None,
        help='Sobrescribe Environment.Num_seconds (útil para pruebas cortas)',
    )
    parser.add_argument(
        '--episodes', type=int, default=None,
        help='Sobrescribe Train_episodes (útil para pruebas cortas)',
    )
    parser.add_argument(
        '--output-root', default=None,
        help='Sobrescribe Experiment.Output_root',
    )
    parser.add_argument(
        '--arch', default=None,
        help='Lista separada por comas de arquitecturas a ejecutar '
             '(p. ej. "multi" o "multi,single")',
    )
    parser.add_argument(
        '--reward', default=None,
        help='Lista separada por comas de recompensas a ejecutar '
             '(p. ej. "combined" o "pressure,diff_waiting")',
    )
    parser.add_argument('--train-seeds', default=None,
                        help='Semillas de entrenamiento separadas por comas')
    parser.add_argument('--test-seeds', default=None,
                        help='Semillas de prueba separadas por comas')
    # Internos: los usa el planificador para lanzar una sola tarea por proceso.
    parser.add_argument('--tasks-file', default=None, help=argparse.SUPPRESS)
    parser.add_argument('--task-index', type=int, default=None,
                        help=argparse.SUPPRESS)
    args = parser.parse_args()

    exp = prepare_experiment(args)

    # --- Hijo: ejecuta una única tarea y termina. ---------------------- #
    if args.task_index is not None:
        if not args.tasks_file:
            raise SystemExit('--task-index requiere --tasks-file')
        with open(args.tasks_file, encoding='utf-8') as f:
            tasks = [json.loads(line) for line in f if line.strip()]
        run_task(exp, tasks[args.task_index])
        return

    # --- Padre --------------------------------------------------------- #
    if args.jobs > 1:
        for var in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS',
                    'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
            os.environ.setdefault(var, '1')

    phases = ['routes', 'train', 'test', 'baselines', 'analyze'] \
        if args.phase == 'all' else [args.phase]

    write_manifest(exp, args.config, args.jobs, force=args.force)

    for phase in phases:
        print(f"\n{'=' * 60}\nFASE: {phase}\n{'=' * 60}", flush=True)
        if phase == 'routes':
            phase_routes(exp, args.force)
            continue
        if phase == 'analyze':
            phase_analyze(exp)
            continue

        tasks = PHASE_TASKS[phase](exp, args.force)
        run_tasks(exp, phase, tasks, args.jobs, sys.argv[1:])
        if phase in ('test', 'baselines'):
            collect_rows(exp)


if __name__ == '__main__':
    main()
