import numpy as np
import drawsvg as draw
from copy import deepcopy
from manavlib.common.params import BaseAgentParams
from mppi_rl.params import CarLikeAgentParams, UncertaintyCarLikeAgentParams

from typing import List
import cv2
import cairosvg
import imageio.v2 as imageio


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


def _create_star(
    cx: float, cy: float, r: float, color: str, stroke_width: int | float = 1
):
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
        opacity=1.0,
    )


def _create_car_patch(
    cx: float,
    cy: float,
    heading: float,
    agent_params: CarLikeAgentParams | UncertaintyCarLikeAgentParams,
    height_units: float,
    fill_color: str,
    outline_thickness_units: float,
):
    width = float(agent_params.width)
    length = float(agent_params.length)
    wheel_base = float(agent_params.wheel_base)

    if width <= 0.0 or length <= 0.0:
        return draw.Circle(
            cx,
            height_units - cy,
            max(agent_params.size, 1e-3),
            fill=fill_color,
            stroke="black",
            stroke_width=outline_thickness_units,
            opacity=1.0,
        )

    overhang = max(0.0, 0.5 * (length - wheel_base))
    rear_offset = min(length, overhang if wheel_base > 0.0 else 0.5 * length)
    # print(rear_offset)
    cos_h = np.cos(heading, dtype=np.float64)
    sin_h = np.sin(heading, dtype=np.float64)
    rotation = np.array([[cos_h, -sin_h], [sin_h, cos_h]], dtype=np.float64)

    def _project(points: np.ndarray) -> list[float]:
        world_points = points @ rotation.T + np.array([cx, cy], dtype=np.float64)
        return [
            coord
            for x, y in world_points
            for coord in (float(x), float(height_units - y))
        ]

    rear_x = -rear_offset
    front_x = length - rear_offset
    # body_points = np.array(
    #     [
    #         [rear_x, -0.26 * width],
    #         [rear_x + 0.06 * length, -0.42 * width],
    #         [rear_x + 0.18 * length, -0.5 * width],
    #         [front_x - 0.16 * length, -0.5 * width],
    #         [front_x - 0.05 * length, -0.44 * width],
    #         [front_x, -0.28 * width],
    #         [front_x, 0.28 * width],
    #         [front_x - 0.05 * length, 0.44 * width],
    #         [front_x - 0.16 * length, 0.5 * width],
    #         [rear_x + 0.18 * length, 0.5 * width],
    #         [rear_x + 0.06 * length, 0.42 * width],
    #         [rear_x, 0.26 * width],
    #     ],
    #     dtype=np.float64,
    # )

    body_points = np.array(
        [
            [rear_x, -0.5 * width],
            [front_x, -0.5 * width],
            [front_x, 0.5 * width],
            [rear_x, 0.5 * width],
        ],
        dtype=np.float64,
    )
    arrow_base_x = front_x + 0.02 * length
    arrow_tip_x = front_x + 0.18 * length
    arrow_half_width = 0.12 * width
    arrow_head_points = np.array(
        [
            [arrow_base_x, -arrow_half_width],
            [arrow_tip_x, 0.0],
            [arrow_base_x, arrow_half_width],
        ],
        dtype=np.float64,
    )
    arrow_shaft_points = np.array(
        [
            [front_x - 0.2 * length, 0.0],
            [arrow_tip_x - 0.2 * length, 0.0],
        ],
        dtype=np.float64,
    )

    group = draw.Group(opacity=1.0)
    group.append(
        draw.Lines(
            *_project(body_points),
            close=True,
            fill=fill_color,
            stroke="black",
            stroke_width=outline_thickness_units,
            opacity=1.0,
            stroke_linejoin="round",
        )
    )
    group.append(
        draw.Lines(
            *_project(arrow_shaft_points),
            close=False,
            fill="none",
            stroke="black",
            stroke_width=max(outline_thickness_units * 0.9, 0.01),
            opacity=1.0,
            stroke_linecap="round",
        )
    )
    group.append(
        draw.Lines(
            *_project(arrow_head_points),
            close=False,
            fill="none",
            stroke="black",
            stroke_width=max(outline_thickness_units * 0.9, 0.01),
            opacity=1.0,
            stroke_linecap="round",
            stroke_linejoin="round",
        )
    )

    return group


