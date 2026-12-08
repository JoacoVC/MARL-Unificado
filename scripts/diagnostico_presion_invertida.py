"""Prueba de humo: recompensa de presión invertida (r = +P = N_ent - N_sal).

Entrena un modelo corto, evalúa en tres rutas y describe el comportamiento
(fases, verde máximo, cola). Escribe todo en `output/_diag_presion_invertida/`;
no toca `output/experimentos/`.

Uso:  python scripts/diagnostico_presion_invertida.py <mode> [episodios]
      mode = multi | single
"""
import glob
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

from experimentos import make_config  # noqa: E402
from scripts.agents import green_elapsed  # noqa: E402
from scripts.runner import Runner  # noqa: E402

OUT = os.path.join(ROOT, 'output', '_diag_presion_invertida')
ROUTES = [42, 47, 50]


def pressure_inverted(ts):
    """+P = N_ent - N_sal. sumo-rl devuelve N_sal - N_ent, de ahí el signo."""
    return float(-ts.get_pressure())


def load_exp():
    with open(os.path.join(ROOT, 'configs', 'experimento_estadistico.yaml'),
              encoding='utf-8') as f:
        exp = yaml.safe_load(f)['Experiment']
    exp['Environment']['Num_seconds'] = int(
        os.environ.get('DIAG_SECONDS', 7200))
    return exp


def summarize(path):
    d = pd.read_csv(path)
    vehicles = d['system_total_waiting_time'] / d[
        'system_mean_waiting_time'].replace(0, np.nan)
    return {
        'total': d['system_total_waiting_time'].mean(),
        'por_vehiculo': d['system_mean_waiting_time'].mean(),
        'vehiculos': vehicles.mean(),
        'detenidos': d['system_total_stopped'].mean(),
        'velocidad': d['system_mean_speed'].mean(),
    }


def train(exp, mode, episodes):
    root = os.path.join(OUT, mode)
    cfg = make_config(
        exp, mode=mode, seed=42, reward_fn=pressure_inverted, w1=0.0, w2=0.0,
        output_csv=os.path.join(root, 'train'),
        output_model=os.path.join(root, 'models'),
        runs=episodes,
    )
    Runner(cfg, learn=True).run()

    print(f'\n=== Entrenamiento {mode} ({episodes} episodios, r = +P) ===')
    files = glob.glob(os.path.join(root, 'train', 'run', '*.csv'))
    files.sort(key=lambda p: int(p.rsplit('ep', 1)[1].split('.')[0]))
    for path in files:
        s = summarize(path)
        print(f"  {os.path.basename(path)}: total={s['total']:9.0f}  "
              f"por_vehiculo={s['por_vehiculo']:7.0f}  "
              f"detenidos={s['detenidos']:6.1f}  velocidad={s['velocidad']:4.2f}")
    return os.path.join(root, 'models', 'run.pkl')


def evaluate(exp, mode, model):
    print(f'\n=== Evaluación {mode} (rutas {ROUTES}) ===')
    for route in ROUTES:
        cfg = make_config(
            exp, mode=mode, seed=route, reward_fn=pressure_inverted,
            w1=0.0, w2=0.0,
            output_csv=os.path.join(OUT, mode, 'eval', f'route_{route}'),
            output_model=os.path.join(OUT, mode, 'eval_models'),
            runs=1, model=model,
        )
        Runner(cfg, learn=False).run()
        path = glob.glob(os.path.join(
            OUT, mode, 'eval', f'route_{route}', 'run', '*.csv'))[0]
        s = summarize(path)
        print(f"  ruta {route}: total={s['total']:9.0f}  "
              f"por_vehiculo={s['por_vehiculo']:7.0f}  "
              f"vehiculos={s['vehiculos']:5.1f}  "
              f"detenidos={s['detenidos']:6.1f}  velocidad={s['velocidad']:4.2f}")


def behaviour(exp, mode, model, seconds=1200):
    """Reparto del tiempo de verde y verdes máximos con el modelo entrenado."""
    cfg = make_config(
        exp, mode=mode, seed=42, reward_fn=pressure_inverted, w1=0.0, w2=0.0,
        output_csv=os.path.join(OUT, mode, 'behaviour'),
        output_model=os.path.join(OUT, mode, 'behaviour_models'),
        runs=1, model=model,
    )
    cfg['Environment']['Num_seconds'] = seconds
    runner = Runner(cfg, learn=False)
    agent = runner.agents[0]
    agent._init_spaces()
    env = agent.env
    obs = env.reset()
    agent.last_obs = {}
    agent._update_last_obs(obs)
    agent._ensure_last_obs()

    ts_ids = list(agent.ts_ids)
    phases = {ts: [] for ts in ts_ids}
    greens = {ts: [] for ts in ts_ids}
    halting = {ts: [] for ts in ts_ids}
    actions = {ts: Counter() for ts in ts_ids}

    done = False
    state = agent._joint_state() if mode == 'single' else None
    while not done:
        if mode == 'single':
            acts = agent._decode_action(agent.agent.act(state))
        else:
            ext = agent._extended_observations()
            acts = {ts: agent.internal_agents[ts].act(ext[ts]) for ts in ts_ids}
        acts = agent._apply_max_green(acts)
        for ts in ts_ids:
            actions[ts][int(acts[ts])] += 1
        nxt, _, dones, _ = env.step(acts)
        agent._update_last_obs(nxt)
        agent._ensure_last_obs()
        if mode == 'single':
            state = agent._joint_state()
        done = dones['__all__']
        for ts in ts_ids:
            sig = env.traffic_signals[ts]
            phases[ts].append(sig.green_phase)
            greens[ts].append(green_elapsed(sig))
            halting[ts].append(sum(
                sig.sumo.lane.getLastStepHaltingNumber(lane)
                for lane in sig.lanes))

    print(f'\n=== Comportamiento {mode} ({seconds} s) ===')
    print(f'  rotaciones forzadas por Max_green: {agent.max_green_overrides}')
    for ts in ts_ids:
        seq = phases[ts]
        share = {p: 100.0 * seq.count(p) / len(seq) for p in sorted(set(seq))}
        changes = sum(1 for a, b in zip(seq, seq[1:]) if a != b)
        print(f'  {ts}: cambios={changes}, verde máx={max(greens[ts]):.0f} s, '
              f'reparto=' + ', '.join(f'f{p}={v:.0f}%' for p, v in share.items()))
        print(f'      acciones={dict(actions[ts])}, '
              f'detenidos medio={np.mean(halting[ts]):.1f}')
    env.close()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'multi'
    episodes = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    os.makedirs(os.path.join(OUT, mode), exist_ok=True)
    exp = load_exp()
    model = train(exp, mode, episodes)
    evaluate(exp, mode, model)
    behaviour(exp, mode, model)


if __name__ == '__main__':
    main()
