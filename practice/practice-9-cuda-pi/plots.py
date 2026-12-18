"""Графики для практической работы № 9 по данным benchmark.py."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Rectangle
import numpy as np

BASE = Path(__file__).resolve().parent
SOURCE = BASE / '.cache/dirichlet-1000000000-all-summary.csv'
OUTPUT = BASE / '.report'
INK = '#17334A'
MUTED = '#506579'
GRID = '#DCE5EB'
ACCENT = '#B53352'
SIZES = [2 ** i for i in range(11)]


def number(value):
    return f'{value:.2f}'.replace('.', ',')


def timing(rows, target, field, label, color):
    values = {int(r[field]): float(r['mean_ms']) for r in rows if r['target'] == target}
    times = [values[k] for k in SIZES]
    fig, ax = plt.subplots(figsize=(11, 5), layout='constrained')
    ax.set_xscale('log', base=2)
    ax.set_xticks(SIZES, labels=SIZES)
    ax.set_xlim(SIZES[0] / 1.38, SIZES[-1] * 1.38)
    ax.set_ylim(0, 600)
    ax.set_xlabel(label, labelpad=11)
    ax.set_ylabel('Среднее время, мс', labelpad=12)
    ax.grid(axis='y', color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[['top', 'right']].set_visible(False)
    ax.spines[['left', 'bottom']].set_color('#A9BBC9')
    ax.tick_params(length=0, pad=7, colors=MUTED)
    ax.plot(SIZES, times, color=color, linewidth=2.2, marker='o', markersize=7, markeredgecolor='white')
    best = min(values, key=values.get)
    ax.scatter(best, values[best], s=85, color=ACCENT, edgecolor='white', linewidth=1.4, zorder=3)
    for x, y in zip(SIZES, times):
        offset = (10, 6) if x < 8 else (4, 12) if x == 8 else (0, 9)
        ax.annotate(number(y), (x, y), xytext=offset,
                    textcoords='offset points', ha='left' if x < 8 else 'center',
                    color=ACCENT if x == best else INK, fontsize=11,
                    bbox=dict(facecolor='white', edgecolor='none', pad=0.6))
    save(fig, target)


def heatmap(rows):
    times = np.full((len(SIZES), len(SIZES)), np.nan)
    for row in rows:
        if row['target'] == 'task-9-mpi-openmp':
            p = SIZES.index(int(row['processes']))
            t = SIZES.index(int(row['threads']))
            times[t, p] = float(row['mean_ms'])

    # Узкие интервалы около минимума показывают различия между быстрыми парами.
    limits = [0, 50, 52, 55, 60, 70, 100, 150, 300, 550]
    palette = ListedColormap(['#073456', '#105381', '#137695', '#55ACB5', '#A0D4C7',
                              '#D8E9C0', '#F6E1A3', '#F6B674', '#ED865F'])
    norm = BoundaryNorm(limits, palette.N)
    fig = plt.figure(figsize=(11, 7.1))
    ax = fig.add_axes([0.10, 0.12, 0.74, 0.85])
    cells = ax.pcolormesh(times, cmap=palette, norm=norm, edgecolors='white', linewidth=1.6)
    centers = np.arange(len(SIZES)) + 0.5
    ax.set_xticks(centers, labels=SIZES)
    ax.set_yticks(centers, labels=SIZES)
    ax.set_xlabel('Число процессов MPI', labelpad=12)
    ax.set_ylabel('Число потоков OpenMP на процесс', labelpad=12)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=MUTED)

    for (t, p), value in np.ndenumerate(times):
        if np.isfinite(value):
            ax.text(p + 0.5, t + 0.5, number(value), ha='center', va='center',
                    color='white' if value < 55 else '#09283C', fontsize=10)
    t, p = np.unravel_index(np.nanargmin(times), times.shape)
    ax.add_patch(Rectangle((p + 0.04, t + 0.05), 0.92, 0.9, fill=False, edgecolor='#FFCA55', linewidth=2.6))
    scale = fig.colorbar(cells, cax=fig.add_axes([0.87, 0.12, 0.022, 0.85]), ticks=limits, spacing='uniform')
    scale.outline.set_visible(False)
    scale.ax.tick_params(length=0, pad=6, labelcolor=MUTED)
    scale.set_label('Среднее время, мс', labelpad=9)
    save(fig, 'task-9-mpi-openmp')


def metal_heatmap(rows):
    samples = {(int(r['groups']), int(r['threads'])): float(r['mean_ms'])
               for r in rows if r['target'] == 'task-9-metal'}
    groups = sorted({g for g, t in samples})
    threads = sorted({t for g, t in samples})
    times = np.array([[samples[g, t] for g in groups] for t in threads])

    limits = [5, 5.4, 5.8, 6.3, 7, 8, 10, 15, 25, 50, 100, 200, 500, 1000, 3000]
    palette = ListedColormap(['#073456', '#105381', '#137695', '#4099AD', '#6BBABD',
                              '#98D1C9', '#BEE2C8', '#DFECC2', '#F3E9B1', '#F8D593',
                              '#F7BB77', '#F39D62', '#EC8153', '#E5694D'])
    norm = BoundaryNorm(limits, palette.N)
    fig = plt.figure(figsize=(15, 6.4))
    ax = fig.add_axes([0.067, 0.13, 0.833, 0.84])
    cells = ax.pcolormesh(times, cmap=palette, norm=norm, edgecolors='white', linewidth=1.6)
    ax.set_xticks(np.arange(len(groups)) + 0.5, labels=groups)
    ax.set_yticks(np.arange(len(threads)) + 0.5, labels=threads)
    ax.set_xlabel('Число групп', labelpad=12, fontsize=14)
    ax.set_ylabel('Число потоков в группе', labelpad=12, fontsize=14)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=MUTED, labelsize=12)

    for (t, g), value in np.ndenumerate(times):
        ax.text(g + 0.5, t + 0.5, number(value), ha='center', va='center',
                color='white' if value < 6.3 else '#09283C',
                fontsize=10 if value >= 1000 else 11 if value >= 100 else 12)
    t, g = np.unravel_index(times.argmin(), times.shape)
    ax.add_patch(Rectangle((g + 0.04, t + 0.05), 0.92, 0.9, fill=False, edgecolor='#FFCA55', linewidth=2.6))
    scale = fig.colorbar(cells, cax=fig.add_axes([0.916, 0.13, 0.017, 0.84]), ticks=limits, spacing='uniform')
    scale.outline.set_visible(False)
    scale.set_ticklabels([str(x).replace('.', ',') for x in limits])
    scale.ax.tick_params(length=0, pad=5, labelcolor=MUTED)
    scale.set_label('Среднее время, мс', labelpad=8, fontsize=13)
    save(fig, 'task-9-metal')


def save(fig, target):
    path = OUTPUT / f'{target}.png'
    fig.savefig(path, dpi=220)
    plt.close(fig)
    print(path)


if __name__ == '__main__':
    OUTPUT.mkdir(exist_ok=True)
    with SOURCE.open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    plt.rcParams.update({'font.size': 11, 'axes.labelsize': 12, 'axes.labelcolor': INK, 'text.color': INK})
    timing(rows, 'task-9-openmp', 'threads', 'Число потоков OpenMP', '#185794')
    timing(rows, 'task-9-mpi', 'processes', 'Число процессов MPI', '#B44E1C')
    heatmap(rows)
    metal_heatmap(rows)
