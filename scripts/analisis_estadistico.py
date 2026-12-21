"""Análisis estadístico del protocolo experimental.

Entrada: `resultados.csv` generado por `experimentos.py`, con una fila por
(método, semilla de entrenamiento, semilla de prueba).

Esquema:
  * Prueba principal: Wilcoxon de rangos con signo **pareado por ruta**, sobre
    la media de los modelos de cada método en cada ruta (n = 10 rutas, o 5 en
    los subconjuntos). No supone independencia entre rutas.
  * Prueba secundaria: Mann-Whitney sobre las observaciones modelo-ruta. Se
    reporta como contraste no pareado, no como prueba principal.
  * Robustez: modelo lineal mixto `valor ~ método + (1|ruta) [+ (1|semilla)]`
    sobre las observaciones modelo-ruta, con interceptos aleatorios.
  * Sensibilidad descriptiva: medias por semilla de entrenamiento (n = 5), sin
    pruebas, solo para mostrar cuánto varía un mismo método entre semillas.
  * Los p-valores se corrigen con Holm dentro de cada familia de comparaciones
    (`rl`, `baseline`, `rl_vs_baseline`), métrica y subconjunto. Las baselines
    no comparten familia con las comparaciones entre métodos de RL.

Salidas (en --output-dir):
  - descriptivos.csv / descriptivos.md
  - descriptivos_semillas.csv
  - comparaciones.csv
  - fig_espera_media.png
  - fig_boxplot_rutas.png
  - fig_espera_por_ruta.png
"""

import argparse
import itertools
import os
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


METRICS = {
    'mean_waiting_time': 'Tiempo total de espera (veh·s)',
    'max_stopped': 'Máximo de vehículos detenidos (veh)',
    'mean_stopped': 'Vehículos detenidos (media, veh)',
    'mean_waiting_time_per_vehicle': 'Espera media por vehículo (s)',
    'mean_speed': 'Velocidad media (m/s)',
}

PRIMARY_METRIC = 'mean_waiting_time'

SUBSETS = {
    'todas': None,
    'vistas': [42, 43, 44, 45, 46],
    'no_vistas': [47, 48, 49, 50, 51],
}

FAMILY_LABELS = {
    'rl': 'Entre métodos de RL',
    'baseline': 'Entre controles',
    'rl_vs_baseline': 'RL frente a controles',
}


# --------------------------------------------------------------------- #
# Utilidades estadísticas
# --------------------------------------------------------------------- #

def ci95(values) -> tuple[float, float]:
    values = np.asarray(values, dtype=float)
    n = len(values)
    if n < 2:
        return (float('nan'), float('nan'))
    se = values.std(ddof=1) / np.sqrt(n)
    half = stats.t.ppf(0.975, n - 1) * se
    return (float(values.mean() - half), float(values.mean() + half))


