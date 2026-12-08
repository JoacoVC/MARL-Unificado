"""Genera las tablas y figuras definitivas del artículo.

Lee `output/experimentos/resultados.csv` y
`output/experimentos/estadisticas/descriptivos.csv` y escribe en
`DOCUMENTO/resultados/`:

  tabla_principal.md / .csv     espera, detenidos y velocidad por método
  tabla_generalizacion.md       rutas vistas vs no vistas
  tabla_comparaciones.md        contrastes con los tres p-valores
  nota_presion.md               texto de la limitación de la recompensa de presión
  fig_espera_paneles.png        espera por método, separada por escala
  fig_espera_log.png            todos los métodos en escala logarítmica
  fig_arquitectura.png          multi vs single por recompensa
  fig_generalizacion.png        rutas vistas vs no vistas
  fig_por_ruta.png              espera media por ruta
  fig_dispersion.png           dispersión por observación modelo-ruta
  fig_entrenamiento.png         evolución de la espera durante el entrenamiento

Uso:  python DOCUMENTO/resultados/preparar_resultados.py
"""
import glob
import os
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXP = os.path.join(ROOT, 'output', 'experimentos')
OUT = os.path.join(ROOT, 'DOCUMENTO', 'resultados')

PRIMARY = 'mean_waiting_time'
METRICS = {
    'mean_waiting_time': 'Espera media total (s)',
    'mean_stopped': 'Vehículos detenidos (media)',
    'mean_speed': 'Velocidad media (m/s)',
}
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
RL = ['multi__diff_waiting', 'multi__combined', 'multi__pressure',
      'single__diff_waiting', 'single__combined', 'single__pressure']
CONTROLS = ['baseline__max_pressure', 'baseline__fixed_g10',
            'baseline__fixed_g20', 'baseline__fixed_g30',
            'baseline__fixed_g40']


# --------------------------------------------------------------------- #
# Formato español
# --------------------------------------------------------------------- #

def num(value: float, dec: int = 1) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return '—'
    text = f'{value:,.{dec}f}'
    return text.replace(',', '\u00a0').replace('.', ',').replace('\u00a0', '.')


def interval(low: float, high: float, dec: int = 1) -> str:
    return f'{num(low, dec)} – {num(high, dec)}'


