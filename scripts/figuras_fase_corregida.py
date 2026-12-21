"""Figuras del manuscrito para la fase corregida del vector de fase.

Lee:
  output/experimentos_fase_corregida/resultados_consolidados.csv
  output/experimentos_fase_corregida/<multi>/train/seed_*/run/*.csv
  output/experimentos/<single>/train/seed_*/run/*.csv

Escribe las figuras del manuscrito en:
  DOCUMENTO/resultados/figuras_fase_corregida/

Uso:
  python scripts/figuras_fase_corregida.py
"""
from __future__ import annotations

import glob
import os
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATA_NEW = ROOT / 'output' / 'experimentos_fase_corregida'
DATA_OLD = ROOT / 'output' / 'experimentos'
OUT = ROOT / 'DOCUMENTO' / 'resultados' / 'figuras_fase_corregida'
OUT.mkdir(parents=True, exist_ok=True)

CONSOLIDADO = DATA_NEW / 'resultados_consolidados.csv'

LABEL = {
    'multi__diff_waiting': 'SARSA descentralizado · ΔW',
    'multi__combined': 'SARSA descentralizado · combinada',
    'multi__pressure': 'SARSA descentralizado · presión',
    'single__diff_waiting': 'SARSA centralizado · ΔW',
    'single__combined': 'SARSA centralizado · combinada',
    'single__pressure': 'SARSA centralizado · presión',
    'baseline__max_pressure': 'Max-Pressure',
    'baseline__fixed_g10': 'Ciclo fijo 10 s',
    'baseline__fixed_g20': 'Ciclo fijo 20 s',
    'baseline__fixed_g30': 'Ciclo fijo 30 s',
    'baseline__fixed_g40': 'Ciclo fijo 40 s',
}

COLOR = {
    'multi__diff_waiting': '#1f4e79',
    'multi__combined': '#2e75b6',
    'multi__pressure': '#8faadc',
    'single__diff_waiting': '#385723',
    'single__combined': '#548235',
    'single__pressure': '#a9d08e',
    'baseline__max_pressure': '#c55a11',
    'baseline__fixed_g10': '#a6a6a6',
    'baseline__fixed_g20': '#bfbfbf',
    'baseline__fixed_g30': '#7f7f7f',
    'baseline__fixed_g40': '#595959',
}

REWARD_LABEL = {
    'diff_waiting': 'ΔW',
    'combined': 'combinada',
    'pressure': 'presión',
}

METRIC_TITLE = {
    'mean_waiting_time': ('Espera total del sistema', 'veh·s'),
    'max_stopped': ('Máximo de vehículos\ndetenidos', 'veh'),
    'mean_waiting_time_per_vehicle': ('Espera media por vehículo', 's'),
}

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 12,
    'axes.titlesize': 12,
    'axes.labelsize': 11,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 10,
    'axes.spines.top': False,
    'axes.spines.right': False,
})


def _log_formatter() -> FuncFormatter:
    def fmt(value, _pos):
        if value >= 1_000_000:
            return f'{value / 1_000_000:g}×10⁶'
        if value >= 1000:
            return f'{value:,.0f}'.replace(',', '.')
        return f'{value:g}'
    return FuncFormatter(fmt)


def _style_x(ax: plt.Axes, metric: str, log: bool) -> None:
    base, unit = METRIC_TITLE[metric]
    scale = ', escala logarítmica' if log else ''
    ax.set_xlabel(f'{base}\n({unit}{scale})')
    if log:
        ax.set_xscale('log')
        ax.xaxis.set_major_locator(LogLocator(base=10, numticks=6))
        ax.xaxis.set_major_formatter(_log_formatter())
        ax.xaxis.set_minor_formatter(NullFormatter())
    else:
        hi = ax.get_xlim()[1]
        if hi < 30:
            ax.xaxis.set_major_formatter(
                FuncFormatter(lambda v, _p: f'{v:.1f}'.replace('.', ',')))
        else:
            ax.xaxis.set_major_formatter(
                FuncFormatter(lambda v, _p: f'{v:,.0f}'.replace(',', '.')))


def training_curve(arch: str) -> pd.DataFrame:
    base = DATA_NEW if arch == 'multi' else DATA_OLD
    rows = []
    for reward in ('diff_waiting', 'combined', 'pressure'):
        method = f'{arch}__{reward}'
        for seed in range(42, 47):
            files = sorted(glob.glob(os.path.join(
                base, method, 'train', f'seed_{seed}', 'run', '*.csv')))
            for path in files:
                episode = int(os.path.basename(path).split('_ep')[1].split('.')[0])
                df = pd.read_csv(path)
                rows.append({
                    'reward': reward,
                    'seed': seed,
                    'episode': episode,
                    'mean_waiting_time': float(df['system_total_waiting_time'].mean()),
                })
    return pd.DataFrame(rows)


