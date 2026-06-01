import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from matplotlib.transforms import Affine2D
import matplotlib.colors as mcolors
import matplotlib.patheffects as pe
import matplotlib.ticker as ticker
import os

plt.rc("text", usetex=True)
plt.rc("font", family="serif")


import matplotlib

matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42


def plot_av_metric_per_agents(
    ax,
    scenario,
    metric,
    processed_results,
    legend,
    metric_disp_name,
    units,
    colors,
    markers,
    line_styles,
    leg_pos="upper right",
    show_metric_title = True,
    show_title = True,
    show_legend = True,
    show_y_label = True,
    show_std=False
):
    
    title = rf"\textbf{{{metric_disp_name} (\texttt{{{scenario}}})}}" if show_metric_title else rf"\textbf{{\texttt{{{scenario}}}}}"
    if show_title:
        ax.set_title(
            title,
            fontsize=46,
            fontweight="bold",
            pad=10,
        )
    real_legend = []
    x_steps = []
    plots_leg = []
    for alg, new_df in enumerate(processed_results):
        x_steps = new_df.index.to_list()
        agents_from = min(x_steps)
        agents_to = max(x_steps)

        trans1 = Affine2D().translate((alg - 1) / 10, 0.0) + ax.transData
        p1 = ax.plot(
            x_steps,
            new_df[metric],
            lw=5,
            linestyle=line_styles[alg],
            color=colors[alg],
            transform=trans1,
            # marker=markers[alg],
            markersize=0,
            path_effects=[ pe.Stroke(linewidth=7, foreground="black"), pe.Normal()],
        )
        p1 = ax.plot(
            x_steps,
            new_df[metric],
            lw=0,
            linestyle="",
            color=colors[alg],
            transform=trans1,
            marker=markers[alg],
            markersize=15,
            path_effects=[ pe.Stroke(linewidth=3, foreground="black"), pe.Normal()],
        )

        if show_std:
            lower_error = new_df[f"{metric}_std"]
            upper_error = new_df[f"{metric}_std"]
            error = [lower_error, upper_error]

            p3 = ax.errorbar(
                x_steps,
                new_df[metric],
                error,
                fmt=markers[alg],
                markersize=10,
                capsize=5,
                capthick=3,
                lw=2,
                color=colors[alg],
                transform=trans1,
            )
            ax.fill_between(
                x_steps,
                new_df[metric] - new_df[f"{metric}_std"],
                new_df[metric] + new_df[f"{metric}_std"],
                alpha=0.3,
                color=colors[alg],
                transform=trans1,
            )

            p2 = ax.fill(np.NaN, np.NaN, color=colors[alg], alpha=0.5, linewidth=0)

        real_legend.append(legend[alg])
        # plots_leg.append((p1[0], p2[0], p3[0]))
        plots_leg.append(p1[0])

    if show_y_label:
        ax.set_ylabel(f"{metric_disp_name}, {units}", fontsize=44)
    ax.set_xlabel("Number of agents", fontsize=44)
    # ax.legend(plots_leg, makespan_legend, fontsize=24, bbox_to_anchor=(1.04, 1.0))
    if show_legend:
        ax.legend(
            plots_leg, real_legend, fontsize=34, framealpha=0.95, loc=leg_pos, ncol=1
        )
    
    ax.xaxis.set_ticks(x_steps)

    formatter = ticker.ScalarFormatter(useMathText=True) # Enables LaTeX-style 10^n
    formatter.set_scientific(True)
    # formatter.set_powerlimits((-2, 2)) # Use sci notation for values outside [0.01, 100]

    ax.yaxis.set_major_formatter(formatter)

    # plt.ticklabel_format(axis='y', style='sci', scilimits=(0,0))


    # ax.set_xlim((agents_from - 1, agents_to + 1))
    ax.grid(True)
    ax.tick_params(axis='both', which='major', labelsize=44)
    ax.tick_params(axis='both', which='minor', labelsize=44)
    ax.tick_params(axis='y', pad=15)
    ax.yaxis.get_offset_text().set_fontsize(44)

    print(ax.yaxis.get_offset_text())
    # ax.tick_params(axis='y', which='minor', style='sci')

