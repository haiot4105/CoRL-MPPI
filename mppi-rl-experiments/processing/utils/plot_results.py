import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from matplotlib.ticker import FormatStrFormatter
from matplotlib.transforms import Affine2D
import matplotlib.colors as mcolors
import matplotlib.patheffects as pe
import matplotlib.ticker as ticker
import os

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

    title = (
        f"{metric_disp_name} ({scenario})"
        if show_metric_title
        else scenario
    )


    if show_title:
        ax.set_title(
            title,
            fontsize=48,
            fontweight="bold",
            fontfamily="JetBrainsMono NFM",
            color="#000000",
            pad=20,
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
            lw=4,
            linestyle=line_styles[alg],
            color=colors[alg],
            transform=trans1,
            # marker=markers[alg],
            markersize=0,
            path_effects=[ pe.Stroke(linewidth=5, foreground="black"), pe.Normal()],
            zorder=9,
        )
        p1 = ax.plot(
            x_steps,
            new_df[metric],
            lw=0,
            linestyle="",
            color=colors[alg],
            transform=trans1,
            marker=markers[alg],
            markersize=13,
            path_effects=[ pe.Stroke(linewidth=3, foreground="black"), pe.Normal()],
            zorder=10,
        )

        if show_std:
            lower_error = new_df[f"{metric}_ci95"]
            upper_error = new_df[f"{metric}_ci95"]
            error = [lower_error, upper_error]

            # p3 = ax.errorbar(
            #     x_steps,
            #     new_df[metric],
            #     error,
            #     fmt=markers[alg],
            #     markersize=10,
            #     capsize=5,
            #     capthick=3,
            #     lw=2,
            #     color=colors[alg],
            #     transform=trans1,
            #     zorder=1
            # )
            ax.fill_between(
                x_steps,
                new_df[metric] - new_df[f"{metric}_ci95"],
                new_df[metric] + new_df[f"{metric}_ci95"],
                alpha=0.4,
                color=colors[alg],
                transform=trans1,
            )

            p2 = ax.fill(np.nan, np.nan, color=colors[alg], alpha=0.5, linewidth=0)

        real_legend.append(legend[alg])
        # plots_leg.append((p1[0], p2[0], p3[0]))
        plots_leg.append(p1[0])

    if show_y_label:
        ax.set_ylabel(
            f"{metric_disp_name}, {units}",
            fontsize=44,
            labelpad=20,
            fontfamily="JetBrainsMono NFM",
            fontweight="normal",
        )
    ax.set_xlabel(
        "Number of agents",
        fontsize=44,
        labelpad=20,
        fontfamily="JetBrainsMono NFM",
        fontweight="normal",
    )
    # ax.legend(plots_leg, makespan_legend, fontsize=24, bbox_to_anchor=(1.04, 1.0))
    if show_legend:
        ax.legend(
            plots_leg, real_legend, fontsize=34, framealpha=0.95, loc=leg_pos, ncol=1
        )

    ax.xaxis.set_ticks(x_steps)
    # ax.ticklabel_format(axis='y', style='sci', scilimits=(0, 0))
    # ax.yaxis.set_major_formatter(FormatStrFormatter('%.5f'))

    # ax.set_xlim((agents_from - 1, agents_to + 1))
    ax.grid(True)
    ax.tick_params(axis='both', which='major', labelsize=44)
    ax.tick_params(axis='both', which='minor', labelsize=44)
    # ax.tick_params(axis='y', pad=5)
    ax.yaxis.get_offset_text().set_fontsize(40)


    # print(ax.yaxis.get_offset_text())
    # ax.tick_params(axis='y', which='minor', style='sci')