def _wrap_angle(angle: np.ndarray) -> np.ndarray:
    return (angle + np.pi) % (2.0 * np.pi) - np.pi


def _interpolate_trajectories(
    trajectories: np.ndarray,
    intermediate_frames: int,
) -> tuple[np.ndarray, np.ndarray]:
    if intermediate_frames <= 0 or trajectories.shape[0] < 2:
        return trajectories.copy(), np.arange(trajectories.shape[0], dtype=np.int32)

    work = trajectories.astype(np.float64, copy=True)
    if work.shape[2] > 2:
        work[:, :, 2] = np.unwrap(work[:, :, 2], axis=0)

    steps_per_segment = intermediate_frames + 1
    interpolated_frames = []
    source_frame_idx = []

    for t in range(work.shape[0] - 1):
        start = work[t]
        end = work[t + 1]
        for step in range(steps_per_segment):
            alpha = step / steps_per_segment
            interpolated_frames.append((1.0 - alpha) * start + alpha * end)
            source_frame_idx.append(t)

    interpolated_frames.append(work[-1].copy())
    source_frame_idx.append(work.shape[0] - 1)

    interpolated = np.stack(interpolated_frames, axis=0)
    if interpolated.shape[2] > 2:
        interpolated[:, :, 2] = _wrap_angle(interpolated[:, :, 2])

    return interpolated, np.array(source_frame_idx, dtype=np.int32)


def render_animation(
    starts,
    goals,
    trajectories,
    agents_params: List[BaseAgentParams],
    start_radius: float | None = None,
    goal_radius: float | None = None,
    mppi_trajs=None,
    scale=100,
    padding_units=1.0,
    intermediate_frames: int = 0,
):
    orig_trajectories = trajectories.copy()
    trajectories = np.asarray(trajectories, dtype=np.float64)
    trajectories, source_frame_idx = _interpolate_trajectories(
        trajectories,
        intermediate_frames=intermediate_frames,
    )
    T, N, D = trajectories.shape

    agent_radius = float(np.mean([a.size for a in agents_params]))

    if start_radius is None:
        start_radius = 0.9 * agent_radius

    if goal_radius is None:
        goal_radius = 0.9 * agent_radius

    all_points = np.concatenate(
        [
            trajectories[:, :, 0:2].reshape(-1, 2),
            np.asarray(starts, dtype=np.float64),
            np.asarray(goals, dtype=np.float64),
        ],
        axis=0,
    )

    min_xy = all_points.min(axis=0) - padding_units
    max_xy = all_points.max(axis=0) + padding_units
    if mppi_trajs is not None:
        mppi_trajs = np.array(mppi_trajs, copy=True)

    span_xy = max_xy - min_xy

    width_units = float(span_xy[0])
    height_units = float(span_xy[1])

    colors = [OUTLINE_COLORS[i % len(OUTLINE_COLORS)] for i in range(N)]
    frames = []

    outline_thickness_units = agent_radius * 0.1

    static_d = draw.Drawing(
        width_units,
        height_units,
        origin=(min_xy[0], height_units - max_xy[1]),
        displayInline=False,
    )

    static_d.append(
        draw.Rectangle(
            min_xy[0], height_units - max_xy[1], width_units, height_units, fill="white"
        )
    )

    for i in range(N):
        color = colors[i]
        sx, sy = starts[i]
        static_d.append(
            draw.Circle(
                sx,
                height_units - sy,
                start_radius,
                fill=color,
                stroke=color,
                stroke_width=0.01,
                opacity=1.0,
            )
        )

    for i in range(N):
        color = colors[i]
        gx, gy = goals[i]
        static_d.append(_create_star(gx, height_units - gy, goal_radius, color, 0.01))

    for t in range(T):
        d = deepcopy(static_d)
        source_t = int(source_frame_idx[t])

        for i in range(N):
            color = colors[i]
            cxcy = trajectories[t, i, 0:2]
            source_dxdy = orig_trajectories[source_t, i, 0:2] - cxcy

            cx, cy = cxcy
            th = float(trajectories[t, i, 2]) if D > 2 else 0.0
            if isinstance(
                agents_params[i], (CarLikeAgentParams, UncertaintyCarLikeAgentParams)
            ):
                d.append(
                    _create_car_patch(
                        cx=float(cx),
                        cy=float(cy),
                        heading=th,
                        agent_params=agents_params[i],
                        height_units=height_units,
                        fill_color=color,
                        outline_thickness_units=outline_thickness_units,
                    )
                )
            else:
                d.append(
                    draw.Circle(
                        cx,
                        height_units - cy,
                        agents_params[i].size,
                        fill=color,
                        stroke="black",
                        stroke_width=outline_thickness_units,
                        opacity=1.0,
                    )
                )

            if mppi_trajs is not None and source_t < len(mppi_trajs):
                traj_batch_skip = 1
                traj_dt_skip = 1

                if i >= len(mppi_trajs[source_t]):
                    continue
                traj_bundle = mppi_trajs[source_t, i]
                for k in range(1, traj_bundle.shape[0], traj_batch_skip):
                    traj_xy = traj_bundle[k][::traj_dt_skip, :2].copy() - source_dxdy
                    traj_xy[:, 1] = height_units - traj_xy[:, 1]
                    line = draw.Lines(
                        *list(traj_xy.flatten()),
                        close=False,
                        fill="none",
                        stroke=OUTLINE_COLORS[i % len(OUTLINE_COLORS)],
                        stroke_width=0.045,
                        stroke_linejoin="round",
                        opacity=0.8,
                    )
                    d.append(line)

                traj_xy = traj_bundle[0][::traj_dt_skip, :2].copy() - source_dxdy
                traj_xy[:, 1] = height_units - traj_xy[:, 1]
                line = draw.Lines(
                    *list(traj_xy.flatten()),
                    close=False,
                    fill="none",
                    stroke="#ff0000",
                    stroke_width=0.05,
                    stroke_linejoin="round",
                    opacity=0.8,
                )
                d.append(line)

        d.set_render_size(
            w=width_units * scale,
            h=height_units * scale,
        )
        frames.append(d)
    return frames


