from typing import List, Optional
import drawsvg as draw
import numpy as np
import numpy.typing as npt
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from matplotlib.patches import Circle

from manavlib.common.params import ExperimentParams, BaseAgentParams



OUTLINE_COLORS = [
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#8c564b",
    "#e377c2",
    "#7f7f7f",
    "#bcbd22",
    "#17becf",
]
FILL_COLORS = [
    "#1f77b4c8",
    "#ff7f0ec8",
    "#2ca02cc8",
    "#d62728c8",
    "#9467bdc8",
    "#8c564bc8",
    "#e377c2c8",
    "#7f7f7fc8",
    "#bcbd22c8",
    "#17becfc8",
]

TRACE_COLORS = [
    "#1f76b470",
    "#ff7f0e70",
    "#2ca02c70",
    "#d6272870",
    "#9467bd70",
    "#8c564b70",
    "#e377c270",
    "#7f7f7f70",
    "#bcbd2270",
    "#17becf70",
]


def _create_star(cx: float, cy: float, r: float, color: str, stroke_width: float | int = 1):
    """
    Create a star-shaped polygon for SVG rendering.

    Parameters
    ----------
    cx : float
        X-coordinate of the center of the star.
    cy : float
        Y-coordinate of the center of the star.
    r : float
        Outer radius of the star.
    color : str
        Fill and stroke color of the star in hex format (e.g., "#ff0000").
    stroke_width : float, optional
        Width of the star outline stroke. Default is 1.

    Returns
    -------
    draw.Lines
        A drawable SVG polygon object.
    """
    points = []
    for i in range(10):
        angle = np.pi / 5 * i
        radius = r if i % 2 == 0 else r * 0.4
        x = cx + radius * np.sin(angle)
        y = cy - radius * np.cos(angle)
        points.append((x, y))
    return draw.Lines(
        *[coord for pt in points for coord in pt],
        close=True,
        fill=color,
        stroke=color,
        stroke_width=stroke_width,
    )


