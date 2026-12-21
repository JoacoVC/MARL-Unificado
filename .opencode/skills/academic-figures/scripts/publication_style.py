"""Small Matplotlib helpers for consistent academic figures.

Usage:
    from publication_style import set_publication_style, save_publication_figure

    set_publication_style()
    fig, ax = plt.subplots()
    ...
    save_publication_figure(fig, "figures/fig01_result", dpi=600)

Matplotlib is the only required dependency. This module deliberately avoids
forcing a categorical palette; define and reuse the method colors in your
project so the mapping remains consistent across the manuscript.
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional

import matplotlib as mpl
import matplotlib.pyplot as plt


def set_publication_style(
    *,
    font_family: str = "DejaVu Sans",
    font_size: float = 9.0,
    axes_labelsize: Optional[float] = None,
    tick_labelsize: Optional[float] = None,
    legend_fontsize: Optional[float] = None,
    line_width: float = 1.5,
) -> None:
    """Apply restrained defaults; override locally for journal templates."""
    axes_labelsize = axes_labelsize or font_size
    tick_labelsize = tick_labelsize or font_size - 1
    legend_fontsize = legend_fontsize or font_size - 1

    mpl.rcParams.update({
        "font.family": font_family,
        "font.size": font_size,
        "axes.labelsize": axes_labelsize,
        "axes.titlesize": font_size,
        "xtick.labelsize": tick_labelsize,
        "ytick.labelsize": tick_labelsize,
        "legend.fontsize": legend_fontsize,
        "axes.linewidth": 0.8,
        "lines.linewidth": line_width,
        "lines.markersize": 5,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.linewidth": 0.5,
        "grid.alpha": 0.22,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.04,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })


def save_publication_figure(
    fig,
    basename: str | Path,
    *,
    dpi: int = 600,
    formats: Iterable[str] = ("pdf", "svg", "png"),
    transparent: bool = False,
) -> list[Path]:
    """Save a figure in requested formats and return the exact output paths."""
    base = Path(basename)
    base.parent.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []

    for fmt in formats:
        fmt = fmt.lower().lstrip(".")
        path = base.with_suffix(f".{fmt}")
        kwargs = {"format": fmt, "transparent": transparent, "bbox_inches": "tight"}
        if fmt in {"png", "tif", "tiff"}:
            kwargs["dpi"] = dpi
        fig.savefig(path, **kwargs)
        outputs.append(path)

    return outputs


def label_panels(axes, labels: Iterable[str] = ("(a)", "(b)", "(c)", "(d)"),
                 *, x: float = -0.12, y: float = 1.06) -> None:
    """Add panel labels to an iterable of Matplotlib axes."""
    for ax, label in zip(axes, labels):
        ax.text(x, y, label, transform=ax.transAxes,
                fontsize=10, fontweight="bold", va="bottom", ha="right")