def _drawing_to_cv2_frame(drawing, bgr=True):
    svg_bytes = drawing.as_svg().encode("utf-8")
    png_bytes = cairosvg.svg2png(bytestring=svg_bytes)
    buf = np.frombuffer(png_bytes, dtype=np.uint8)
    frame = cv2.imdecode(buf, cv2.IMREAD_UNCHANGED)
    if frame is None:
        raise ValueError("Failed to decode rasterized SVG")
    if bgr and frame.ndim == 3 and frame.shape[2] == 4:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

    return frame


def remove_alpha(frame, bg_color=(255, 255, 255)):
    """
    frame: OpenCV frame, BGR or BGRA
    bg_color: BGR background color
    """
    if frame.shape[-1] == 3:
        return frame
    if frame.shape[-1] != 4:
        raise ValueError(f"Unexpected frame shape: {frame.shape}")
    bgr = frame[:, :, :3].astype(np.float32)
    alpha = frame[:, :, 3:4].astype(np.float32) / 255.0
    bg = np.full_like(bgr, bg_color, dtype=np.float32)
    out = bgr * alpha + bg * (1.0 - alpha)
    return out.astype(np.uint8)


def save_animation(frames, output_path, dt) -> None:
    # animation = cv2.Animation()
    frames_rgb = []
    for i in range(len(frames)):
        frame_cv = _drawing_to_cv2_frame(frames[i])
        # frame_cv = remove_alpha(frame_cv, bg_color=(255, 255, 255))
        frame_rgb = cv2.cvtColor(frame_cv, cv2.COLOR_BGR2RGB)
        frames_rgb.append(frame_rgb.copy())
    # animation.frames = frames_cv
    # animation.durations = [int(dt * 1000)] * len(frames)
    # ok = cv2.imwriteanimation(output_path, animation)
    # if not ok:
    #     raise RuntimeError(f"Failed to save animation to {output_path}")
    # TODO: USE imageio, update docker and etc. Compare speed with opencv on webp and apng
    imageio.mimsave(
        output_path,
        frames_rgb,
        duration=int(dt * 1000),
    )