def create_image(
    steps_log: npt.NDArray,
    goal_states: npt.NDArray,
    exp_params: ExperimentParams,
    agents_params: List[BaseAgentParams],
    dpi: int = 300,
    show_y: bool = True,
    show_vel: bool = True,
    title: Optional[str] = None,
) -> Figure:
    """
    Create a matplotlib figure visualizing multi-agent trajectories, goals, and optionally speed over time.

    Parameters
    ----------
    steps_log : np.ndarray
        A 3D array of shape (steps, agents, 2+) containing the trajectory data for each agent at each time step.
        The first two values per agent must correspond to (x, y) positions.
    goal_states : np.ndarray
        A 2D array of shape (agents, 2+) representing the goal states for each agent.
    exp_params : ExperimentParams
        An object with experiment parameters, including `timestep`, representing the time delta between steps.
    agents_params : List[BaseAgentParams]
        A list of agents' parameters objects.
    dpi : int, optional
        Resolution of the output figure in dots per inch. Default is 300.
    show_y : bool, optional
        If True, show Y-axis labels on the trajectory plot. Default is True.
    show_vel : bool, optional
        If True, include a subplot showing average velocities over time. Default is True.
    title: str, optional
        Title to show
    Returns
    -------
    matplotlib.figure.Figure
        The generated matplotlib figure object containing the visualizations.
    """
    if show_vel:
        fig, axes = plt.subplots(
            nrows=2,
            ncols=1,
            gridspec_kw={"height_ratios": [6, 2]},
            figsize=(10, 8 / 6 * 10),
            dpi=dpi,
        )
        ax = axes[0]
        ax2 = axes[1]
    else:
        fig, ax = plt.subplots(figsize=(10, 10), dpi=dpi)
        ax2 = None

    ax.axis("equal")
    ax.grid(True)
    outline_colors = OUTLINE_COLORS[:5]
    fill_colors = FILL_COLORS[:5]
    trace_colors = TRACE_COLORS[:5]

    steps_num = steps_log.shape[0]
    agents_num = steps_log.shape[1]
    dt = exp_params.timestep

    for a in range(agents_num):
        circle = Circle(
            tuple(steps_log[-1, a, 0:2]),
            agents_params[a].size,
            fc=fill_colors[a % len(fill_colors)],
            ec=outline_colors[a % len(outline_colors)],
            lw=2,
            zorder=10,
        )
        ax.add_patch(circle)

    for a in range(agents_num):
        ax.plot(
            steps_log[:, a, 0],
            steps_log[:, a, 1],
            lw=4,
            color=trace_colors[a % len(trace_colors)],
            zorder=9,
        )

    for a in range(agents_num):
        ax.plot(
            [goal_states[a, 0]],
            [goal_states[a, 1]],
            markersize=15,
            color=outline_colors[a % len(outline_colors)],
            marker="*",
        )

    velocities = []
    all_velocities = []
    for step in range(len(steps_log) - 1):
        curr_avg_vel = 0
        for a in range(agents_num):
            curr_avg_vel += (
                np.linalg.norm(steps_log[step + 1, a, 0:2] - steps_log[step, a, 0:2])
                / dt
            )
            all_velocities.append(
                np.linalg.norm(steps_log[step + 1, a, 0:2] - steps_log[step, a, 0:2])
                / dt
            )

        curr_avg_vel /= agents_num
        velocities.append(curr_avg_vel)
    if show_y:
        ax.set_ylabel("Y", fontsize=18)
    ax.set_xlabel("X", fontsize=18)
    ax.tick_params(axis="both", labelsize=16)

    if show_vel:
        assert ax2 is not None
        time = np.linspace(0, (len(steps_log) - 1) * dt, (len(steps_log) - 1))
        ax2.plot(time, velocities, lw=4)
        mean_vel = np.array(all_velocities).mean()
        ax2.axhline(mean_vel, c="tab:red", lw=4)

        max_vel = max(1.0, max(velocities))
        ax2.set_ylim((0, max_vel + 0.1 * max_vel))
        ax2.set_xlim((0, (len(steps_log) - 1) * dt))
        ax2.yaxis.set_ticks(np.arange(0, max_vel + 0.1 * max_vel, 0.2))
        time_tick = (
            1.0 if (len(steps_log) - 1) * dt < 10 else (len(steps_log) - 1) * dt / 10
        )

        ax2.xaxis.set_ticks(np.arange(0, len(steps_log) * dt, time_tick))
        ax2.legend(
            ["Avg speed (all agents, by step)", "Avg speed (all agents, total)"],
            loc="lower left",
            fontsize=16,
        )
        ax2.grid(linestyle=":")
        if show_y:
            ax2.set_ylabel("Speed, m/s", fontsize=18)
        ax2.set_xlabel("Time, s", fontsize=18)
        ax2.tick_params(axis="both", labelsize=16)

    if title is not None:
        fig.suptitle(title, fontsize=26)

    fig.tight_layout()

    return fig