def plot_training(arch: str, path: Path) -> None:
    df = training_curve(arch)
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    for reward in ('diff_waiting', 'combined', 'pressure'):
        sub = df[df['reward'] == reward]
        group = sub.groupby('episode')['mean_waiting_time']
        mean = group.mean()
        sd = group.std(ddof=1)
        n = group.count()
        half = stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n)
        x = mean.index.to_numpy()
        color = COLOR[f'{arch}__{reward}']
        linestyle = '--' if reward == 'combined' else '-'
        ax.plot(x, mean.to_numpy(), marker='o', markersize=4, linewidth=1.8,
                linestyle=linestyle, color=color, label=REWARD_LABEL[reward])
        ax.fill_between(x, (mean - half).to_numpy(), (mean + half).to_numpy(),
                        color=color, alpha=0.16, linewidth=0)
    ax.set_yscale('log')
    ax.yaxis.set_major_formatter(_log_formatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel('Episodio de entrenamiento')
    ax.set_ylabel('Espera total del sistema (veh·s, escala log)')
    ax.set_xticks(range(10))
    ax.grid(axis='y', alpha=0.3)
    ax.legend(title='Recompensa', loc='best', frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def _boxplot_panel(ax: plt.Axes, df: pd.DataFrame, methods: list[str],
                   metric: str, log: bool, show_labels: bool = True) -> None:
    values = [df[df['method'] == m][metric].dropna().to_numpy() for m in methods]
    positions = np.arange(len(methods))[::-1]
    bp = ax.boxplot(
        values, vert=False, positions=positions, widths=0.58,
        patch_artist=True, showfliers=True,
        medianprops={'color': 'black', 'linewidth': 1.5},
        whiskerprops={'color': '#444444', 'linewidth': 1.1},
        capprops={'color': '#444444', 'linewidth': 1.1},
        flierprops={'marker': 'o', 'markersize': 3.2,
                    'markerfacecolor': 'none', 'markeredgecolor': '#555555',
                    'alpha': 0.8},
    )
    for patch, method in zip(bp['boxes'], methods):
        patch.set_facecolor(COLOR[method])
        patch.set_alpha(0.82)
        patch.set_edgecolor('#333333')
        patch.set_linewidth(0.9)
    ax.set_yticks(positions)
    if show_labels:
        ax.set_yticklabels([LABEL[m] for m in methods])
    else:
        ax.set_yticklabels([])
    ax.set_ylim(-0.6, len(methods) - 0.4)
    _style_x(ax, metric, log)
    ax.grid(axis='x', alpha=0.3)
    if log:
        lo = min(a.min() for a in values)
        hi = max(a.max() for a in values)
        ax.set_xlim(lo * 0.85, hi * 1.15)
    else:
        lo = min(a.min() for a in values)
        hi = max(a.max() for a in values)
        pad = (hi - lo) * 0.12 if hi > lo else 1
        ax.set_xlim(lo - pad, hi + pad)


def plot_arch_test(df: pd.DataFrame, arch: str, path: Path) -> None:
    if arch == 'single':
        methods = ['single__diff_waiting', 'single__combined',
                   'baseline__max_pressure', 'single__pressure']
    else:
        methods = ['multi__diff_waiting', 'multi__combined',
                   'baseline__max_pressure', 'multi__pressure']
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.5),
                             gridspec_kw={'width_ratios': [1.3, 1.0]})
    _boxplot_panel(axes[0], df, methods, 'mean_waiting_time', log=True)
    _boxplot_panel(axes[1], df, methods, 'max_stopped', log=False,
                   show_labels=False)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(path, dpi=220)
    plt.close(fig)


def plot_comparison(df: pd.DataFrame, reward: str, path: Path) -> None:
    methods = [f'multi__{reward}', f'single__{reward}',
               'baseline__max_pressure']
    metrics = ['mean_waiting_time', 'max_stopped',
               'mean_waiting_time_per_vehicle']
    high_pressure = reward == 'pressure'
    log_flags = [high_pressure, False, high_pressure]
    fig, axes = plt.subplots(1, 3, figsize=(8.8, 3.5),
                             gridspec_kw={'width_ratios': [1.25, 0.95, 1.15]})
    for idx, (ax, metric, log) in enumerate(zip(axes, metrics, log_flags)):
        _boxplot_panel(ax, df, methods, metric, log=log,
                       show_labels=(idx == 0))
    fig.tight_layout(w_pad=1.8)
    fig.savefig(path, dpi=220)
    plt.close(fig)


def main() -> None:
    df = pd.read_csv(CONSOLIDADO)
    plot_training('single', OUT / 'fig_manuscrito_entrenamiento_centralizado.png')
    plot_training('multi', OUT / 'fig_manuscrito_entrenamiento_descentralizado.png')
    plot_arch_test(df, 'single', OUT / 'fig_manuscrito_pruebas_centralizado.png')
    plot_arch_test(df, 'multi', OUT / 'fig_manuscrito_pruebas_descentralizado.png')
    for reward in ('combined', 'diff_waiting', 'pressure'):
        plot_comparison(
            df, reward,
            OUT / f'fig_manuscrito_comparacion_{reward}.png',
        )
    print('Figuras del manuscrito en:', OUT)


if __name__ == '__main__':
    main()
