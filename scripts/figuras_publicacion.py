"""Figuras academicas reproducibles del estudio SARSA (fase corregida).

Lee exclusivamente los resultados de la fase corregida del vector de fase:
  output/experimentos_fase_corregida/resultados_consolidados.csv
  output/experimentos_fase_corregida/estadisticas/comparaciones.csv
  output/experimentos_fase_corregida/<multi>__/train/seed_*/run/*_ep*.csv
  output/experimentos/single__*/train/seed_*/run/*_ep*.csv   (reutilizados)
  output/experimentos_fase_corregida/<multi>__/train/...   (reentrenados)

No modifica los datos de entrada ni las figuras existentes. Escribe:
  DOCUMENTO/resultados/figuras_publicacion/editable/  (.pdf y .svg)
  DOCUMENTO/resultados/figuras_publicacion/png/       (.png a 600 dpi)
  DOCUMENTO/resultados/figuras_publicacion/datos/     (tablas derivadas)

Uso:
  python scripts/figuras_publicacion.py

Unidad y estadistica:
  * Prueba primaria: Wilcoxon pareado por ruta sobre medias por ruta (n = 10;
    en SARSA, promedio de las 5 semillas de entrenamiento por ruta).
  * Intervalos de las figuras: IC 95 % de la media entre rutas (t de Student,
    n = 10 en la vista general; n = 5 en la generalizacion por subconjunto).
  * Pruebas y p-valores anotados en figS4: se leen de comparaciones.csv y se
    verifican contra los datos consolidados; Holm dentro de la familia `rl`.
  * No se excluyen outliers ni se recorta la recompensa de presion.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, LogLocator, NullFormatter
import numpy as np
import pandas as pd
from scipy import stats

from publication_style import set_publication_style

ROOT = Path(__file__).resolve().parent.parent
DATA_FIX = ROOT / "output" / "experimentos_fase_corregida"
DATA_OLD = ROOT / "output" / "experimentos"
DEFAULT_OUT = ROOT / "DOCUMENTO" / "resultados" / "figuras_publicacion"

CONSOLIDADO = DATA_FIX / "resultados_consolidados.csv"
COMPARACIONES = DATA_FIX / "estadisticas" / "comparaciones.csv"

TEST_SEEDS = list(range(42, 52))
SEEN_SEEDS = list(range(42, 47))
UNSEEN_SEEDS = list(range(47, 52))
TRAIN_SEEDS = list(range(42, 47))
METRICS = [
    "mean_waiting_time",
    "max_stopped",
    "mean_stopped",
    "mean_waiting_time_per_vehicle",
    "mean_speed",
]
RL_METHODS = [
    "multi__diff_waiting",
    "multi__combined",
    "multi__pressure",
    "single__diff_waiting",
    "single__combined",
    "single__pressure",
]
BASELINE_METHODS = [
    "baseline__max_pressure",
    "baseline__fixed_g10",
    "baseline__fixed_g20",
    "baseline__fixed_g30",
    "baseline__fixed_g40",
]
METHODS = RL_METHODS + BASELINE_METHODS

ARCH_LABEL = {"multi": "Descentralizado", "single": "Centralizado"}
ARCH_SHORT = {"multi": "Desc.", "single": "Cent."}
ARCH_COLOR = {"multi": "#0072B2", "single": "#D55E00"}  # Okabe-Ito blue / vermillion
REWARD_STYLE = {
    "diff_waiting": {"label": "ΔW", "marker": "o", "ls": "-"},
    "combined": {"label": "Combinada", "marker": "s", "ls": "--"},
    "pressure": {"label": "Presión", "marker": "^", "ls": ":"},
}
AXIS_BASELINE = "#000000"
FIXED_STYLE = {
    "baseline__fixed_g10": {"color": "#A6A6A6", "marker": "o", "label": "Ciclo fijo 10 s"},
    "baseline__fixed_g20": {"color": "#7F7F7F", "marker": "s", "label": "Ciclo fijo 20 s"},
    "baseline__fixed_g30": {"color": "#4D4D4D", "marker": "^", "label": "Ciclo fijo 30 s"},
    "baseline__fixed_g40": {"color": "#262626", "marker": "D", "label": "Ciclo fijo 40 s"},
}
METHOD_LABEL = {
    "multi__diff_waiting": "Desc. · ΔW",
    "multi__combined": "Desc. · combinada",
    "multi__pressure": "Desc. · presión",
    "single__diff_waiting": "Cent. · ΔW",
    "single__combined": "Cent. · combinada",
    "single__pressure": "Cent. · presión",
    "baseline__max_pressure": "Max-Pressure",
    "baseline__fixed_g10": "Ciclo fijo 10 s",
    "baseline__fixed_g20": "Ciclo fijo 20 s",
    "baseline__fixed_g30": "Ciclo fijo 30 s",
    "baseline__fixed_g40": "Ciclo fijo 40 s",
}
REWARD_ORDER = ["diff_waiting", "combined", "pressure"]
REWARD_LONG = {
    "diff_waiting": "ΔW (diferencia de espera)",
    "combined": "combinada",
    "pressure": "presión",
}

METRIC_LABEL = {
    "mean_waiting_time": ("Espera total del sistema", "veh·s"),
    "max_stopped": ("Máximo de vehículos detenidos", "veh"),
    "mean_stopped": ("Vehículos detenidos (media temporal)", "veh"),
    "mean_waiting_time_per_vehicle": ("Espera media por vehículo", "s"),
    "mean_speed": ("Velocidad media", "m/s"),
}

JITTER_SEED = 20261219
TRAIN_SEED_NOTE = "Semillas de entrenamiento: 42–46 · Rutas de prueba: 42–51 (5 vistas, 5 no vistas)"


# --------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------- #

def ensure_dirs(out_root: Path) -> dict[str, Path]:
    paths = {
        "root": out_root,
        "editable": out_root / "editable",
        "png": out_root / "png",
        "datos": out_root / "datos",
    }
    for p in paths.values():
        p.mkdir(parents=True, exist_ok=True)
    return paths


def save_figure(fig: plt.Figure, stem: str, dirs: dict[str, Path]) -> None:
    """Guarda PDF y SVG editables + PNG a 600 dpi con bbox tight."""
    fig.savefig(
        dirs["editable"] / f"{stem}.pdf",
        format="pdf",
        metadata={"Title": stem, "CreationDate": None},
    )
    fig.savefig(
        dirs["editable"] / f"{stem}.svg",
        format="svg",
        metadata={"Title": stem, "Date": None},
    )
    fig.savefig(
        dirs["png"] / f"{stem}.png",
        format="png",
        dpi=600,
        bbox_inches="tight",
        pad_inches=0.05,
    )
    plt.close(fig)


def fmt_es(value: float, decimals: int = 1) -> str:
    """Numero en formato espanol: coma decimal y espacio fino de millares."""
    if value is None or not np.isfinite(value):
        return "—"
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "\u202f").replace(".", ",")


def fmt_p(value: float) -> str:
    if value is None or not np.isfinite(value):
        return "—"
    if value >= 0.001:
        text = f"{value:.4g}"
    else:
        text = f"{value:.2e}"
    return text.replace(".", ",")


def mean_ci_t(values) -> tuple[float, float, float, float]:
    """Media e IC 95 % t de Student para la media de las observaciones dadas."""
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    n = len(arr)
    if n == 0:
        return float("nan"), float("nan"), float("nan"), float("nan")
    mean = float(arr.mean())
    if n < 2:
        return mean, mean, mean, 0.0
    sd = float(arr.std(ddof=1))
    half = float(stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n))
    return mean, mean - half, mean + half, half


def style_axes(ax: plt.Axes, grid_axis: str | None = "y") -> None:
    if grid_axis:
        ax.grid(
            axis=grid_axis,
            which="major",
            color="#9E9E9E",
            linewidth=0.45,
            alpha=0.30,
            zorder=0,
        )
        ax.set_axisbelow(True)


def format_log_axis(ax: plt.Axes, axis: str, ticks: list[float]) -> None:
    """Escala log con potencias de 10 legibles y marcas menores sin etiqueta."""
    axis_obj = ax.yaxis if axis == "y" else ax.xaxis
    if axis == "y":
        ax.set_yscale("log")
    else:
        ax.set_xscale("log")
    axis_obj.set_major_locator(FixedLocator(ticks))
    labels = []
    for tick in ticks:
        exp = int(round(np.log10(tick)))
        labels.append(f"$10^{{{exp}}}$")
    axis_obj.set_major_formatter(FuncFormatter(lambda v, _pos: _log_label(v)))
    axis_obj.set_minor_locator(
        LogLocator(base=10, subs=np.arange(2, 10) * 0.1, numticks=80)
    )
    axis_obj.set_minor_formatter(NullFormatter())


def _log_label(value: float) -> str:
    if value <= 0:
        return ""
    exp = np.log10(value)
    if np.isclose(exp, np.round(exp), atol=1e-8):
        return f"$10^{{{int(round(exp))}}}$"
    return ""


def style_for_method(method: str) -> dict:
    if method.startswith("multi__") or method.startswith("single__"):
        arch, reward = method.split("__", 1)
        return {
            "color": ARCH_COLOR[arch],
            "marker": REWARD_STYLE[reward]["marker"],
            "ls": REWARD_STYLE[reward]["ls"],
            "label": METHOD_LABEL[method],
        }
    if method == "baseline__max_pressure":
        return {
            "color": AXIS_BASELINE,
            "marker": "D",
            "ls": "-",
            "label": METHOD_LABEL[method],
        }
    fixed = FIXED_STYLE[method]
    return {
        "color": fixed["color"],
        "marker": fixed["marker"],
        "ls": "-",
        "label": fixed["label"],
    }


def add_footer(fig: plt.Figure, text: str) -> None:
    fig.text(
        0.012,
        0.012,
        text,
        ha="left",
        va="bottom",
        fontsize=6.8,
        color="#444444",
        linespacing=1.28,
    )


def add_suptitle(fig: plt.Figure, text: str) -> None:
    fig.text(
        0.012,
        0.992,
        text,
        ha="left",
        va="top",
        fontsize=9.6,
        fontweight="bold",
        color="#222222",
    )


def log_ticks_for(values, lo: float, hi: float) -> list[float]:
    decades = list(range(int(np.floor(np.log10(lo))), int(np.ceil(np.log10(hi))) + 1))
    ticks = [10.0**k for k in decades if lo <= 10.0**k <= hi]
    if not ticks:
        ticks = [10.0**int(np.floor(np.log10(lo))), 10.0**int(np.ceil(np.log10(hi)))]
    return ticks


# --------------------------------------------------------------------- #
# Carga y verificación de datos
# --------------------------------------------------------------------- #

def load_consolidado() -> pd.DataFrame:
    df = pd.read_csv(CONSOLIDADO)
    required = {
        "method", "architecture", "reward", "train_seed", "test_seed",
        "control", "mean_waiting_time", "max_stopped", "mean_stopped",
        "mean_waiting_time_per_vehicle", "mean_speed", "n_steps",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas en {CONSOLIDADO}: {sorted(missing)}")
    assert len(df) == 350, f"Se esperaban 350 filas, hay {len(df)}"
    assert not df.duplicated(["method", "train_seed", "test_seed"]).any()
    assert set(df["method"]) == set(METHODS)
    assert sorted(df["test_seed"].unique()) == TEST_SEEDS
    for method in RL_METHODS:
        g = df[df["method"] == method]
        assert len(g) == 50, f"{method}: {len(g)} filas"
        assert sorted(g["train_seed"].unique()) == TRAIN_SEEDS
        assert sorted(g["test_seed"].unique()) == TEST_SEEDS
    for method in BASELINE_METHODS:
        g = df[df["method"] == method]
        assert len(g) == 10, f"{method}: {len(g)} filas"
        assert sorted(g["test_seed"].unique()) == TEST_SEEDS
    for metric in METRICS:
        assert df[metric].notna().all(), f"NaN inesperado en {metric}"
        assert (df[metric] > 0).all(), f"Valor no positivo en {metric}"
    assert (df["n_steps"] == 1440).all()
    return df


def build_route_means(df: pd.DataFrame) -> pd.DataFrame:
    """Medias por ruta: promedio sobre semillas en RL; valor unico en controles."""
    meta = (
        df.groupby("method", as_index=False)[["architecture", "reward", "control"]]
        .first()
    )
    metrics = METRICS
    rm = (
        df.groupby(["method", "test_seed"], as_index=False)[metrics]
        .mean()
        .merge(meta, on="method", how="left")
    )
    rm["subset"] = np.where(rm["test_seed"].isin(SEEN_SEEDS), "vistas", "no_vistas")
    rm = rm.sort_values(["method", "test_seed"]).reset_index(drop=True)
    for method in METHODS:
        assert len(rm[rm["method"] == method]) == 10
    return rm


def build_seed_means(df: pd.DataFrame) -> pd.DataFrame:
    """Media de cada modelo (semilla) sobre las 10 rutas de prueba."""
    rl = df[df["control"] == "rl"]
    sm = (
        rl.groupby(["method", "train_seed"], as_index=False)["mean_waiting_time"]
        .mean()
        .rename(columns={"mean_waiting_time": "mean_waiting_time_seed"})
    )
    for method in RL_METHODS:
        assert len(sm[sm["method"] == method]) == 5
    return sm


def load_training() -> pd.DataFrame:
    """Serie por arquitectura, recompensa, semilla y episodio."""
    rows = []
    for arch in ("multi", "single"):
        base = DATA_FIX if arch == "multi" else DATA_OLD
        for reward in REWARD_ORDER:
            method = f"{arch}__{reward}"
            for seed in TRAIN_SEEDS:
                for episode in range(10):
                    path = (
                        base / method / "train" / f"seed_{seed}" / "run"
                        / f"run_conn0_ep{episode}.csv"
                    )
                    if not path.exists():
                        raise FileNotFoundError(path)
                    df = pd.read_csv(path)
                    if "system_total_waiting_time" not in df.columns:
                        raise ValueError(f"Falta system_total_waiting_time en {path}")
                    assert len(df) == 1440, f"{path}: {len(df)} pasos"
                    rows.append(
                        {
                            "architecture": arch,
                            "reward": reward,
                            "train_seed": seed,
                            "episode": episode,
                            "mean_waiting_time": float(
                                df["system_total_waiting_time"].mean()
                            ),
                        }
                    )
    train = pd.DataFrame(rows)
    assert len(train) == 2 * 3 * 5 * 10
    assert train["mean_waiting_time"].notna().all()
    assert (train["mean_waiting_time"] > 0).all()
    return train


def load_contrasts(rm: pd.DataFrame) -> pd.DataFrame:
    comp = pd.read_csv(COMPARACIONES)
    primary = comp[
        (comp["metric"] == "mean_waiting_time")
        & (comp["subset"] == "todas")
        & (comp["family"] == "rl")
    ].copy()
    for reward in REWARD_ORDER:
        a = f"multi__{reward}"
        b = f"single__{reward}"
        row = primary[
            ((primary["method_a"] == a) & (primary["method_b"] == b))
            | ((primary["method_a"] == b) & (primary["method_b"] == a))
        ]
        if row.empty:
            raise ValueError(f"Falta contraste {a} vs {b} en comparaciones.csv")
        row = row.iloc[0]
        ra = (
            rm[rm["method"] == a].sort_values("test_seed")["mean_waiting_time"].to_numpy()
        )
        rb = (
            rm[rm["method"] == b].sort_values("test_seed")["mean_waiting_time"].to_numpy()
        )
        if row["method_a"] != a:
            ra_comp, rb_comp = rb, ra
        else:
            ra_comp, rb_comp = ra, rb
        assert np.isclose(row["mean_a"], ra_comp.mean(), rtol=0, atol=1e-9)
        assert np.isclose(row["mean_b"], rb_comp.mean(), rtol=0, atol=1e-9)
        assert int(row["n_paired_routes"]) == 10
        manual_p = float(
            stats.wilcoxon(ra, rb, alternative="two-sided", zero_method="wilcox").pvalue
        )
        assert np.isclose(manual_p, row["wilcoxon_p"], rtol=1e-6, atol=1e-9), (
            reward, manual_p, row["wilcoxon_p"]
        )
    return primary


def export_derived(
    df: pd.DataFrame,
    rm: pd.DataFrame,
    seed_means: pd.DataFrame,
    train: pd.DataFrame,
    contrasts: pd.DataFrame,
    datos_dir: Path,
) -> None:
    rm.to_csv(datos_dir / "medias_por_ruta.csv", index=False, encoding="utf-8")
    seed_means.to_csv(
        datos_dir / "medias_por_semilla_entrenamiento.csv", index=False, encoding="utf-8"
    )
    train.to_csv(
        datos_dir / "entrenamiento_por_semilla_episodio.csv", index=False, encoding="utf-8"
    )

    rows = []
    meta = df.groupby("method")[["architecture", "reward", "control"]].first().to_dict("index")
    for method in METHODS:
        for metric in METRICS:
            values = rm[rm["method"] == method][metric].to_numpy()
            mean, low, high, half = mean_ci_t(values)
            rows.append(
                {
                    "method": method,
                    "architecture": meta[method]["architecture"],
                    "reward": meta[method]["reward"],
                    "control": meta[method]["control"],
                    "metric": metric,
                    "n_routes": len(values),
                    "n_observations": int((df["method"] == method).sum()),
                    "mean_route_mean": mean,
                    "sd_route_means": float(values.std(ddof=1)),
                    "ci95_low_t": low,
                    "ci95_high_t": high,
                    "ci95_half_t": half,
                }
            )
    pd.DataFrame(rows).to_csv(
        datos_dir / "resumen_por_metodo_medias_por_ruta.csv",
        index=False,
        encoding="utf-8",
    )

    selected = contrasts[
        contrasts["metric"].isin(METRICS)
        & contrasts["subset"].isin(["todas", "vistas", "no_vistas"])
    ].copy()
    selected.to_csv(
        datos_dir / "contrastes_primarios_rl.csv", index=False, encoding="utf-8"
    )


# --------------------------------------------------------------------- #
# Paneles reutilizables
# --------------------------------------------------------------------- #

def route_values(rm: pd.DataFrame, method: str, metric: str) -> np.ndarray:
    sub = rm[rm["method"] == method].sort_values("test_seed")
    values = sub[metric].to_numpy(dtype=float)
    assert len(values) == 10
    return values


def panel_paired_categories(
    ax: plt.Axes,
    rm: pd.DataFrame,
    methods: list[str],
    metric: str,
    *,
    log_scale: bool,
    title: str,
    labels: list[str],
    ylabel: str,
    ylim: tuple[float, float],
    log_ticks: list[float] | None = None,
    linear_ticks: list[float] | None = None,
    annotate_identical: bool = False,
    xtick_fontsize: float = 7.1,
    title_size: float = 8.8,
) -> None:
    """Rutas pareadas entre metodos: puntos por ruta + media/IC 95 % entre rutas."""
    rng = np.random.default_rng(JITTER_SEED)
    offsets = rng.uniform(-0.09, 0.09, size=len(TEST_SEEDS))
    all_values = np.array([route_values(rm, m, metric) for m in methods])
    if log_scale:
        assert (all_values > 0).all(), "log scale con valores no positivos"
    assert not np.any(np.isnan(all_values))
    assert log_scale or ylim[0] < min(ylim[1], 0.0) or True  # limites explicitos

    x_positions = np.arange(len(methods), dtype=float)
    route_idx = np.arange(len(TEST_SEEDS), dtype=float)

    # Lineas grises: cada ruta conectada entre metodos (mismo test_seed).
    for i_route in range(len(TEST_SEEDS)):
        xs = x_positions + offsets[i_route]
        ys = all_values[:, i_route]
        ax.plot(xs, ys, color="#8C8C8C", linewidth=0.55, alpha=0.24, zorder=1)

    for i_method, method in enumerate(methods):
        values = all_values[i_method]
        style = style_for_method(method)
        ax.scatter(
            x_positions[i_method] + offsets,
            values,
            s=17,
            marker=style["marker"],
            color=style["color"],
            edgecolors="white",
            linewidths=0.45,
            alpha=0.88,
            zorder=3,
        )
        mean, low, high, _half = mean_ci_t(values)
        ax.errorbar(
            x_positions[i_method],
            mean,
            yerr=[[mean - low], [high - mean]],
            fmt="o",
            markersize=5.1,
            markerfacecolor="white",
            markeredgecolor="black",
            markeredgewidth=1.0,
            ecolor="black",
            elinewidth=1.0,
            capsize=2.8,
            capthick=1.0,
            zorder=5,
        )

    if log_scale:
        format_log_axis(ax, "y", log_ticks or [10, 100, 1000, 10000, 100000])
        style_axes(ax, grid_axis="y")
        ax.set_ylim(*ylim)
    else:
        ax.set_ylim(*ylim)
        if linear_ticks is not None:
            ax.set_yticks(linear_ticks)
        style_axes(ax, grid_axis="y")

    ax.set_xlim(-0.55, len(methods) - 0.45)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(labels, fontsize=xtick_fontsize)
    ax.set_title(title, loc="left", fontsize=title_size, fontweight="bold", pad=5)
    ax.set_ylabel(ylabel, fontsize=8.8)
    ax.tick_params(axis="y", labelsize=7.9)
    ax.tick_params(axis="x", pad=2.0)

    if annotate_identical:
        ax.text(
            0.03,
            0.96,
            "ΔW = combinada\n(w₂ = 0)",
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=6.9,
            color="#444444",
            bbox={
                "boxstyle": "round,pad=0.18",
                "facecolor": "white",
                "edgecolor": "none",
                "alpha": 0.78,
            },
            zorder=6,
        )


def panel_strip_horizontal(
    ax: plt.Axes,
    rm: pd.DataFrame,
    methods: list[str],
    metric: str,
    *,
    log_scale: bool,
    title: str,
    xlabel: str,
    xlim: tuple[float, float],
    log_ticks: list[float] | None = None,
    linear_ticks: list[float] | None = None,
    labels: list[str] | None = None,
    xtick_fontsize: float = 7.6,
    xtick_format_es_int: bool = False,
) -> None:
    """Filas = metodos; puntos = medias por ruta; resumen = media e IC 95 % t."""
    rng = np.random.default_rng(JITTER_SEED + 17)
    n_methods = len(methods)
    y_positions = np.arange(n_methods)[::-1].astype(float)
    ylabels = labels or [METHOD_LABEL[m] for m in methods]
    for i_method, method in enumerate(methods):
        values = route_values(rm, method, metric)
        if log_scale:
            assert (values > 0).all()
        style = style_for_method(method)
        y_jitter = y_positions[i_method] + rng.uniform(-0.075, 0.075, size=len(values))
        ax.scatter(
            values,
            y_jitter,
            s=17,
            marker=style["marker"],
            color=style["color"],
            edgecolors="white",
            linewidths=0.45,
            alpha=0.88,
            zorder=3,
        )
        mean, low, high, _ = mean_ci_t(values)
        ax.errorbar(
            mean,
            y_positions[i_method],
            xerr=[[mean - low], [high - mean]],
            fmt="o",
            markersize=5.0,
            markerfacecolor="white",
            markeredgecolor="black",
            markeredgewidth=1.0,
            ecolor="black",
            elinewidth=1.0,
            capsize=2.8,
            capthick=1.0,
            zorder=5,
        )
    if log_scale:
        format_log_axis(ax, "x", log_ticks or [100, 1000, 10000, 100000])
        style_axes(ax, grid_axis="x")
        ax.set_xlim(*xlim)
    else:
        ax.set_xlim(*xlim)
        if linear_ticks is not None:
            ax.set_xticks(linear_ticks)
        if xtick_format_es_int:
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: fmt_es(v, 0)))
        style_axes(ax, grid_axis="x")
    ax.set_yticks(y_positions)
    ax.set_yticklabels(ylabels, fontsize=7.8)
    ax.set_ylim(-0.55, n_methods - 0.45)
    ax.set_xlabel(xlabel, fontsize=8.2)
    ax.set_title(title, loc="left", fontsize=9.0, fontweight="bold", pad=6)
    ax.tick_params(axis="x", labelsize=xtick_fontsize)


def short_reward_label(arch: str, reward: str) -> str:
    return f"{ARCH_SHORT[arch]}\n{REWARD_STYLE[reward]['label']}"


# --------------------------------------------------------------------- #
# Figuras
# --------------------------------------------------------------------- #

def make_training_figure(
    train: pd.DataFrame, arch: str, dirs: dict[str, Path]
) -> None:
    sub_all = train[train["architecture"] == arch]
    arch_name = ARCH_LABEL[arch]
    stem = (
        "fig07_entrenamiento_centralizado"
        if arch == "single"
        else "fig10_entrenamiento_descentralizado"
    )
    fig, ax = plt.subplots(figsize=(7.09, 3.5))
    fig.subplots_adjust(left=0.105, right=0.985, top=0.90, bottom=0.185)

    color = ARCH_COLOR[arch]
    for reward in REWARD_ORDER:
        rstyle = REWARD_STYLE[reward]
        sub = sub_all[sub_all["reward"] == reward]
        piv = sub.pivot(index="train_seed", columns="episode", values="mean_waiting_time")
        assert piv.shape == (5, 10)
        episodes = piv.columns.to_numpy(dtype=float)
        # Semillas individuales (n = 5): trazos finos y transparentes.
        for seed in piv.index:
            ax.plot(
                episodes,
                piv.loc[seed].to_numpy(dtype=float),
                color=color,
                linewidth=0.65,
                alpha=0.20,
                linestyle=rstyle["ls"],
                zorder=1,
            )
        lo = piv.min(axis=0).to_numpy(dtype=float)
        hi = piv.max(axis=0).to_numpy(dtype=float)
        mean = piv.mean(axis=0).to_numpy(dtype=float)
        assert (lo > 0).all(), "El rango entre semillas debe ser positivo para log"
        ax.fill_between(episodes, lo, hi, color=color, alpha=0.075, linewidth=0, zorder=0)
        ax.plot(
            episodes,
            mean,
            color=color,
            linewidth=1.9,
            linestyle=rstyle["ls"],
            marker=rstyle["marker"],
            markersize=4.2,
            markerfacecolor=color,
            markeredgecolor="white",
            markeredgewidth=0.45,
            label=rstyle["label"],
            zorder=4,
        )

    format_log_axis(ax, "y", [1e2, 1e3, 1e4, 1e5, 1e6])
    style_axes(ax, grid_axis="y")
    ax.set_ylim(180, 1_150_000)
    ax.set_xlim(-0.3, 9.3)
    ax.set_xticks(range(10))
    ax.tick_params(axis="x", labelsize=8.0)
    ax.set_xlabel("Episodio de entrenamiento", fontsize=9.0)
    ax.set_ylabel(
        "Espera total del sistema\n(veh·s, escala logarítmica)", fontsize=9.0
    )
    ax.set_title(
        f"Entrenamiento · SARSA {arch_name.lower()}", loc="left",
        fontsize=9.6, fontweight="bold", pad=7,
    )
    leg = ax.legend(
        title="Recompensa", loc="upper left", frameon=False, fontsize=8.1,
        title_fontsize=8.1, handlelength=2.4, borderaxespad=0.3,
    )
    for text in leg.get_texts():
        text.set_color("#222222")
    footer = (
        "Línea gruesa y marcadores: media de 5 semillas de entrenamiento; líneas finas: cada semilla; "
        "banda: rango entre semillas (n = 5 por recompensa)."
    )
    if arch == "single":
        footer += (
            "\nEn la arquitectura centralizada, ΔW y combinada coinciden (w₂ = 0) y sus trazos se superponen."
        )
    add_footer(fig, footer)
    save_figure(fig, stem, dirs)


def make_eval_arch_figure(
    rm: pd.DataFrame, arch: str, dirs: dict[str, Path]
) -> None:
    arch_name = ARCH_LABEL[arch]
    stem = (
        "fig08_pruebas_centralizado"
        if arch == "single"
        else "fig11_pruebas_descentralizado"
    )
    fig, axes = plt.subplots(
        1, 3, figsize=(7.09, 3.4),
        gridspec_kw={"width_ratios": [1.06, 0.78, 1.28]},
    )
    fig.subplots_adjust(left=0.075, right=0.99, top=0.845, bottom=0.225, wspace=0.46)
    add_suptitle(fig, f"Evaluación del SARSA {arch_name.lower()} · 10 rutas de prueba")

    m_diff = f"{arch}__diff_waiting"
    m_comb = f"{arch}__combined"
    m_pres = f"{arch}__pressure"
    m_mp = "baseline__max_pressure"

    panel_paired_categories(
        axes[0], rm, [m_diff, m_comb, m_mp], "mean_waiting_time",
        log_scale=False,
        title="(a) Espera total\nΔW y combinada",
        labels=["ΔW", "Combinada", "Max-\nPressure"],
        ylabel="Espera total del sistema\n(veh·s)",
        ylim=(0, 620),
        linear_ticks=[0, 100, 200, 300, 400, 500, 600],
        annotate_identical=(arch == "single"),
        xtick_fontsize=7.1,
    )
    panel_paired_categories(
        axes[1], rm, [m_pres, m_mp], "mean_waiting_time",
        log_scale=True,
        title="(b) Espera total\npresión",
        labels=["Presión", "Max-\nPressure"],
        ylabel="Espera total del sistema\n(veh·s, escala logarítmica)",
        ylim=(200, 1_000_000),
        log_ticks=[1e2, 1e3, 1e4, 1e5, 1e6],
        xtick_fontsize=7.1,
    )
    panel_paired_categories(
        axes[2], rm, [m_diff, m_comb, m_pres, m_mp], "max_stopped",
        log_scale=False,
        title="(c) Máximo de\nvehículos detenidos",
        labels=["ΔW", "Combinada", "Presión", "Max-\nPressure"],
        ylabel="Máximo de vehículos\ndetenidos (veh)",
        ylim=(0, 260),
        linear_ticks=[0, 50, 100, 150, 200, 250],
        xtick_fontsize=7.1,
    )
    add_footer(
        fig,
        "Cada punto: media de una ruta (n = 10; en SARSA, promedio de 5 semillas). Círculo blanco y barra: media entre rutas e IC 95 % (t).\n"
        "Líneas grises: misma ruta entre métodos. La recompensa de presión se muestra aparte en escala logarítmica; no se excluye ni recorta.",
    )
    save_figure(fig, stem, dirs)


def make_reward_comparison_figure(
    rm: pd.DataFrame, reward: str, dirs: dict[str, Path]
) -> None:
    stem = {
        "combined": "fig12_comparacion_combinada",
        "diff_waiting": "fig13_comparacion_diff_waiting",
        "pressure": "fig14_comparacion_presion",
    }[reward]
    methods = [f"multi__{reward}", f"single__{reward}", "baseline__max_pressure"]
    labels = ["Desc.\nSARSA", "Cent.\nSARSA", "Max-\nPressure"]
    fig, axes = plt.subplots(
        1, 3, figsize=(7.09, 3.25),
        gridspec_kw={"width_ratios": [1.05, 0.90, 1.12]},
    )
    fig.subplots_adjust(left=0.08, right=0.99, top=0.855, bottom=0.225, wspace=0.42)
    add_suptitle(
        fig,
        f"Comparación de arquitecturas · recompensa {REWARD_LONG[reward]}",
    )

    log_primary = reward == "pressure"
    log_vehicle = reward == "pressure"

    if log_primary:
        panel_paired_categories(
            axes[0], rm, methods, "mean_waiting_time",
            log_scale=True,
            title="(a) Espera total",
            labels=labels,
            ylabel="Espera total del sistema\n(veh·s, escala logarítmica)",
            ylim=(200, 1_000_000),
            log_ticks=[1e2, 1e3, 1e4, 1e5, 1e6],
        )
    else:
        panel_paired_categories(
            axes[0], rm, methods, "mean_waiting_time",
            log_scale=False,
            title="(a) Espera total",
            labels=labels,
            ylabel="Espera total del sistema\n(veh·s)",
            ylim=(0, 600),
            linear_ticks=[0, 100, 200, 300, 400, 500, 600],
        )
    panel_paired_categories(
        axes[1], rm, methods, "max_stopped",
        log_scale=False,
        title="(b) Máximo de detenidos",
        labels=labels,
        ylabel="Máximo de vehículos\ndetenidos (veh)",
        ylim=(0, 260 if reward == "pressure" else 80),
        linear_ticks=[0, 50, 100, 150, 200, 250] if reward == "pressure" else [0, 20, 40, 60, 80],
    )
    if log_vehicle:
        panel_paired_categories(
            axes[2], rm, methods, "mean_waiting_time_per_vehicle",
            log_scale=True,
            title="(c) Espera por vehículo",
            labels=labels,
            ylabel="Espera media por vehículo\n(s, escala logarítmica)",
            ylim=(4, 5000),
            log_ticks=[10, 100, 1000],
        )
    else:
        panel_paired_categories(
            axes[2], rm, methods, "mean_waiting_time_per_vehicle",
            log_scale=False,
            title="(c) Espera por vehículo",
            labels=labels,
            ylabel="Espera media por vehículo\n(s)",
            ylim=(0, 10),
            linear_ticks=[0, 2, 4, 6, 8, 10],
        )
    add_footer(
        fig,
        "Cada punto: media de una ruta (n = 10; en SARSA, media de 5 semillas). Círculo blanco y barra: media entre rutas e IC 95 % (t).\n"
        "Líneas grises: misma ruta. Desc. = descentralizado; Cent. = centralizado; Max-Pressure no depende de semilla.",
    )
    save_figure(fig, stem, dirs)


def make_global_figure(rm: pd.DataFrame, dirs: dict[str, Path]) -> None:
    fig, axes = plt.subplots(
        1, 3, figsize=(7.09, 3.95),
        gridspec_kw={"width_ratios": [1.30, 0.95, 1.05]},
    )
    fig.subplots_adjust(left=0.155, right=0.99, top=0.86, bottom=0.25, wspace=0.70)
    add_suptitle(fig, "Resultados del protocolo · espera total del sistema")

    panel_strip_horizontal(
        axes[0], rm,
        ["multi__diff_waiting", "multi__combined", "single__diff_waiting",
         "single__combined", "baseline__max_pressure"],
        "mean_waiting_time",
        log_scale=False,
        title="(a) RL y Max-Pressure",
        xlabel="Espera total del sistema (veh·s)",
        xlim=(150, 620),
        linear_ticks=[200, 300, 400, 500, 600],
        labels=["Desc. · ΔW", "Desc. · combinada", "Cent. · ΔW", "Cent. · combinada", "Max-Pressure"],
        xtick_fontsize=7.2,
    )
    panel_strip_horizontal(
        axes[1], rm,
        ["baseline__fixed_g10", "baseline__fixed_g20", "baseline__fixed_g30", "baseline__fixed_g40"],
        "mean_waiting_time",
        log_scale=False,
        title="(b) Ciclos fijos",
        xlabel="Espera total del sistema (veh·s)",
        xlim=(5000, 16500),
        linear_ticks=[6000, 10000, 14000],
        labels=["Ciclo fijo 10 s", "Ciclo fijo 20 s", "Ciclo fijo 30 s", "Ciclo fijo 40 s"],
        xtick_fontsize=7.2,
        xtick_format_es_int=True,
    )
    panel_strip_horizontal(
        axes[2], rm,
        ["multi__pressure", "single__pressure", "baseline__max_pressure"],
        "mean_waiting_time",
        log_scale=True,
        title="(c) Recompensa\nde presión",
        xlabel="Espera total del\nsistema (veh·s, escala log)",
        xlim=(200, 1_500_000),
        log_ticks=[1e2, 1e3, 1e4, 1e5, 1e6],
        labels=["Desc.\npresión", "Cent.\npresión", "Max-\nPressure"],
        xtick_fontsize=7.2,
    )
    add_footer(
        fig,
        "Cada punto: media de una ruta (n = 10; en SARSA, media de 5 semillas). Círculo blanco y barra: media entre rutas e IC 95 % (t).\n"
        "En la arquitectura centralizada, ΔW y combinada coinciden (w₂ = 0).\n"
        "La recompensa de presión se muestra en escala logarítmica por su saturación, sin recortes.",
    )
    save_figure(fig, "figS1_resultados_globales", dirs)


def grouped_subset_panel(
    ax: plt.Axes,
    rm: pd.DataFrame,
    methods: list[str],
    labels: list[str],
    *,
    log_scale: bool,
    title: str,
    ylabel: str,
    ylim: tuple[float, float],
    tick_values: list[float] | None,
    log_ticks: list[float] | None,
) -> None:
    """Dos subconjuntos (vistas / no vistas) por metodo; puntos = rutas."""
    rng = np.random.default_rng(JITTER_SEED + 31)
    offsets = {"vistas": -0.17, "no_vistas": 0.17}
    markers = {"vistas": "o", "no_vistas": "^"}
    x_positions = np.arange(len(methods), dtype=float)
    for i_method, method in enumerate(methods):
        style = style_for_method(method)
        for subset in ("vistas", "no_vistas"):
            sub = rm[(rm["method"] == method) & (rm["subset"] == subset)].sort_values("test_seed")
            values = sub["mean_waiting_time"].to_numpy(dtype=float)
            assert len(values) == 5
            if log_scale:
                assert (values > 0).all()
            x_center = x_positions[i_method] + offsets[subset]
            x_jitter = x_center + rng.uniform(-0.035, 0.035, size=len(values))
            ax.scatter(
                x_jitter, values, s=15, marker=markers[subset], color=style["color"],
                edgecolors="white", linewidths=0.35, alpha=0.62, zorder=3,
            )
            mean, low, high, _ = mean_ci_t(values)
            ax.errorbar(
                x_center, mean, yerr=[[mean - low], [high - mean]],
                fmt=markers[subset], markersize=5.2,
                markerfacecolor="white", markeredgecolor="black", markeredgewidth=1.0,
                ecolor="black", elinewidth=1.0, capsize=2.7, capthick=1.0, zorder=5,
            )
    if log_scale:
        format_log_axis(ax, "y", log_ticks or tick_values or [1e5, 1e6])
        style_axes(ax, grid_axis="y")
        ax.set_ylim(*ylim)
    else:
        ax.set_ylim(*ylim)
        if tick_values is not None:
            ax.set_yticks(tick_values)
        style_axes(ax, grid_axis="y")
    ax.set_xlim(-0.55, len(methods) - 0.45)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(labels, fontsize=7.8)
    ax.set_title(title, loc="left", fontsize=9.0, fontweight="bold", pad=6)
    ax.set_ylabel(ylabel, fontsize=8.8)
    ax.tick_params(axis="y", labelsize=7.8)


def make_generalization_figure(rm: pd.DataFrame, dirs: dict[str, Path]) -> None:
    fig, axes = plt.subplots(
        1, 2, figsize=(7.09, 3.6), gridspec_kw={"width_ratios": [1.28, 0.82]}
    )
    fig.subplots_adjust(left=0.085, right=0.99, top=0.80, bottom=0.29, wspace=0.42)
    add_suptitle(fig, "Generalización · rutas vistas (42–46) frente a no vistas (47–51)")

    grouped_subset_panel(
        axes[0], rm,
        ["multi__diff_waiting", "multi__combined", "single__diff_waiting",
         "single__combined", "baseline__max_pressure"],
        ["Desc.\nΔW", "Desc.\ncombinada", "Cent.\nΔW", "Cent.\ncombinada", "Max-\nPressure"],
        log_scale=False,
        title="(a) Recompensas ΔW y combinada",
        ylabel="Espera total del sistema\n(veh·s)",
        ylim=(0, 620),
        tick_values=[0, 100, 200, 300, 400, 500, 600],
        log_ticks=None,
    )
    grouped_subset_panel(
        axes[1], rm,
        ["multi__pressure", "single__pressure", "baseline__max_pressure"],
        ["Desc.\npresión", "Cent.\npresión", "Max-\nPressure"],
        log_scale=True,
        title="(b) Recompensa de presión",
        ylabel="Espera total del sistema\n(veh·s, escala logarítmica)",
        ylim=(1e2, 1_000_000),
        tick_values=None,
        log_ticks=[1e2, 1e3, 1e4, 1e5, 1e6],
    )
    handles = [
        Line2D([0], [0], marker="o", linestyle="none", markerfacecolor="white",
               markeredgecolor="black", markersize=5.2, label="Vistas (42–46)"),
        Line2D([0], [0], marker="^", linestyle="none", markerfacecolor="white",
               markeredgecolor="black", markersize=5.2, label="No vistas (47–51)"),
    ]
    fig.legend(
        handles=handles, loc="upper center", bbox_to_anchor=(0.54, 0.935),
        ncol=2, frameon=False, fontsize=7.4, handletextpad=0.5, columnspacing=1.6,
    )
    add_footer(
        fig,
        "Cada punto: media de una ruta (n = 5 por subconjunto; en SARSA, media de 5 semillas).\n"
        "Símbolo y barra: media entre rutas e IC 95 % (t). Los subconjuntos usan rutas distintas\n"
        "y no se conectan como si fueran pareados. Desc. = descentralizado; Cent. = centralizado.",
    )
    save_figure(fig, "figS2_generalizacion_rutas", dirs)


def make_seed_sensitivity_figure(seed_df: pd.DataFrame, dirs: dict[str, Path]) -> None:
    fig, axes = plt.subplots(
        1, 2, figsize=(7.09, 3.3), gridspec_kw={"width_ratios": [1.28, 0.82]}
    )
    fig.subplots_adjust(left=0.085, right=0.985, top=0.855, bottom=0.225, wspace=0.42)
    add_suptitle(fig, "Sensibilidad entre semillas de entrenamiento · espera total media")

    def draw(ax, methods, labels, log_scale, title, ylabel, ylim, ticks, annotations=None):
        rng = np.random.default_rng(JITTER_SEED + 53)
        offsets = rng.uniform(-0.09, 0.09, size=5)
        x_positions = np.arange(len(methods), dtype=float)
        for i_method, method in enumerate(methods):
            sub = seed_df[seed_df["method"] == method].sort_values("train_seed")
            values = sub["mean_waiting_time_seed"].to_numpy(dtype=float)
            assert len(values) == 5
            if log_scale:
                assert (values > 0).all()
            style = style_for_method(method)
            ax.scatter(
                x_positions[i_method] + offsets, values, s=26,
                marker=style["marker"], color=style["color"],
                edgecolors="white", linewidths=0.45, alpha=0.90, zorder=3,
            )
            mean = float(values.mean())
            ax.hlines(
                mean, x_positions[i_method] - 0.20, x_positions[i_method] + 0.20,
                color="black", linewidth=1.2, zorder=5,
            )
            if annotations and method in annotations:
                seed_label, note = annotations[method]
                idx = int(sub["train_seed"].to_numpy().tolist().index(seed_label))
                ax.annotate(
                    note, xy=(x_positions[i_method] + offsets[idx], values[idx]),
                    xytext=(8, 0), textcoords="offset points",
                    fontsize=6.5, color="#444444", va="center",
                    arrowprops={"arrowstyle": "-", "color": "#777777", "lw": 0.6},
                    zorder=6,
                )
        if log_scale:
            format_log_axis(ax, "y", ticks or [1e4, 1e5, 1e6])
            style_axes(ax, grid_axis="y")
            ax.set_ylim(*ylim)
        else:
            ax.set_ylim(*ylim)
            if ticks is not None:
                ax.set_yticks(ticks)
            style_axes(ax, grid_axis="y")
        ax.set_xlim(-0.55, len(methods) - 0.45)
        ax.set_xticks(x_positions)
        ax.set_xticklabels(labels, fontsize=7.8)
        ax.set_title(title, loc="left", fontsize=9.0, fontweight="bold", pad=6)
        ax.set_ylabel(ylabel, fontsize=8.8)
        ax.tick_params(axis="y", labelsize=7.9)

    draw(
        axes[0],
        ["multi__diff_waiting", "multi__combined", "single__diff_waiting", "single__combined"],
        ["Desc.\nΔW", "Desc.\ncombinada", "Cent.\nΔW", "Cent.\ncombinada"],
        log_scale=False,
        title="(a) Recompensas ΔW y combinada",
        ylabel="Espera total media por modelo\n(veh·s)",
        ylim=(0, 460),
        ticks=[0, 100, 200, 300, 400],
    )
    draw(
        axes[1],
        ["multi__pressure", "single__pressure"],
        ["Desc.\npresión", "Cent.\npresión"],
        log_scale=True,
        title="(b) Recompensa de presión",
        ylabel="Espera total media por modelo\n(veh·s, escala logarítmica)",
        ylim=(8_000, 1_200_000),
        ticks=[1e4, 1e5, 1e6],
        annotations={"multi__pressure": (44, "semilla 44")},
    )
    add_footer(
        fig,
        "Cada punto: media de un modelo (semilla de entrenamiento 42–46) sobre las 10 rutas de prueba. Línea negra: media de las 5 semillas.\n"
        "No se conectan puntos entre métodos. La semilla 44 de presión descentralizada queda muy por debajo del resto; se muestra sin excluirla.",
    )
    save_figure(fig, "figS3_sensibilidad_semillas", dirs)


def make_paired_differences_figure(
    rm: pd.DataFrame, contrasts: pd.DataFrame, dirs: dict[str, Path]
) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(7.09, 3.55))
    fig.subplots_adjust(left=0.075, right=0.99, top=0.855, bottom=0.30, wspace=0.38)
    add_suptitle(
        fig,
        "Diferencias pareadas por ruta · SARSA descentralizado − centralizado",
    )
    x_route = np.arange(10, dtype=float)
    x_mean = 11.0
    for idx, (ax, reward) in enumerate(zip(axes, REWARD_ORDER)):
        a = f"multi__{reward}"
        b = f"single__{reward}"
        ra = route_values(rm, a, "mean_waiting_time")
        rb = route_values(rm, b, "mean_waiting_time")
        diffs = ra - rb
        mean, low, high, _ = mean_ci_t(diffs)
        row = contrasts[
            (contrasts["method_a"] == a) & (contrasts["method_b"] == b)
        ].iloc[0]
        assert np.isclose(mean, row["diff_a_minus_b"], rtol=0, atol=1e-8)

        ax.axvspan(4.5, 9.5, color="#EDEDED", zorder=0, linewidth=0)
        ax.axhline(0, color="#555555", linewidth=0.8, linestyle="--", zorder=1)
        ax.axvline(10.0, color="#B0B0B0", linewidth=0.6, linestyle=(0, (2, 2)), zorder=1)
        ax.scatter(
            x_route, diffs, s=24, marker="o", color=ARCH_COLOR["multi"],
            edgecolors="white", linewidths=0.45, zorder=4,
        )
        ax.errorbar(
            x_mean, mean, yerr=[[mean - low], [high - mean]],
            fmt="o", markersize=5.2, markerfacecolor="white", markeredgecolor="black",
            markeredgewidth=1.0, ecolor="black", elinewidth=1.0, capsize=2.8,
            capthick=1.0, zorder=5,
        )
        ax.text(
            7.0, 0.96, "no vistas", transform=ax.get_xaxis_transform(),
            ha="center", va="top", fontsize=6.6, color="#555555",
        )
        # Titulo y eje
        reward_title = {"diff_waiting": "ΔW", "combined": "Combinada", "pressure": "Presión"}[reward]
        ax.set_title(f"({'abc'[idx]}) {reward_title}", loc="left", fontsize=9.2, fontweight="bold", pad=6)
        ax.set_xticks(list(x_route) + [x_mean])
        ax.set_xticklabels([str(s) for s in TEST_SEEDS] + ["Media"], fontsize=6.9)
        ax.set_xlim(-0.6, 11.7)
        ax.tick_params(axis="x", pad=2.0)
        ax.tick_params(axis="y", labelsize=7.3)
        style_axes(ax, grid_axis="y")

        # Limites y formato por escala
        if reward == "diff_waiting":
            ax.set_ylim(-115, 20)
            ax.set_yticks([-100, -80, -60, -40, -20, 0])
        elif reward == "combined":
            ax.set_ylim(-58, 55)
            ax.set_yticks([-40, -20, 0, 20, 40])
        else:
            ax.set_ylim(-460_000, 60_000)
            ax.set_yticks([-400_000, -350_000, -300_000, -250_000, -200_000, 0])
            ax.yaxis.set_major_formatter(
                FuncFormatter(lambda v, _p: fmt_es(v, 0).replace("\u202f", "\u202f"))
            )

        pct = float(row["pct_change_vs_b"])
        annotation = (
            f"Δ = {fmt_es(mean, 1)} veh·s ({fmt_es(pct, 1)} %)\n"
            f"Wilcoxon p = {fmt_p(float(row['wilcoxon_p']))}\n"
            f"Holm p = {fmt_p(float(row['wilcoxon_p_holm']))} · r_rb = {fmt_es(float(row['rank_biserial']), 2)}"
        )
        if reward == "pressure":
            annotation = (
                f"Δ = {fmt_es(mean, 0)} veh·s ({fmt_es(pct, 1)} %)\n"
                f"Wilcoxon p = {fmt_p(float(row['wilcoxon_p']))}\n"
                f"Holm p = {fmt_p(float(row['wilcoxon_p_holm']))} · r_rb = {fmt_es(float(row['rank_biserial']), 2)}"
            )
        y_text = 0.035
        ax.text(
            0.02, y_text, annotation, transform=ax.transAxes,
            ha="left", va="bottom", fontsize=6.6, color="#333333", linespacing=1.25,
            bbox={"boxstyle": "round,pad=0.22", "facecolor": "white", "edgecolor": "none", "alpha": 0.80},
            zorder=6,
        )
    fig.text(
        0.014, 0.578,
        "Diferencia descentralizado − centralizado\n(veh·s)",
        rotation="vertical", ha="center", va="center",
        fontsize=8.3, linespacing=1.2,
    )
    add_footer(
        fig,
        "Cada punto: diferencia de medias por ruta (n = 10; en SARSA, media de 5 semillas). Línea y barra negra: media e IC 95 % (t).\n"
        "Prueba principal: Wilcoxon de rangos con signo pareado por ruta; Holm dentro de la familia RL (15 contrastes).\n"
        "r_rb = correlación rank-biserial. Valores negativos: menos espera con descentralizado.",
    )
    save_figure(fig, "figS4_diferencias_arquitectura", dirs)


def make_dispersion_figure(df: pd.DataFrame, rm: pd.DataFrame, dirs: dict[str, Path]) -> None:
    fig, axes = plt.subplots(
        1, 2, figsize=(7.09, 3.55), gridspec_kw={"width_ratios": [1.25, 0.82]}
    )
    fig.subplots_adjust(left=0.135, right=0.99, top=0.855, bottom=0.28, wspace=0.48)
    add_suptitle(fig, "Dispersión de observaciones modelo-ruta · espera total del sistema")

    rng = np.random.default_rng(JITTER_SEED + 89)

    def draw(ax, methods, labels, log_scale, title, xlabel, xlim, ticks, log_ticks=None):
        n = len(methods)
        y_positions = np.arange(n)[::-1].astype(float)
        for i_method, method in enumerate(methods):
            values = df[df["method"] == method]["mean_waiting_time"].to_numpy(dtype=float)
            assert len(values) == (50 if method.startswith(("multi__", "single__")) else 10)
            if log_scale:
                assert (values > 0).all()
            style = style_for_method(method)
            bp = ax.boxplot(
                [values], vert=False, positions=[y_positions[i_method]], widths=0.52,
                patch_artist=True, showfliers=False, manage_ticks=False,
                medianprops={"color": "black", "linewidth": 1.0},
                whiskerprops={"color": "#666666", "linewidth": 0.65},
                capprops={"color": "#666666", "linewidth": 0.65},
                boxprops={"linewidth": 0.65},
            )
            patch = bp["boxes"][0]
            patch.set_facecolor(style["color"])
            patch.set_edgecolor("#666666")
            patch.set_alpha(0.16)
            y_jitter = y_positions[i_method] + rng.uniform(-0.17, 0.17, size=len(values))
            ax.scatter(
                values, y_jitter, s=9, marker=style["marker"], color=style["color"],
                edgecolors="none", alpha=0.53, zorder=3,
            )
        if log_scale:
            format_log_axis(ax, "x", log_ticks or [1e2, 1e3, 1e4, 1e5, 1e6])
            style_axes(ax, grid_axis="x")
            ax.set_xlim(*xlim)
        else:
            ax.set_xlim(*xlim)
            if ticks is not None:
                ax.set_xticks(ticks)
            style_axes(ax, grid_axis="x")
        ax.set_yticks(y_positions)
        ax.set_yticklabels(labels, fontsize=7.6)
        ax.set_ylim(-0.6, n - 0.4)
        ax.set_xlabel(xlabel, fontsize=8.5)
        ax.set_title(title, loc="left", fontsize=9.0, fontweight="bold", pad=6)
        ax.tick_params(axis="x", labelsize=7.6)

    draw(
        axes[0],
        ["multi__diff_waiting", "multi__combined", "single__diff_waiting",
         "single__combined", "baseline__max_pressure"],
        ["Desc.\nΔW", "Desc.\ncombinada", "Cent.\nΔW", "Cent.\ncombinada", "Max-\nPressure"],
        log_scale=False,
        title="(a) Recompensas ΔW y combinada",
        xlabel="Espera total del sistema (veh·s)",
        xlim=(150, 620),
        ticks=[200, 300, 400, 500, 600],
    )
    draw(
        axes[1],
        ["multi__pressure", "single__pressure", "baseline__max_pressure"],
        ["Desc.\npresión", "Cent.\npresión", "Max-\nPressure"],
        log_scale=True,
        title="(b) Recompensa de presión",
        xlabel="Espera total del sistema\n(veh·s, escala logarítmica)",
        xlim=(200, 1_500_000),
        ticks=None,
        log_ticks=[1e2, 1e3, 1e4, 1e5, 1e6],
    )
    add_footer(
        fig,
        "Cada punto: una observación modelo-ruta (50 en SARSA = 5 semillas × 10 rutas; 10 en Max-Pressure).\n"
        "Cajas: cuartiles, mediana y bigotes (1,5 × IQR). Figura descriptiva: la prueba primaria usa medias por ruta (n = 10).\n"
        "No se excluyen valores extremos ni se recorta la recompensa de presión.",
    )
    save_figure(fig, "figS5_dispersion_observaciones", dirs)


# --------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------- #

def main() -> None:
    parser = argparse.ArgumentParser(description="Figuras academicas del estudio SARSA")
    parser.add_argument(
        "--output-dir", type=Path, default=DEFAULT_OUT,
        help="Directorio de salida (por defecto DOCUMENTO/resultados/figuras_publicacion)",
    )
    args = parser.parse_args()

    set_publication_style(font_size=8.8, line_width=1.4)
    mpl.rcParams.update(
        {
            "axes.titlesize": 9.0,
            "axes.labelsize": 8.8,
            "xtick.labelsize": 7.8,
            "ytick.labelsize": 7.8,
            "legend.fontsize": 7.8,
            "legend.title_fontsize": 7.8,
            "figure.dpi": 120,
        }
    )

    dirs = ensure_dirs(args.output_dir)
    df = load_consolidado()
    rm = build_route_means(df)
    seed_df = build_seed_means(df)
    train = load_training()
    contrasts = load_contrasts(rm)
    export_derived(df, rm, seed_df, train, contrasts, dirs["datos"])

    make_training_figure(train, "single", dirs)
    make_eval_arch_figure(rm, "single", dirs)
    make_training_figure(train, "multi", dirs)
    make_eval_arch_figure(rm, "multi", dirs)
    for reward in ("combined", "diff_waiting", "pressure"):
        make_reward_comparison_figure(rm, reward, dirs)
    make_global_figure(rm, dirs)
    make_generalization_figure(rm, dirs)
    make_seed_sensitivity_figure(seed_df, dirs)
    make_paired_differences_figure(rm, contrasts, dirs)
    make_dispersion_figure(df, rm, dirs)

    print(f"Figuras academicas generadas en: {args.output_dir}")
    print(f"  Editables PDF/SVG: {dirs['editable']}")
    print(f"  PNG 600 dpi:       {dirs['png']}")
    print(f"  Datos derivados:   {dirs['datos']}")


if __name__ == "__main__":
    main()