def pval(value: float) -> str:
    """p-valor legible: 4 decimales si es grande, notación científica si no."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return '—'
    if value < 1e-10:
        return '< 1e-10'
    if value >= 0.001:
        return num(value, 4)
    text = f'{value:.1e}'
    mantissa, exponent = text.split('e')
    return f"{mantissa.replace('.', ',')}e{exponent}"


# --------------------------------------------------------------------- #
# Tablas
# --------------------------------------------------------------------- #

def build_principal(desc: pd.DataFrame) -> pd.DataFrame:
    base = desc[(desc['subset'] == 'todas') & (desc['metric'] == PRIMARY)]
    base = base.set_index('method')
    stopped = desc[(desc['subset'] == 'todas')
                   & (desc['metric'] == 'mean_stopped')].set_index('method')
    speed = desc[(desc['subset'] == 'todas')
                 & (desc['metric'] == 'mean_speed')].set_index('method')

    ref = base.loc['baseline__max_pressure', 'mean']
    rows = []
    for method in RL + CONTROLS:
        if method not in base.index:
            continue
        row = base.loc[method]
        rows.append({
            'Metodo': LABEL.get(method, method),
            'Familia': 'RL' if method in RL else 'Control',
            'n': int(row['n']),
            'Espera_media_s': row['mean'],
            'DE': row['std'],
            'IC95_bajo': row['ci95_low'],
            'IC95_alto': row['ci95_high'],
            'Detenidos': stopped.loc[method, 'mean'],
            'Velocidad_m_s': speed.loc[method, 'mean'],
            'vs_max_pressure_pct': (row['mean'] / ref - 1) * 100,
        })
    return pd.DataFrame(rows)


def write_principal(table: pd.DataFrame) -> None:
    lines = [
        'Tabla 1. Resultados del protocolo (10 rutas de prueba, 5 semillas de '
        'entrenamiento).',
        '',
        '| Método | n | Espera media (s) | DE | IC 95 % | Detenidos | Vel. (m/s) | vs Max-Pressure |',
        '|---|---:|---:|---:|---|---:|---:|---:|',
    ]
    for _, row in table.iterrows():
        lines.append(
            f"| {row['Metodo']} | {int(row['n'])} | {num(row['Espera_media_s'])} "
            f"| {num(row['DE'])} | {interval(row['IC95_bajo'], row['IC95_alto'])} "
            f"| {num(row['Detenidos'])} | {num(row['Velocidad_m_s'], 2)} "
            f"| {num(row['vs_max_pressure_pct'], 1)} % |"
        )
    lines += [
        '',
        'Notas. n = número de observaciones modelo-ruta (50 para RL: 5 semillas × '
        '10 rutas; 10 para los controles, que no dependen de semilla). DE = '
        'desviación estándar entre observaciones; IC 95 % calculado con t de '
        'Student. Detenidos y velocidad son medias temporales del sistema. '
        '«vs Max-Pressure» es la diferencia porcentual respecto de la espera '
        'media de Max-Pressure; los valores negativos indican menos espera. '
        'Los cuatro ciclos fijos se reportan por separado y no se elige un '
        'verde «óptimo» entre ellos.',
    ]
    with open(os.path.join(OUT, 'tabla_principal.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    table.to_csv(os.path.join(OUT, 'tabla_principal.csv'), index=False)


def build_generalizacion(desc: pd.DataFrame) -> pd.DataFrame:
    data = desc[(desc['metric'] == PRIMARY)
                & (desc['subset'].isin(['vistas', 'no_vistas']))]
    pivot = data.pivot(index='method', columns='subset', values='mean')
    lo = data.pivot(index='method', columns='subset', values='ci95_low')
    hi = data.pivot(index='method', columns='subset', values='ci95_high')
    rows = []
    for method in RL + ['baseline__max_pressure']:
        if method not in pivot.index:
            continue
        rows.append({
            'Metodo': LABEL.get(method, method),
            'vistas': pivot.loc[method, 'vistas'],
            'vistas_ic': interval(lo.loc[method, 'vistas'], hi.loc[method, 'vistas']),
            'no_vistas': pivot.loc[method, 'no_vistas'],
            'no_vistas_ic': interval(lo.loc[method, 'no_vistas'],
                                     hi.loc[method, 'no_vistas']),
            'delta_pct': (pivot.loc[method, 'no_vistas']
                          / pivot.loc[method, 'vistas'] - 1) * 100,
        })
    return pd.DataFrame(rows)


def write_generalizacion(table: pd.DataFrame) -> None:
    lines = [
        'Tabla 2. Desempeño en rutas vistas (42-46) y no vistas (47-51).',
        '',
        '| Método | Vistas (IC 95 %) | No vistas (IC 95 %) | Δ no vistas vs vistas |',
        '|---|---|---|---:|',
    ]
    for _, row in table.iterrows():
        lines.append(
            f"| {row['Metodo']} | {num(row['vistas'])} ({row['vistas_ic']}) "
            f"| {num(row['no_vistas'])} ({row['no_vistas_ic']}) "
            f"| {num(row['delta_pct'], 1)} % |"
        )
    lines += [
        '',
        'Notas. Las rutas vistas son las semillas 42-46, también usadas para '
        'entrenar; las no vistas son las semillas 47-51. En las no vistas cada '
        'método de RL promedia 25 observaciones (5 semillas × 5 rutas) y '
        'Max-Pressure 5. Una diferencia positiva indica más espera con demanda '
        'nueva.',
    ]
    with open(os.path.join(OUT, 'tabla_generalizacion.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    table.to_csv(os.path.join(OUT, 'tabla_generalizacion.csv'), index=False)


CONTRASTS = [
    ('multi__diff_waiting', 'single__diff_waiting',
     'Descentralizado vs centralizado, ΔW'),
    ('multi__combined', 'single__combined',
     'Descentralizado vs centralizado, combinada'),
    ('multi__combined', 'multi__diff_waiting',
     'Combinada vs ΔW, descentralizado'),
    ('single__combined', 'single__diff_waiting',
     'Combinada vs ΔW, centralizado'),
    ('multi__diff_waiting', 'baseline__max_pressure',
     'Descentralizado ΔW vs Max-Pressure'),
    ('single__diff_waiting', 'baseline__max_pressure',
     'Centralizado ΔW vs Max-Pressure'),
    ('multi__diff_waiting', 'baseline__fixed_g30',
     'Descentralizado ΔW vs ciclo fijo 30 s'),
    ('single__diff_waiting', 'baseline__fixed_g30',
     'Centralizado ΔW vs ciclo fijo 30 s'),
]

SUBSETS = [
    ('todas', 'Todas las rutas'),
    ('vistas', 'Rutas vistas'),
    ('no_vistas', 'Rutas no vistas'),
]


def build_comparaciones(comp: pd.DataFrame) -> None:
    data = comp[comp['metric'] == PRIMARY]
    lines = [
        'Tabla 3. Contrastes principales sobre la espera media.',
        '',
        '| Contraste | Rutas | Media A | Media B | Δ | Wilcoxon p (Holm) '
        '| Mann-Whitney p (Holm) | rango-biserial | Modelo mixto p |',
        '|---|---:|---:|---:|---:|---|---|---|---|',
    ]
    for subset, subset_label in SUBSETS:
        lines.append(f'| **{subset_label}** | | | | | | | | |')
        for a, b, label in CONTRASTS:
            row = data[(data['method_a'] == a) & (data['method_b'] == b)
                       & (data['subset'] == subset)]
            if row.empty:
                row = data[(data['method_a'] == b) & (data['method_b'] == a)
                           & (data['subset'] == subset)]
                if row.empty:
                    continue
            row = row.iloc[0]
            flipped = (row['method_a'] != a)
            diff = -row['diff_a_minus_b'] if flipped else row['diff_a_minus_b']
            mean_a = row['mean_b'] if flipped else row['mean_a']
            mean_b = row['mean_a'] if flipped else row['mean_b']
            rbc = -row['rank_biserial'] if flipped else row['rank_biserial']
            lines.append(
                f"| {label} | {int(row['n_paired_routes'])} "
                f"| {num(mean_a)} | {num(mean_b)} | {num(diff)} "
                f"| {pval(row['wilcoxon_p'])} ({pval(row['wilcoxon_p_holm'])}) "
                f"| {pval(row['mannwhitney_p'])} ({pval(row['mannwhitney_p_holm'])}) "
                f"| {num(rbc, 3)} | {pval(row['mixed_p'])} |"
            )
    lines += [
        '',
        'Notas. A y B corresponden al orden del contraste; Δ = media A − media B '
        'en segundos. La prueba primaria es Wilcoxon de rangos con signo '
        'pareado por ruta (n = 10 rutas), con corrección de Holm dentro de la '
        'familia de comparaciones; la secundaria es Mann-Whitney sobre las 50 '
        'observaciones modelo-ruta (10 en los controles) y el modelo mixto '
        '`espera ~ método + (1|ruta) + (1|semilla)` como comprobación de '
        'robustez. Con 10 rutas el menor p bilateral posible de Wilcoxon es '
        '0,0020, de modo que tras Holm en una familia de 30 comparaciones el '
        'mínimo corregido es 0,0586; las diferencias que no alcanzan α = 0,05 '
        'en la prueba primaria se interpretan con las pruebas secundarias y '
        'no como evidencia de equivalencia.',
    ]
    with open(os.path.join(OUT, 'tabla_comparaciones.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


# --------------------------------------------------------------------- #
# Figuras
# --------------------------------------------------------------------- #

def style() -> None:
    plt.rcParams.update({
        'font.size': 9,
        'axes.titlesize': 10,
        'axes.labelsize': 9,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'figure.dpi': 200,
        'savefig.dpi': 200,
        'savefig.bbox': 'tight',
    })


def bars(ax, methods, desc, metric, error=True) -> None:
    data = desc[(desc['subset'] == 'todas')
                & (desc['metric'] == metric)].set_index('method')
    data = data.loc[[m for m in methods if m in data.index]]
    y = np.arange(len(data))
    xerr = None
    if error:
        xerr = np.vstack([
            data['mean'] - data['ci95_low'],
            data['ci95_high'] - data['mean'],
        ])
        xerr = np.nan_to_num(xerr, nan=0.0)
    ax.barh(y, data['mean'], xerr=xerr, capsize=2.5,
            color=[COLOR.get(m, '#777777') for m in data.index],
            edgecolor='none')
    ax.set_yticks(y)
    ax.set_yticklabels([LABEL.get(m, m) for m in data.index])
    ax.invert_yaxis()
    ax.grid(axis='x', alpha=0.3)
    ax.set_axisbelow(True)
    return data


def annotate(ax, data, xmax) -> None:
    """Etiqueta cada barra justo después de su intervalo de confianza."""
    pad = 0.018 * xmax
    for i, method in enumerate(data.index):
        high = data.loc[method, 'ci95_high']
        ax.text(min(high, xmax) + pad, i, num(data.loc[method, 'mean'], 0),
                va='center', ha='left', fontsize=7)


def fig_paneles(desc, path) -> None:
    """Dos paneles: RL con Max-Pressure comparten escala; los ciclos fijos, otra.

    La recompensa de presión queda fuera de escala a propósito: se muestra en
    `fig_espera_log.png` y en la curva de entrenamiento.
    """
    rl = ['multi__diff_waiting', 'multi__combined',
          'single__diff_waiting', 'single__combined',
          'baseline__max_pressure']
    fixed = [m for m in CONTROLS if m != 'baseline__max_pressure']

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8),
                             gridspec_kw={'width_ratios': [1.35, 1]})
    data = bars(axes[0], rl, desc, PRIMARY)
    xmax = float(data['ci95_high'].max()) * 1.18
    axes[0].set_xlim(0, xmax)
    annotate(axes[0], data, xmax)
    axes[0].set_title('Aprendizaje por refuerzo y Max-Pressure')
    axes[0].set_xlabel(METRICS[PRIMARY])
    axes[0].tick_params(axis='y', labelsize=7.5)

    data2 = bars(axes[1], fixed, desc, PRIMARY)
    xmax2 = float(data2['ci95_high'].max()) * 1.18
    axes[1].set_xlim(0, xmax2)
    annotate(axes[1], data2, xmax2)
    axes[1].set_title('Ciclos fijos')
    axes[1].set_xlabel(METRICS[PRIMARY])
    axes[1].tick_params(axis='y', labelsize=7.5)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_log(desc, path) -> None:
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    order = [m for m in RL + CONTROLS]
    data = bars(ax, order, desc, PRIMARY)
    ax.set_xscale('log')
    ax.set_xlabel(METRICS[PRIMARY] + ' (escala logarítmica)')
    ax.set_title('Espera media por método, con IC 95 %')
    ax.set_xlim(150, 1.8e6)
    for i, method in enumerate(data.index):
        ax.text(data.loc[method, 'ci95_high'] * 1.15, i,
                num(data.loc[method, 'mean'], 0), va='center', fontsize=7)
    ax.tick_params(axis='y', labelsize=7.5)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_arquitectura(desc, path) -> None:
    """Dos paneles: ΔW y combinada en escala lineal, presión aparte en log."""
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.9),
                             gridspec_kw={'width_ratios': [1, 1]})
    width = 0.36
    for ax, rewards, log, title in (
            (axes[0], [('ΔW', 'diff_waiting'), ('Combinada', 'combined')],
             False, 'ΔW y combinada'),
            (axes[1], [('Presión', 'pressure')], True, 'Presión')):
        x = np.arange(len(rewards))
        for offset, arch, color in ((-width / 2, 'multi', '#1f4e79'),
                                    (width / 2, 'single', '#548235')):
            means, errs = [], []
            for _, reward in rewards:
                row = desc[(desc['subset'] == 'todas')
                           & (desc['metric'] == PRIMARY)
                           & (desc['method'] == f'{arch}__{reward}')]
                if row.empty:
                    means.append(np.nan)
                    errs.append([0.0, 0.0])
                    continue
                row = row.iloc[0]
                means.append(row['mean'])
                errs.append([row['mean'] - row['ci95_low'],
                             row['ci95_high'] - row['mean']])
            errs = np.array(errs).T
            label = 'Descentralizado' if arch == 'multi' else 'Centralizado'
            ax.bar(x + offset, means, width,
                   yerr=np.nan_to_num(errs, nan=0.0), capsize=2.5,
                   color=color, label=label, edgecolor='none')
            if not log:
                for xi, mean in zip(x + offset, means):
                    if not np.isnan(mean):
                        ax.text(xi, mean + 12, num(mean, 0), ha='center',
                                fontsize=6.5)
        if log:
            ax.set_yscale('log')
            ax.set_ylim(1e4, 1e6)
        else:
            ax.set_ylim(0, 400)
        ax.set_xticks(x)
        ax.set_xticklabels([r[0] for r in rewards])
        ax.set_title(title)
        ax.grid(axis='y', alpha=0.3)
        ax.set_axisbelow(True)
    axes[0].set_ylabel(METRICS[PRIMARY])
    axes[1].set_ylabel(METRICS[PRIMARY] + ' (log)')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=2, frameon=False,
               fontsize=8, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def fig_generalizacion(desc, path) -> None:
    methods = ['multi__diff_waiting', 'multi__combined', 'single__diff_waiting',
               'single__combined', 'baseline__max_pressure']
    data = desc[(desc['metric'] == PRIMARY)
                & (desc['subset'].isin(['vistas', 'no_vistas']))]
    fig, ax = plt.subplots(figsize=(5.6, 3.1))
    width = 0.36
    x = np.arange(len(methods))
    for offset, subset, color, label in (
            (-width / 2, 'vistas', '#8faadc', 'Vistas (42-46)'),
            (width / 2, 'no_vistas', '#c00000', 'No vistas (47-51)')):
        means, errs = [], []
        for method in methods:
            row = data[(data['method'] == method) & (data['subset'] == subset)]
            row = row.iloc[0]
            means.append(row['mean'])
            errs.append([row['mean'] - row['ci95_low'],
                         row['ci95_high'] - row['mean']])
        errs = np.array(errs).T
        ax.bar(x + offset, means, width, yerr=errs, capsize=2.5,
               color=color, label=label, edgecolor='none')
    ax.set_xticks(x)
    ax.set_xticklabels(['Desc.\nΔW', 'Desc.\ncombinada', 'Cent.\nΔW',
                        'Cent.\ncombinada', 'Max-\nPressure'], fontsize=8)
    ax.set_ylabel(METRICS[PRIMARY])
    ax.set_title('Generalización a demanda no vista')
    ax.set_ylim(0, 560)
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis='y', alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_por_ruta(df, path) -> None:
    """Tres paneles con escalas independientes: mezclar órdenes de magnitud oculta datos."""
    groups = [
        ([m for m in RL if 'pressure' not in m] + ['baseline__max_pressure'],
         'RL y Max-Pressure', False),
        ([m for m in CONTROLS if m != 'baseline__max_pressure'],
         'Ciclos fijos', False),
        (['multi__pressure', 'single__pressure'], 'Presión (log)', True),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.1),
                             gridspec_kw={'width_ratios': [1.15, 1, 0.95]})
    ticks = sorted(df['test_seed'].unique())
    for ax, (methods, title, log) in zip(axes, groups):
        ax.axvspan(46.5, 51.5, color='#ededed', zorder=0, linewidth=0)
        for method in methods:
            sub = df[df['method'] == method]
            if sub.empty:
                continue
            means = sub.groupby('test_seed')[PRIMARY].mean()
            ax.plot(means.index, means.values, marker='o', markersize=2.6,
                    linewidth=1.1, color=COLOR.get(method, '#777777'),
                    label=LABEL.get(method, method))
        ax.set_title(title)
        ax.set_xlabel('Semilla de la ruta')
        ax.set_xticks(ticks)
        ax.tick_params(axis='x', labelsize=7)
        ax.grid(alpha=0.3)
        ax.set_axisbelow(True)
        if log:
            ax.set_yscale('log')
        ax.set_xlim(41.5, 51.5)
    axes[0].set_ylabel(METRICS[PRIMARY])
    handles, labels = axes[0].get_legend_handles_labels()
    handles += axes[1].get_legend_handles_labels()[0]
    labels += axes[1].get_legend_handles_labels()[1]
    handles += axes[2].get_legend_handles_labels()[0]
    labels += axes[2].get_legend_handles_labels()[1]
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=False,
               fontsize=6.5, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.16, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def fig_dispersion(df, path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9),
                             gridspec_kw={'width_ratios': [1, 1]})
    groups = [
        ([m for m in RL if 'pressure' not in m] + ['baseline__max_pressure'],
         'RL y Max-Pressure'),
        ([m for m in CONTROLS if m != 'baseline__max_pressure'],
         'Ciclos fijos'),
    ]
    for ax, (methods, title) in zip(axes, groups):
        data = [df[df['method'] == m][PRIMARY].dropna().to_numpy()
                for m in methods]
        box = ax.boxplot(data, vert=False, patch_artist=True, widths=0.6,
                         medianprops={'color': 'black', 'linewidth': 1})
        for patch, method in zip(box['boxes'], methods):
            patch.set_facecolor(COLOR.get(method, '#777777'))
            patch.set_alpha(0.85)
            patch.set_edgecolor('none')
        ax.set_yticks(np.arange(1, len(methods) + 1))
        ax.set_yticklabels([LABEL.get(m, m) for m in methods], fontsize=7)
        ax.set_title(title)
        ax.grid(axis='x', alpha=0.3)
        ax.set_axisbelow(True)
    axes[0].set_xlabel(METRICS[PRIMARY])
    axes[1].set_xlabel(METRICS[PRIMARY])
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_entrenamiento(path) -> None:
    """Espera media por episodio, media de las 5 semillas (banda: IC 95 %)."""
    t = {2: 2.776, 3: 3.182, 4: 2.776, 5: 2.571}
    reward_color = {'diff_waiting': '#1f4e79', 'combined': '#c55a11',
                    'pressure': '#7f7f7f'}
    reward_label = {'diff_waiting': 'ΔW', 'combined': 'combinada',
                    'pressure': 'presión'}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1), sharey=True)
    for ax, arch in zip(axes, ('multi', 'single')):
        for reward in ('diff_waiting', 'combined', 'pressure'):
            method = f'{arch}__{reward}'
            color = reward_color[reward]
            files = sorted(glob.glob(os.path.join(
                EXP, method, 'train', 'seed_*', 'run', '*.csv')))
            if not files:
                continue
            series = {}
            for path_csv in files:
                episode = int(re.search(r'ep(\d+)\.csv$', path_csv).group(1))
                df = pd.read_csv(path_csv)
                series.setdefault(episode, []).append(
                    df['system_total_waiting_time'].mean()
                )
            episodes = sorted(series)
            values = np.array([series[e] for e in episodes], dtype=float)
            mean = values.mean(axis=1)
            n = values.shape[1]
            if n > 1:
                half = t.get(n, 2.776) * values.std(axis=1, ddof=1) / np.sqrt(n)
            else:
                half = np.zeros_like(mean)
            ax.plot(episodes, mean, marker='o', markersize=3, linewidth=1.2,
                    color=color, label=reward_label[reward])
            ax.fill_between(episodes, mean - half, mean + half,
                            color=color, alpha=0.18, linewidth=0)
        ax.set_yscale('log')
        ax.set_xlabel('Episodio')
        ax.set_title('Descentralizado' if arch == 'multi' else 'Centralizado')
        ax.grid(alpha=0.3)
        ax.set_axisbelow(True)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=False,
               fontsize=8, title='Recompensa', title_fontsize=8,
               bbox_to_anchor=(0.5, -0.02))
    axes[0].set_ylabel('Espera media total (s, log)')
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(path)
    plt.close(fig)


# --------------------------------------------------------------------- #
# Nota de la limitación
# --------------------------------------------------------------------- #

def write_nota_presion(desc: pd.DataFrame) -> None:
    def value(method, metric):
        row = desc[(desc['subset'] == 'todas') & (desc['metric'] == metric)
                   & (desc['method'] == method)]
        return float(row.iloc[0]['mean']) if not row.empty else float('nan')

    mp = value('multi__pressure', PRIMARY)
    sp = value('single__pressure', PRIMARY)
    dw = value('multi__diff_waiting', PRIMARY)
    mp_stop = value('multi__pressure', 'mean_stopped')
    sp_stop = value('single__pressure', 'mean_stopped')
    dw_stop = value('multi__diff_waiting', 'mean_stopped')
    mp_speed = value('multi__pressure', 'mean_speed')
    sp_speed = value('single__pressure', 'mean_speed')
    dw_speed = value('multi__diff_waiting', 'mean_speed')

    paragraphs = [
        '# Nota sobre la recompensa de presión',
        '',
        'Texto propuesto para la sección de resultados y para las limitaciones. '
        'Cada párrafo va en una sola línea para que se pegue completo en el '
        'documento.',
        '',
        '## Resultado',
        '',
        'La recompensa de presión de sumo-rl, `r = N_sal − N_ent` sobre el '
        'conjunto de carriles de la intersección, produjo un comportamiento '
        'degenerado en las dos arquitecturas. Con cinco semillas de '
        'entrenamiento y diez rutas de prueba, la espera media fue de '
        f'{num(mp, 0)} s en la arquitectura descentralizada y de {num(sp, 0)} s '
        f'en la centralizada, frente a {num(dw, 0)} s del mismo descentralizado '
        'con la recompensa de diferencia de espera. La red queda saturada: '
        f'{num(mp_stop, 1)} y {num(sp_stop, 1)} vehículos detenidos en promedio '
        f'frente a {num(dw_stop, 1)}, con velocidades medias de '
        f'{num(mp_speed, 2)} y {num(sp_speed, 2)} m/s frente a '
        f'{num(dw_speed, 2)} m/s.',
        '',
        '## Mecanismo',
        '',
        '`r = N_sal − N_ent` premia vaciar los carriles de salida y penaliza '
        'tener vehículos en los de entrada, sin término de espera, de equidad '
        'ni de coordinación entre intersecciones. En este corredor los carriles '
        'de salida de J17 son los de entrada de J18, de modo que ambos agentes '
        'reciben señales contrapuestas sobre los mismos vehículos. El agente '
        'aprende además a concentrar el verde: en una corrida de diagnóstico de '
        '1200 s con el modelo entrenado, el 75 % del tiempo de verde de J17 se '
        'destinó a una sola fase y el 61-64 % en la arquitectura centralizada, '
        'pese a que el límite de verde de 60 s ya estaba activo y el propio '
        'límite forzó rotaciones. Las fases postergadas no descargan, la cola '
        'desborda el cruce anterior y la espera acumulada crece de forma '
        'sostenida hasta el final del episodio.',
        '',
        '## Lectura',
        '',
        'Es un resultado negativo reproducible, no un fallo de ejecución ni de '
        'configuración. La recompensa se conserva en el artículo porque forma '
        'parte de la comparación entre recompensas y porque su comportamiento '
        'ilustra un riesgo concreto del diseño de recompensas en control '
        'semafórico: una señal que solo cuenta ocupación de carriles puede '
        'favorecer el desalojo local a costa de la red. Se reporta como '
        'limitación y no como evidencia en contra del aprendizaje por refuerzo.',
        '',
        '## Cifras de referencia',
        '',
        '| Método | Espera media (s) | Detenidos | Velocidad (m/s) |',
        '|---|---:|---:|---:|',
        f'| Descentralizado · presión | {num(mp, 1)} | {num(mp_stop, 1)} '
        f'| {num(mp_speed, 2)} |',
        f'| Centralizado · presión | {num(sp, 1)} | {num(sp_stop, 1)} '
        f'| {num(sp_speed, 2)} |',
        f'| Descentralizado · ΔW (referencia) | {num(dw, 1)} '
        f'| {num(dw_stop, 1)} | {num(dw_speed, 2)} |',
        '',
    ]
    with open(os.path.join(OUT, 'nota_presion.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(paragraphs))


# --------------------------------------------------------------------- #
# Índice de artefactos
# --------------------------------------------------------------------- #

def write_readme() -> None:
    text = """# Resultados para el artículo