def create_animation(
    steps_log, goal_states, agents_params, exp_params, scale, show_trace=True
):
    dt = exp_params.timestep
    agents_num = steps_log.shape[1]
    steps = steps_log.shape[0]
    sizes = [agents_params[a].size for a in range(agents_num)]
    max_r = max(sizes)

    min_x = np.min(steps_log[:, :, 0]) - 2 * max_r
    min_y = np.min(steps_log[:, :, 1]) - 2 * max_r
    max_x = np.max(steps_log[:, :, 0]) + 2 * max_r
    max_y = np.max(steps_log[:, :, 1]) + 2 * max_r

    anim_log_np = steps_log - np.array([min_x, min_y, 0, 0, 0])
    anim_goal_states = goal_states - np.array([min_x, min_y, 0, 0, 0])
    width = (max_x - min_x) * scale
    height = (max_y - min_y) * scale

    outline_colors = OUTLINE_COLORS[:5]
    fill_colors = FILL_COLORS[:5]
    trace_colors = TRACE_COLORS[:5]

    d = draw.Drawing(
        width,
        height,
        origin=(0, 0),
        display_inline=True,
        animation_config=draw.types.SyncedAnimationConfig(
            duration=steps * dt,
            show_playback_progress=False,
            show_playback_controls=False,
        ),
    )
    d.append(draw.Rectangle(0, 0, width, height, fill="#fff"))

    grid_step = scale * 2.5
    x_grid = np.arange(min_x * scale, width, grid_step)
    y_grid = np.arange(min_y * scale, height, grid_step)

    for x in x_grid:
        d.append(draw.Line(x, 0, x, height, stroke="lightgray", stroke_width=1))
    for y in y_grid:
        d.append(draw.Line(0, y, width, y, stroke="lightgray", stroke_width=1))

    for a in range(agents_num):
        target = anim_goal_states[a, 0:2] * scale
        target[1] = height - target[1]
        star = _create_star(
            target[0],
            target[1],
            r=scale * 0.2,
            color=outline_colors[a % len(outline_colors)],
            stroke_width=scale * 0.03,
        )
        d.append(star)

    for a in range(agents_num):
        traj = (anim_log_np[:, a, 0:2]) * scale
        traj[:, 1] = height - traj[:, 1]

        if show_trace:
            for i in range(0, steps, 3):
                x, y = traj[i]
                r = agents_params[a].size * scale
                circle_trace = draw.Circle(
                    x, y, r, fill=trace_colors[a % len(trace_colors)], opacity=0
                )
                t0 = i * dt
                circle_trace.append_anim(
                    draw.Animate(
                        attributeName="opacity",
                        values="0;1;0",
                        keyTimes=f"0;{t0/(steps*dt)};1",
                        begin=0,
                        dur=f"{steps*dt}s",
                        repeatCount="indefinite",
                        calcMode="discrete",
                    )
                )
                d.append(circle_trace)

        cx0, cy0 = traj[0]
        r = agents_params[a].size * scale
        circle = draw.Circle(
            cx0,
            cy0,
            r,
            fill=fill_colors[a % len(fill_colors)],
            stroke=outline_colors[a % len(outline_colors)],
            stroke_width=scale * 0.05,
        )
        key_times = [str(i / (len(traj) - 1)) for i in range(len(traj))]
        values_x = ";".join([str(pos[0]) for pos in traj])
        values_y = ";".join([str(pos[1]) for pos in traj])
        dur = f"{steps * dt}s"
        circle.append_anim(
            draw.Animate(
                "cx",
                dur=dur,
                values=values_x,
                keyTimes=";".join(key_times),
                repeatCount="indefinite",
            )
        )
        circle.append_anim(
            draw.Animate(
                "cy",
                dur=dur,
                values=values_y,
                keyTimes=";".join(key_times),
                repeatCount="indefinite",
            )
        )
        d.append(circle)
    return d


OUTLINE_COLORS = [
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#8c564b",
    "#e377c2",
    "#7f7f7f",
    "#bcbd22",
    "#17becf",
]
FILL_COLORS = [
    "#1f77b4c8",
    "#ff7f0ec8",
    "#2ca02cc8",
    "#d62728c8",
    "#9467bdc8",
    "#8c564bc8",
    "#e377c2c8",
    "#7f7f7fc8",
    "#bcbd22c8",
    "#17becfc8",
]

TRACE_COLORS = [
    "#1f76b470",
    "#ff7f0e70",
    "#2ca02c70",
    "#d6272870",
    "#9467bd70",
    "#8c564b70",
    "#e377c270",
    "#7f7f7f70",
    "#bcbd2270",
    "#17becf70",
]


