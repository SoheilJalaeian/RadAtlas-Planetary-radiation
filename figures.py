"""Offline figures. Labels retain the published measurement units."""

import os
from pathlib import Path

os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(__file__).resolve().parent / "cache/matplotlib")
)

from matplotlib.figure import Figure
from matplotlib.ticker import NullLocator

INK = "#142e46"
TEAL = "#00796b"
ORANGE = "#b45024"
MUTED = "#50667b"
GRID = "#dce5ec"


def canvas(width, height, title):
    fig = Figure(figsize=(width, height), dpi=150)
    fig.text(0.04, 1 - 0.38 / height, title, color=INK, weight="bold", size=16)
    return fig


def style(ax):
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.tick_params(length=0, colors=MUTED, labelsize=10, pad=8)
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.label.set_color(MUTED)


def shortfall(summaries, path):
    fig = canvas(11, 2.65, "Published sample sizes fall below the pilot minimum")
    ax = fig.add_axes([0.14, 0.26, 0.78, 0.47])
    limit = summaries[0]["planning_minimum"]
    for y, row in enumerate(reversed(summaries)):
        n = int(row["measured_strains"])
        ax.barh(y, limit, height=0.46, color="#eef2f6")
        ax.barh(y, n, height=0.46, color=TEAL)
        ax.text(
            n / 2, y, str(n), color="white", va="center", ha="center", weight="bold"
        )
        ax.text(
            limit - 0.4,
            y,
            f"{row['count_shortfall']} below minimum",
            color=MUTED,
            va="center",
            ha="right",
        )
    ax.axvline(limit, color=INK, lw=2)
    ax.set_yticks(
        range(len(summaries)), [s["endpoint_id"] for s in reversed(summaries)]
    )
    ax.set_xlim(0, limit)
    ax.set_xlabel("Measured isolates in the selected study", labelpad=6)
    style(ax)
    fig.savefig(path)


def exposures(rows, path):
    fig = canvas(11, 4.85, "Surface exposure across two independent model grids")
    uv = fig.add_axes([0.101, 0.235, 0.39, 0.485])
    gcr = fig.add_axes([0.646, 0.235, 0.309, 0.485])
    fig.text(
        0.04, 0.79, "UV-B irradiance   /   W/m²", weight="bold", color=INK, size=12
    )
    fig.text(
        0.574, 0.79, "Cosmic-ray dose   /   mSv/year", weight="bold", color=INK, size=12
    )
    stars = [r for r in rows if r["radiation"] == "UV-B"]
    hosts = list(dict.fromkeys(r["host"] for r in stars))
    for y, host in enumerate(hosts):
        values = [float(r["surface"]) for r in stars if r["host"] == host]
        uv.plot(values, [y, y], color=GRID, lw=3, zorder=1)
    for epoch, color, marker in [("3.9 Ga", ORANGE, "o"), ("Modern", TEAL, "s")]:
        group = [r for r in stars if r["epoch"] == epoch]
        uv.scatter(
            [float(r["surface"]) for r in group],
            [hosts.index(r["host"]) for r in group],
            color=color,
            s=70,
            marker=marker,
            label=epoch,
            zorder=2,
        )
    uv.set_yticks(range(len(hosts)), hosts)
    uv.set_ylim(len(hosts) - 0.5, -0.5)
    uv.set_xscale("log")
    uv.set_xlim(0.008, 15)
    uv.set_xticks([0.01, 0.1, 1, 10], ["0.01", "0.1", "1", "10"])
    uv.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.19),
        ncol=2,
        frameon=False,
        labelcolor=INK,
    )
    cases = [r for r in rows if r["radiation"] == "GCR"]
    for y, row in enumerate(cases):
        value = float(row["surface"])
        gcr.scatter(value, y, color=INK, s=70)
        right = value == max(float(r["surface"]) for r in cases)
        gcr.annotate(
            row["surface"],
            (value, y),
            xytext=(-10 if right else 10, 0),
            textcoords="offset points",
            va="center",
            ha="right" if right else "left",
            weight="bold",
            color=INK,
            backgroundcolor="white",
        )
    gcr.set_yticks(range(len(cases)), [f"{int(r['column_g_cm2']):,}" for r in cases])
    gcr.set_ylim(len(cases) - 0.5, -0.5)
    gcr.set_xscale("log")
    gcr.set_xlim(0.1, 300)
    gcr.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    gcr.set_ylabel("Column (g/cm²)", color=MUTED, labelpad=7)
    gcr.set_xlabel("Earth magnetic moment held fixed", labelpad=13)
    for ax in [uv, gcr]:
        style(ax)
    fig.savefig(path)