Generado por `preparar_resultados.py` a partir de
`output/experimentos/resultados.csv` y
`output/experimentos/estadisticas/descriptivos.csv`.
No modifica el documento: son los insumos para reemplazar cifras y figuras.

## Tablas

| Archivo | Contenido |
|---|---|
| `tabla_principal.md` / `.csv` | Espera, detenidos y velocidad por método, con DE e IC 95 % |
| `tabla_generalizacion.md` / `.csv` | Rutas vistas (42-46) vs no vistas (47-51) |
| `tabla_comparaciones.md` | Contrastes principales con Wilcoxon+Holm, Mann-Whitney+Holm y modelo mixto |

## Figuras

| Archivo | Contenido |
|---|---|
| `fig_espera_paneles.png` | Espera media con IC 95 %: RL y Max-Pressure en un panel, ciclos fijos en otro |
| `fig_espera_log.png` | Los once métodos en escala logarítmica |
| `fig_arquitectura.png` | Descentralizado vs centralizado para cada recompensa |
| `fig_generalizacion.png` | Rutas vistas vs no vistas |
| `fig_por_ruta.png` | Espera media por ruta; panel aparte para la recompensa de presión |
| `fig_dispersion.png` | Dispersión por observación modelo-ruta |
| `fig_entrenamiento.png` | Evolución de la espera durante los 10 episodios de entrenamiento |

