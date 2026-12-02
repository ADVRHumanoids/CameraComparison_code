"""Generate the four-panel graphical abstract from the recording summary."""
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
LABEL = {'rsi': 'D435i', 'rsf': 'D435f', 'zedx': 'ZED X', 'zedxm': 'ZED X Mini'}
palette = plt.get_cmap('tab20').colors
COLOUR = {'rsf': palette[0], 'rsi': palette[2], 'zedx': palette[4], 'zedxm': palette[6]}
STYLE = {'font.family': 'serif', 'font.serif': ['Liberation Serif', 'DejaVu Serif'],
         'font.size': 9, 'axes.titlesize': 10, 'legend.fontsize': 8, 'axes.labelsize': 9}

summary = pd.read_csv(ROOT / 'paper_reproduction/results/analysis/derived/tables/recording_summary.csv')
data = summary[summary.camera.isin(['rsi', 'rsf']) | summary['mode'].eq('neural_plus')].copy()
metrics = [('bias_m', 'Bias [mm]'),
           ('spatial_sd_m', 'Spatial standard deviation [mm]'),
           ('rmse_m', 'Root mean square error [mm]'),
           ('pixel_temporal_rms_m', 'Pixel temporal RMS [mm]')]
plt.rcParams.update(STYLE)
fig, axes = plt.subplots(2, 2, figsize=(7.1, 5), layout='constrained')
for ax, (metric, label) in zip(axes.flat, metrics):
    for camera in LABEL:
        groups = data[data.camera.eq(camera)].groupby('distance_m')[metric]
        assert all(len(group) == 4 for _, group in groups)
        values = groups.agg(['min', 'median', 'max']) * 1000
        ax.fill_between(values.index, values['min'], values['max'], color=COLOUR[camera], alpha=.12, linewidth=0)
        ax.plot(values.index, values['median'], color=COLOUR[camera], marker='o', lw=1.2, ms=3, label=LABEL[camera])
    ax.set(xlabel='Reference distance (m)', ylabel=label, xticks=[.4, 1., 1.8, 2.6, 3.])
    if metric != 'bias_m':
        ax.set_ylim(bottom=0)
    ax.grid(alpha=.25, linewidth=.5)
    ax.set_axisbelow(True)
axes.flat[0].legend(fontsize=8, ncol=2, loc='upper left')
out = ROOT / 'paper_reproduction/results/figures'
out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / 'graphical_abstract.pdf', bbox_inches='tight')
fig.savefig(out / 'graphical_abstract.png', dpi=220, bbox_inches='tight')