def create_animation_mppi(
    steps_log,
    goal_states,
    agents_params,
    exp_params,
    scale,
    mppi_trajs=None,
    traj_batch_skip=10,
    traj_dt_skip=1,
    show_trace=True,
    agents_set={0},
):
    dt = exp_params.timestep
    agents_num = steps_log.shape[1]
    steps = steps_log.shape[0]
    sizes = [agents_params[a].size for a in range(agents_num)]
    max_r = max(sizes)

    min_x = np.min(steps_log[:, :, 0]) - 2 * max_r
    min_y = np.min(steps_log[:, :, 1]) - 2 * max_r
    max_x = np.max(steps_log[:, :, 0]) + 2 * max_r
    max_y = np.max(steps_log[:, :, 1]) + 2 * max_r

    anim_log_np = steps_log - np.array([min_x, min_y, 0, 0, 0])
    anim_mppi_trajs = None
    if mppi_trajs is not None:
        anim_mppi_trajs = mppi_trajs - np.array([min_x, min_y])


    anim_goal_states = goal_states - np.array([min_x, min_y, 0, 0, 0])
    width = max_x - min_x
    height = max_y - min_y

    outline_colors = OUTLINE_COLORS[:5]
    fill_colors = FILL_COLORS[:5]
    trace_colors = TRACE_COLORS[:5]

    d = draw.Drawing(
        width,
        height,
        origin=(0, 0),
        display_inline=True,
        animation_config=draw.types.SyncedAnimationConfig(
            duration=steps * dt,
            show_playback_progress=False,
            show_playback_controls=False,
        ),
    )
    d.append(draw.Rectangle(0, 0, width, height, fill="#fff"))
    grid_step = 2.5
    x_grid = np.arange(-min_x, width, grid_step)
    y_grid = np.arange(-min_y, height, grid_step)

    for x in x_grid:
        d.append(draw.Line(x, 0, x, height, stroke="lightgray", stroke_width=0.03))
    for y in y_grid:
        d.append(draw.Line(0, y, width, y, stroke="lightgray", stroke_width=0.03))

    for a in range(agents_num):
        target = anim_goal_states[a, 0:2]
        target[1] = height - target[1]
        star = _create_star(
            target[0],
            target[1],
            r=0.2,
            color=outline_colors[a % len(outline_colors)],
            stroke_width=0.03,
        )
        d.append(star)

    if anim_mppi_trajs is not None and len(agents_set) > 0:

        for t in range(0, steps, 1):
            if t >= len(anim_mppi_trajs):
                break

            group = draw.Group()

            for a in agents_set:
                if a >= len(anim_mppi_trajs[t]):
                    continue
                traj_bundle = anim_mppi_trajs[t, a]
                for k in range(1, traj_bundle.shape[0], traj_batch_skip):
                    traj = traj_bundle[k]
                    traj[:, 1] = height - traj[:, 1]
                    line_coord = list(traj[::traj_dt_skip, :2].flatten())
                    line = draw.Lines(
                        *line_coord,
                        close=False,
                        fill="none",
                        stroke=outline_colors[a % len(outline_colors)],
                        stroke_width=0.05,
                    )

                    group.append(line)

                traj = traj_bundle[0]
                traj[:, 1] = height - traj[:, 1]
                line_coord = list(traj[::traj_dt_skip, :2].flatten())
                line = draw.Lines(
                    *line_coord,
                    close=False,
                    fill="none",
                    stroke="#ff0000",
                    stroke_width=0.05,
                )

                group.append(line)

            t0 = t * dt
            t1 = (t + 1) * dt
            group.append_anim(
                draw.Animate(
                    attributeName="opacity",
                    values="0;1;0",
                    keyTimes=f"0;{t0/(steps*dt)};{t1/(steps*dt)}",
                    begin=0,
                    dur=f"{steps*dt}s",
                    repeatCount="indefinite",
                    calcMode="discrete",
                )
            )
            d.append(group)

    for a in range(agents_num):
        traj = anim_log_np[:, a, 0:2]

        traj[:, 1] = height - traj[:, 1]

        if show_trace:
            for i in range(0, steps, 3):
                x, y = traj[i]
                r = agents_params[a].size

                circle_center = draw.Circle(
                    x, y, r, fill=trace_colors[a % len(trace_colors)], opacity=0
                )
                t0 = i * dt
                circle_center.append_anim(
                    draw.Animate(
                        attributeName="opacity",
                        values="0;1;0",
                        keyTimes=f"0;{t0/(steps*dt)};1",
                        begin=0,
                        dur=f"{steps*dt}s",
                        repeatCount="indefinite",
                        calcMode="discrete",
                    )
                )
                d.append(circle_center)

        cx0, cy0 = traj[0]
        r = agents_params[a].size

        circle = draw.Circle(
            cx0,
            cy0,
            r,
            fill=fill_colors[a % len(fill_colors)],
            stroke=outline_colors[a % len(outline_colors)],
            stroke_width=0.05,
        )
        key_times = [str(i / (len(traj) - 1)) for i in range(len(traj))]
        values_x = ";".join([str(pos[0]) for pos in traj])
        values_y = ";".join([str(pos[1]) for pos in traj])
        dur = f"{steps * dt}s"
        circle.append_anim(
            draw.Animate(
                "cx",
                dur=dur,
                values=values_x,
                keyTimes=";".join(key_times),
                repeatCount="indefinite",
            )
        )
        circle.append_anim(
            draw.Animate(
                "cy",
                dur=dur,
                values=values_y,
                keyTimes=";".join(key_times),
                repeatCount="indefinite",
            )
        )
        d.append(circle)
        d.set_pixel_scale(scale)
    return d