## Texto

`nota_presion.md` contiene el resultado, el mecanismo y la lectura propuesta de
la recompensa de presión, lista para integrar en resultados y limitaciones.

## Convenciones

- Las cifras usan coma decimal y punto de millares.
- `fig_espera_paneles.png`, `fig_por_ruta.png` y `fig_dispersion.png` separan
  los métodos por escalas: mezclar la recompensa de presión (10^5 s), los ciclos
  fijos (10^3-10^4 s) y el resto (10^2 s) en un solo eje oculta las diferencias.
- En la arquitectura centralizada, «ΔW» y «combinada» coinciden porque la
  recompensa combinada usa `w2 = 0` y queda proporcional a ΔW.
- `fig_entrenamiento.png` usa escala logarítmica: con escala lineal, la curva de
  la recompensa de presión aplasta a las demás.
"""
    with open(os.path.join(OUT, 'README.md'), 'w', encoding='utf-8') as f:
        f.write(text)


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    style()

    df = pd.read_csv(os.path.join(EXP, 'resultados.csv'))
    desc = pd.read_csv(os.path.join(EXP, 'estadisticas', 'descriptivos.csv'))
    comp = pd.read_csv(os.path.join(EXP, 'estadisticas', 'comparaciones.csv'))

    principal = build_principal(desc)
    write_principal(principal)
    write_generalizacion(build_generalizacion(desc))
    build_comparaciones(comp)
    write_nota_presion(desc)

    fig_paneles(desc, os.path.join(OUT, 'fig_espera_paneles.png'))
    fig_log(desc, os.path.join(OUT, 'fig_espera_log.png'))
    fig_arquitectura(desc, os.path.join(OUT, 'fig_arquitectura.png'))
    fig_generalizacion(desc, os.path.join(OUT, 'fig_generalizacion.png'))
    fig_por_ruta(df, os.path.join(OUT, 'fig_por_ruta.png'))
    fig_dispersion(df, os.path.join(OUT, 'fig_dispersion.png'))
    fig_entrenamiento(os.path.join(OUT, 'fig_entrenamiento.png'))
    write_readme()

    print(f"Tablas, figuras y notas en {OUT}")


if __name__ == '__main__':
    main()