def cliffs_delta(x, y) -> float:
    """Tamaño de efecto para muestras independientes (-1..1)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    gt = sum(np.sum(xi > y) for xi in x)
    lt = sum(np.sum(xi < y) for xi in x)
    return float((gt - lt) / (len(x) * len(y)))


def paired_rank_biserial(x, y) -> float:
    """Correlación rank-biserial para muestras pareadas (-1..1)."""
    diff = np.asarray(x, dtype=float) - np.asarray(y, dtype=float)
    diff = diff[diff != 0]
    if len(diff) == 0:
        return 0.0
    ranks = stats.rankdata(np.abs(diff))
    pos = ranks[diff > 0].sum()
    neg = ranks[diff < 0].sum()
    return float((pos - neg) / ranks.sum())


def safe_wilcoxon(x, y) -> tuple[float, float]:
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 2 or np.allclose(x, y):
        return (1.0, 0.0)
    try:
        res = stats.wilcoxon(x, y, alternative='two-sided', zero_method='wilcox')
        return (float(res.pvalue), float(res.statistic))
    except ValueError:
        return (1.0, 0.0)


def safe_mannwhitney(x, y) -> tuple[float, float]:
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) == 0 or len(y) == 0:
        return (1.0, 0.0)
    if np.all(x == x[0]) and np.all(y == y[0]) and x[0] == y[0]:
        return (1.0, 0.0)
    res = stats.mannwhitneyu(x, y, alternative='two-sided')
    return (float(res.pvalue), float(res.statistic))


def holm(pvalues) -> list[float]:
    """Corrección de Holm manteniendo el orden de entrada."""
    pvalues = np.asarray(pvalues, dtype=float)
    n = len(pvalues)
    order = np.argsort(pvalues)
    adjusted = np.empty(n, dtype=float)
    running = 0.0
    for rank, idx in enumerate(order):
        value = (n - rank) * pvalues[idx]
        running = max(running, value)
        adjusted[idx] = min(1.0, running)
    return adjusted.tolist()


def effect_label(value: float) -> str:
    a = abs(value)
    if a < 0.147:
        return 'despreciable'
    if a < 0.33:
        return 'pequeño'
    if a < 0.474:
        return 'medio'
    return 'grande'


def mixed_model(df: pd.DataFrame, a: str, b: str,
                metric: str) -> tuple[float, float, str]:
    """Modelo mixto `valor ~ método + (1|ruta) [+ (1|semilla)]`.

    Devuelve (estimación de la diferencia a-b, p del coeficiente, nota). Si el
    modelo no converge o la varianza de un efecto aleatorio es nula, se anota y
    se dejan valores vacíos: la prueba principal es el Wilcoxon pareado.
    """
    try:
        import statsmodels.formula.api as smf
    except ImportError:  # pragma: no cover
        return (float('nan'), float('nan'), 'statsmodels no disponible')

    sub = df[df['method'].isin([a, b])][
        ['method', 'train_seed', 'test_seed', metric]
    ].dropna()
    if sub.empty or sub['method'].nunique() < 2:
        return (float('nan'), float('nan'), 'sin datos suficientes')

    sub = sub.rename(columns={metric: 'valor'})
    sub['es_a'] = (sub['method'] == a).astype(float)
    sub['ruta'] = sub['test_seed'].astype(str)
    sub['semilla'] = sub['train_seed'].astype(str)

    seeds_per_method = sub.groupby('method')['train_seed'].nunique()
    use_seed = bool(seeds_per_method.min() > 1)
    vc_formula = {'semilla': '0 + C(semilla)'} if use_seed else None
    note = '1|ruta + 1|semilla' if use_seed else '1|ruta'

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        try:
            model = smf.mixedlm(
                'valor ~ es_a', sub, groups=sub['ruta'],
                vc_formula=vc_formula, re_formula='1',
            )
            fit = model.fit(reml=True, method='lbfgs', maxiter=200)
            estimate = float(fit.params['es_a'])
            pvalue = float(fit.pvalues['es_a'])
            if not (np.isfinite(estimate) and np.isfinite(pvalue)):
                raise ValueError('coeficiente no finito')
        except Exception as exc:  # noqa: BLE001
            # Respaldo: OLS con errores agrupados por ruta. Sigue respetando la
            # dependencia entre las observaciones de una misma ruta.
            try:
                ols = smf.ols('valor ~ es_a', sub).fit(
                    cov_type='cluster', cov_kwds={'groups': sub['ruta']},
                )
                return (
                    float(ols.params['es_a']),
                    float(ols.pvalues['es_a']),
                    f'OLS agrupado por ruta (mixto no estimable: '
                    f'{type(exc).__name__})',
                )
            except Exception as exc2:  # noqa: BLE001
                return (float('nan'), float('nan'),
                        f'{note}; no estimable ({type(exc2).__name__})')

    flags = {type(w.message).__name__ for w in caught}
    if {'SingularMatrixWarning', 'ConvergenceWarning'} & flags:
        note += ' (frontera)'
    return (estimate, pvalue, note)


# --------------------------------------------------------------------- #
# Carga y descriptivos
# --------------------------------------------------------------------- #

def load_results(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {'method', 'train_seed', 'test_seed', 'control'}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas en {path}: {sorted(missing)}")
    for metric in METRICS:
        if metric not in df.columns:
            raise ValueError(f"Falta la métrica {metric!r} en {path}")
    if 'family' not in df.columns:
        df['family'] = np.where(df['control'] == 'rl', 'rl', 'baseline')
    return df


def subset_frame(df: pd.DataFrame, seeds) -> pd.DataFrame:
    if seeds is None:
        return df
    return df[df['test_seed'].isin(seeds)]


def describe(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for subset_name, seeds in SUBSETS.items():
        sub = subset_frame(df, seeds)
        if sub.empty:
            continue
        for method, group in sub.groupby('method', sort=True):
            base = {
                'method': method,
                'architecture': group['architecture'].iloc[0],
                'reward': group['reward'].iloc[0],
                'control': group['control'].iloc[0],
                'family': group['family'].iloc[0],
                'subset': subset_name,
                'n': int(len(group)),
                'n_routes': int(group['test_seed'].nunique()),
                'n_seeds': int(group['train_seed'].nunique()),
            }
            for metric, label in METRICS.items():
                values = group[metric].dropna().to_numpy()
                low, high = ci95(values)
                rows.append({
                    **base,
                    'metric': metric,
                    'metric_label': label,
                    'mean': float(np.mean(values)) if len(values) else float('nan'),
                    'std': float(np.std(values, ddof=1)) if len(values) > 1 else float('nan'),
                    'ci95_low': low,
                    'ci95_high': high,
                })
    return pd.DataFrame(rows)


def describe_seeds(df: pd.DataFrame) -> pd.DataFrame:
    """Sensibilidad descriptiva: una fila por método y semilla de entrenamiento.

    Sin pruebas estadísticas: solo muestra la dispersión entre las 5 semillas.
    """
    rows = []
    rl = df[df['family'] == 'rl']
    for (method, seed), group in rl.groupby(['method', 'train_seed'], sort=True):
        base = {'method': method, 'train_seed': int(seed), 'n_routes': int(len(group))}
        for metric, label in METRICS.items():
            values = group[metric].dropna().to_numpy()
            low, high = ci95(values)
            rows.append({
                **base,
                'metric': metric,
                'metric_label': label,
                'mean': float(np.mean(values)),
                'std': float(np.std(values, ddof=1)) if len(values) > 1 else float('nan'),
                'ci95_low': low,
                'ci95_high': high,
            })
    return pd.DataFrame(rows)


# --------------------------------------------------------------------- #
# Comparaciones
# --------------------------------------------------------------------- #

def method_pairs(df: pd.DataFrame) -> list[tuple[str, str, str]]:
    """Pares a comparar con la familia a la que pertenecen."""
    rl = sorted(df[df['family'] == 'rl']['method'].unique())
    baselines = sorted(df[df['family'] == 'baseline']['method'].unique())

    pairs = [(a, b, 'rl') for a, b in itertools.combinations(rl, 2)]
    pairs += [(a, b, 'baseline') for a, b in itertools.combinations(baselines, 2)]
    pairs += [(a, b, 'rl_vs_baseline') for a in rl for b in baselines]
    return pairs


def compare(df: pd.DataFrame, metric: str, with_mixed: bool = True) -> pd.DataFrame:
    pairs = method_pairs(df)
    if not pairs:
        return pd.DataFrame()

    rows = []
    for subset_name, seeds in SUBSETS.items():
        sub = subset_frame(df, seeds)
        if sub.empty:
            continue

        for a, b, family in pairs:
            ga = sub[sub['method'] == a]
            gb = sub[sub['method'] == b]
            xa = ga[metric].dropna().to_numpy()
            xb = gb[metric].dropna().to_numpy()
            if len(xa) == 0 or len(xb) == 0:
                continue

            # Prueba principal: media por ruta (pareado por test_seed).
            ra = ga.groupby('test_seed')[metric].mean()
            rb = gb.groupby('test_seed')[metric].mean()
            common = ra.index.intersection(rb.index)
            ra_c = ra.loc[common].to_numpy()
            rb_c = rb.loc[common].to_numpy()
            w_p, w_stat = safe_wilcoxon(ra_c, rb_c)
            rbc = paired_rank_biserial(ra_c, rb_c)

            # Secundaria: todas las observaciones (no pareado).
            mw_p, mw_stat = safe_mannwhitney(xa, xb)
            delta = cliffs_delta(xa, xb)

            diff = float(np.mean(xa) - np.mean(xb))
            rel = 100.0 * diff / np.mean(xb) if np.mean(xb) != 0 else float('nan')

            mixed_est, mixed_p, mixed_note = (float('nan'), float('nan'), '')
            if with_mixed and subset_name != 'todas':
                mixed_est, mixed_p, mixed_note = mixed_model(
                    subset_frame(df, seeds), a, b, metric
                )
            elif with_mixed:
                mixed_est, mixed_p, mixed_note = mixed_model(df, a, b, metric)

            rows.append({
                'family': family,
                'metric': metric,
                'subset': subset_name,
                'method_a': a,
                'method_b': b,
                'n_a': int(len(xa)),
                'n_b': int(len(xb)),
                'n_paired_routes': int(len(common)),
                'mean_a': float(np.mean(xa)),
                'mean_b': float(np.mean(xb)),
                'diff_a_minus_b': diff,
                'pct_change_vs_b': rel,
                'wilcoxon_p': w_p,
                'wilcoxon_stat': w_stat,
                'rank_biserial': rbc,
                'rank_biserial_size': effect_label(rbc),
                'mannwhitney_p': mw_p,
                'mannwhitney_stat': mw_stat,
                'cliffs_delta': delta,
                'cliffs_delta_size': effect_label(delta),
                'mixed_estimate': mixed_est,
                'mixed_p': mixed_p,
                'mixed_random_effects': mixed_note,
            })

    result = pd.DataFrame(rows)
    if result.empty:
        return result

    # Holm dentro de cada familia, métrica y subconjunto.
    result['wilcoxon_p_holm'] = np.nan
    result['mannwhitney_p_holm'] = np.nan
    for _, idx in result.groupby(['family', 'metric', 'subset']).groups.items():
        result.loc[idx, 'wilcoxon_p_holm'] = holm(
            result.loc[idx, 'wilcoxon_p'].tolist()
        )
        result.loc[idx, 'mannwhitney_p_holm'] = holm(
            result.loc[idx, 'mannwhitney_p'].tolist()
        )
    return result


# --------------------------------------------------------------------- #
# Informe y gráficas
# --------------------------------------------------------------------- #

def write_markdown(desc: pd.DataFrame, comp: pd.DataFrame,
                   seeds_desc: pd.DataFrame, path: str) -> None:
    primary = desc[desc['metric'] == PRIMARY_METRIC]
    lines = [
        '# Análisis estadístico',
        '',
        'Las cifras describen medias y variabilidad observadas; no se afirma',
        'superioridad ni se establece un veredicto. Las diferencias se acompañan',
        'de su tamaño de efecto y de la incertidumbre asociada.',
        '',
        '## Espera media por método',
        '',
        '| Método | Familia | Subconjunto | n | n rutas | Media | Desv. | IC 95% |',
        '|---|---|---|---:|---:|---:|---:|---:|',
    ]
    for _, row in primary.sort_values(['family', 'subset', 'mean']).iterrows():
        lines.append(
            f"| {row['method']} | {row['family']} | {row['subset']} | {row['n']} | "
            f"{row['n_routes']} | {row['mean']:.2f} | {row['std']:.2f} | "
            f"[{row['ci95_low']:.2f}, {row['ci95_high']:.2f}] |"
        )

    lines += [
        '',
        '## Comparaciones sobre espera media',
        '',
        'Prueba principal: Wilcoxon pareado por ruta sobre la media de los',
        'modelos de cada método (n = 10 rutas; 5 en los subconjuntos), con',
        'corrección de Holm dentro de cada familia. El modelo mixto',
        '`valor ~ método + (1|ruta) [+ (1|semilla)]` se incluye como contraste',
        'de robustez; si no es estimable se sustituye por OLS con errores',
        'agrupados por ruta y se anota. Mann-Whitney (no pareado) queda como',
        'referencia secundaria.',
    ]
    header = [
        '| Familia | A | B | Dif. (A-B) | % vs B | p Wilcoxon (Holm) | r | p mixto | p MWU (Holm) | delta |',
        '|---|---|---|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for subset_name in ('todas', 'no_vistas'):
        for family in ('rl', 'baseline', 'rl_vs_baseline'):
            subset = comp[(comp['metric'] == PRIMARY_METRIC)
                          & (comp['family'] == family)
                          & (comp['subset'] == subset_name)]
            if subset.empty:
                continue
            lines += ['',
                      f'### {FAMILY_LABELS[family]} (`{subset_name}`)', ''] + header
            for _, row in subset.sort_values('wilcoxon_p_holm').iterrows():
                lines.append(
                    f"| {family} | {row['method_a']} | {row['method_b']} | "
                    f"{row['diff_a_minus_b']:.2f} | {row['pct_change_vs_b']:.1f}% | "
                    f"{row['wilcoxon_p_holm']:.4g} | {row['rank_biserial']:.2f} | "
                    f"{row['mixed_p']:.4g} | "
                    f"{row['mannwhitney_p_holm']:.4g} | {row['cliffs_delta']:.2f} |"
                )

    lines += [
        '',
        '## Sensibilidad entre semillas de entrenamiento',
        '',
        'Media de cada modelo (una semilla) sobre las rutas de prueba. Es',
        'descriptivo: muestra cuánto cambia un mismo método al reentrenarlo.',
        '',
        '| Método | Semilla | n rutas | Media | Desv. | IC 95% |',
        '|---|---:|---:|---:|---:|---:|',
    ]
    sub_seeds = seeds_desc[seeds_desc['metric'] == PRIMARY_METRIC]
    for _, row in sub_seeds.sort_values(['method', 'train_seed']).iterrows():
        lines.append(
            f"| {row['method']} | {row['train_seed']} | {row['n_routes']} | "
            f"{row['mean']:.2f} | {row['std']:.2f} | "
            f"[{row['ci95_low']:.2f}, {row['ci95_high']:.2f}] |"
        )

    lines += [
        '',
        '## Nota de lectura',
        '',
        '- `n` cuenta observaciones modelo-ruta; `n_routes` cuenta rutas y',
        '  `n_seeds` semillas de entrenamiento.',
        '- `vistas` usa las rutas 42-46 (también usadas al entrenar).',
        '- `no_vistas` usa las rutas 47-51.',
        '- Las comparaciones entre métodos de RL, entre controles y entre RL y',
        '  controles forman familias separadas: el Holm no mezcla las tres.',
        '- En la columna de modelo mixto, `(frontera)` indica que la varianza de',
        '  un efecto aleatorio quedó en el límite del espacio de parámetros; el',
        '  valor es orientativo y la prueba principal sigue siendo Wilcoxon.',
        '- Con 5 rutas no vistas, el menor p bilateral posible de Wilcoxon es',
        '  0.0625; sus resultados son por construcción conservadores.',
        '- Un p-valor alto indica que los datos no permiten descartar ausencia',
        '  de diferencia; no prueba equivalencia.',
    ]

    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


def plot_means(desc: pd.DataFrame, metric: str, path: str) -> None:
    data = desc[(desc['metric'] == metric)
                & (desc['subset'] == 'todas')].copy()
    if data.empty:
        return
    data = data.sort_values('mean')
    colors = {'rl': '#4c72b0', 'baseline': '#dd8452'}
    fig, ax = plt.subplots(figsize=(max(8, len(data) * 0.8), 5.5))
    y = np.arange(len(data))
    errors = np.vstack([
        data['mean'] - data['ci95_low'],
        data['ci95_high'] - data['mean'],
    ])
    errors = np.nan_to_num(errors, nan=0.0)
    ax.barh(y, data['mean'], xerr=errors, capsize=3,
            color=[colors.get(f, '#4c72b0') for f in data['family']])
    ax.set_yticks(y)
    ax.set_yticklabels(data['method'], fontsize=8)
    ax.set_xlabel(METRICS[metric])
    ax.set_title(f'{METRICS[metric]} con IC 95% (todas las rutas)')
    ax.grid(axis='x', alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_boxplot(df: pd.DataFrame, metric: str, path: str) -> None:
    data = df.dropna(subset=[metric])
    if data.empty:
        return
    order = (data.groupby('method')[metric].mean()
             .sort_values().index.tolist())
    fig, ax = plt.subplots(figsize=(max(9, len(order) * 0.8), 5.5))
    ax.boxplot(
        [data[data['method'] == m][metric].to_numpy() for m in order],
        vert=False,
    )
    ax.set_yticks(np.arange(1, len(order) + 1))
    ax.set_yticklabels(order, fontsize=8)
    ax.set_xlabel(METRICS[metric])
    if metric in ('mean_waiting_time', 'mean_waiting_time_per_vehicle'):
        ax.set_xscale('log')
    ax.set_title(f'Distribución de {METRICS[metric].lower()} por observación modelo-ruta')
    ax.grid(axis='x', alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_per_route(df: pd.DataFrame, path: str) -> None:
    """Media por ruta de cada método (la unidad de la prueba principal)."""
    data = df.dropna(subset=[PRIMARY_METRIC])
    if data.empty:
        return
    means = (data.groupby(['method', 'test_seed'])[PRIMARY_METRIC]
             .mean().unstack('test_seed'))
    order = means.mean(axis=1).sort_values().index.tolist()
    fig, ax = plt.subplots(figsize=(max(9, len(order) * 0.7), 5.5))
    x = means.columns.to_numpy()
    for method in order:
        ax.plot(x, means.loc[method, x].to_numpy(), marker='o', linewidth=1,
                label=method)
    ax.set_xlabel('Semilla de la ruta de prueba')
    ax.set_ylabel(METRICS[PRIMARY_METRIC])
    ax.set_title('Espera media por ruta (media de los modelos)')
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, ncol=2)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------- #

def main() -> None:
    parser = argparse.ArgumentParser(description='Análisis estadístico')
    parser.add_argument('--input', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--no-mixed', action='store_true',
                        help='Omite el modelo mixto (más rápido)')
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    df = load_results(args.input)
    desc = describe(df)
    desc.to_csv(os.path.join(args.output_dir, 'descriptivos.csv'), index=False)

    seeds_desc = describe_seeds(df)
    if not seeds_desc.empty:
        seeds_desc.to_csv(
            os.path.join(args.output_dir, 'descriptivos_semillas.csv'), index=False
        )

    comps = [compare(df, metric, with_mixed=not args.no_mixed) for metric in METRICS]
    non_empty = [c for c in comps if not c.empty]
    comp = (pd.concat(non_empty, ignore_index=True)
            if non_empty else pd.DataFrame())
    comp.to_csv(os.path.join(args.output_dir, 'comparaciones.csv'), index=False)

    write_markdown(desc, comp, seeds_desc,
                   os.path.join(args.output_dir, 'descriptivos.md'))

    # Figuras: para cada métrica, barras con IC 95% y cajas por observación.
    # La espera conserva los nombres históricos de los archivos.
    for metric in METRICS:
        if metric == PRIMARY_METRIC:
            means_name = 'fig_espera_media.png'
            box_name = 'fig_boxplot_rutas.png'
        else:
            means_name = f'fig_{metric}_media.png'
            box_name = f'fig_{metric}_boxplot.png'
        plot_means(desc, metric, os.path.join(args.output_dir, means_name))
        plot_boxplot(df, metric, os.path.join(args.output_dir, box_name))

    plot_per_route(df, os.path.join(args.output_dir, 'fig_espera_por_ruta.png'))

    primary = desc[(desc['metric'] == PRIMARY_METRIC)
                   & (desc['subset'] == 'todas')]
    print(primary[['method', 'family', 'n', 'mean', 'std',
                   'ci95_low', 'ci95_high']].to_string(index=False))
    print(f"\nResultados en: {os.path.abspath(args.output_dir)}")


if __name__ == '__main__':
    main()
