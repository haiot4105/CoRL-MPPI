import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from matplotlib.transforms import Affine2D
import matplotlib.colors as mcolors
import matplotlib.patheffects as pe
import os

plt.rc('text', usetex=True)
plt.rc('font', family='serif')



import matplotlib
matplotlib.rcParams['pdf.fonttype'] = 42
matplotlib.rcParams['ps.fonttype'] = 42

def plot_av_metric_per_agents(
    scenario,
    metric,
    processed_results,
    legend,
    metric_disp_name,
    units,
    colors,
    markers,
    path,
    leg_pos="upper right",
):
    fig, ax = plt.subplots(figsize=(11, 10))
    ax.set_title(
        rf"\textbf{{{metric_disp_name} (\texttt{{{scenario}}})}}",
        fontsize=46,
        fontweight="bold",
        pad=10,
    )
    makespan_legend = []
    

    plots_leg = []
    for alg, new_df in enumerate(processed_results):
        x_steps = new_df.index.to_list()  
        agents_from = min(x_steps)
        agents_to = max(x_steps)

        trans1 = Affine2D().translate((alg - 1) / 10, 0.0) + ax.transData
        p1 = ax.plot(
            x_steps,
            new_df[metric],
            lw=10,
            linestyle="-",
            color=colors[alg],
            transform=trans1,
            marker=markers[alg],
            markersize=18,
            path_effects=[pe.Stroke(linewidth=5, foreground="black"), pe.Normal()],
        )

        lower_error = new_df[f"{metric}_std"]
        upper_error = new_df[f"{metric}_std"]
        error = [lower_error, upper_error]

        # p3 = ax.errorbar(
        #     x_steps,
        #     new_df[metric],
        #     error,
        #     fmt=MARKERS[alg],
        #     markersize=10,
        #     capsize=5,
        #     capthick=3,
        #     lw=2,
        #     color=COLORS[alg],
        #     transform=trans1,
        # )
        # ax.fill_between(
        #     x_steps,
        #     new_df[metric] - new_df[f"{metric}_std"],
        #     new_df[metric] + new_df[f"{metric}_std"],
        #     alpha=0.3,
        #     color=COLORS[alg],
        #     transform=trans1,
        # )

        # p2 = ax.fill(np.NaN, np.NaN, color=COLORS[alg], alpha=0.5, linewidth=0)
        makespan_legend.append(legend[alg])
        # plots_leg.append((p1[0], p2[0], p3[0]))

        plots_leg.append(p1[0])

    ax.set_ylabel(f"{metric_disp_name}, {units}", fontsize=44)
    ax.set_xlabel("Number of agents", fontsize=44)
    # ax.legend(plots_leg, makespan_legend, fontsize=24, bbox_to_anchor=(1.04, 1.0))
    ax.legend(
        plots_leg, makespan_legend, fontsize=34, framealpha=0.95, loc=leg_pos, ncol=1
    )
    # ax.xaxis.set_ticks(x_steps)
    # ax.set_xlim((agents_from - 1, agents_to + 1))
    ax.grid(True)
    plt.xticks(fontsize=44)
    plt.yticks(fontsize=44)
    fig.tight_layout()
    img_path = os.path.join(path, f"{metric}_{scenario.lower()}.pdf")
    plt.savefig(img_path, dpi=300)
    return fig, ax


