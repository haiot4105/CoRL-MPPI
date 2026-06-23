#!/usr/bin/env python3
"""
Generate circlelayered scenario XML files for multi-agent navigation.

circlelayered scenario:
- There are K concentric circles with radii:
    R_k = first_radius + (k - 1) * radius_step,  k = 1..K
- On each circle there are N agents, equally spaced (regular N-gon).
- For each agent, the goal is placed diametrically opposite on the *same* circle.
- Agents are oriented to face their goals.

Supports:
- deterministic scenarios (diff_drive)
- uncertainty scenarios (unc_diff_drive with control_noise_std), via --unc flag
"""

import sys
import math
from pathlib import Path

import numpy as np
import manavlib.io.xml_io as xml_io
import manavlib.common.params as params


class UncertaintyDiffDriveAgentParams(params.DiffDriveAgentParams):
    """
    Uncertain differential-drive agent: same as DiffDriveAgentParams
    but with control noise and model_name 'unc_diff_drive'.
    """

    model_name = "unc_diff_drive"

    def __init__(self) -> None:
        super().__init__()
        # Matches control_noise_std format used in existing *-scenario-unc tasks
        self.control_noise_std = np.array([0.1, 0.2])


def _make_default_agent_params(use_unc: bool) -> params.BaseAgentParams:
    """Create default agent params (diff_drive or unc_diff_drive)."""
    if use_unc:
        default_agent_params = UncertaintyDiffDriveAgentParams()
    else:
        default_agent_params = params.DiffDriveAgentParams()

    default_agent_params.size = 0.3
    default_agent_params.r_vis = 30.0
    default_agent_params.v_max = 1.0
    default_agent_params.v_min = -1.0
    default_agent_params.w_max = 2.0
    default_agent_params.w_min = -2.0

    return default_agent_params


def generate_circlelayered_scenario(
    num_circles: int = 3,
    num_agents_per_circle: int = 5,
    first_radius: float = 2.0,
    radius_step: float = 3.0,
    output_dir: str = "tasks/circlelayered-scenario",
    task_id: int = 0,
    use_unc: bool = False,
    center_margin: float = 2.0,
) -> str:
    """
    Generate a single circlelayered scenario XML file.

    Parameters
    ----------
    num_circles : int
        Number of concentric circles (layers).
    num_agents_per_circle : int
        Number of agents placed on each circle (>= 2 recommended).
    first_radius : float
        Radius of the innermost circle.
    radius_step : float
        Radial distance between consecutive circles.
    output_dir : str
        Directory where the task XML file will be saved.
    task_id : int
        Task ID number (used in filename: {task_id}_task.xml).
    use_unc : bool
        If True, use unc_diff_drive model with control noise.
    center_margin : float
        Extra positive margin added to center to keep all x,y > 0.

    Returns
    -------
    str
        Path to the generated XML file.
    """
    if num_circles < 1:
        raise ValueError("num_circles must be >= 1")
    if num_agents_per_circle < 2:
        raise ValueError("num_agents_per_circle must be >= 2")
    if radius_step <= 0.0:
        raise ValueError("radius_step must be > 0")
    if first_radius <= 0.0:
        raise ValueError("first_radius must be > 0")

    # Outermost circle radius
    max_radius = first_radius + (num_circles - 1) * radius_step

    # Choose a center that keeps all coordinates positive:
    # min_x = cx - max_radius >= 0 => cx >= max_radius
    # same for y; add margin.
    cx = max_radius + center_margin
    cy = max_radius + center_margin

    start_states = []
    goal_states = []

    angle_step = 2.0 * math.pi / num_agents_per_circle

    for circle_idx in range(num_circles):
        radius = first_radius + circle_idx * radius_step

        for j in range(num_agents_per_circle):
            theta = j * angle_step

            # Start position on this circle
            sx = cx + radius * math.cos(theta)
            sy = cy + radius * math.sin(theta)

            # Goal diametrically opposite on the same circle
            g_theta = theta + math.pi
            gx = cx + radius * math.cos(g_theta)
            gy = cy + radius * math.sin(g_theta)

            # Orientation: face directly towards the goal
            heading = g_theta

            start_states.append([sx, sy, heading])
            goal_states.append([gx, gy, heading])

    start_states = np.array(start_states)
    goal_states = np.array(goal_states)

    # Default agent parameters
    default_agent_params = _make_default_agent_params(use_unc)

    # Output path
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    xml_filename = f"{task_id}_task.xml"
    xml_path = output_path / xml_filename

    # Write XML
    xml_io.create_agents_file(
        str(xml_path),
        start_states,
        goal_states,
        default_agent_params,
    )

    model_name = "unc_diff_drive" if use_unc else "diff_drive"
    total_agents = num_circles * num_agents_per_circle
    print(f"Generated circlelayered scenario: {xml_path}")
    print(f"  Model: {model_name}")
    print(f"  Circles: {num_circles}, agents per circle: {num_agents_per_circle}, total agents: {total_agents}")
    print(f"  First radius: {first_radius}, radius step: {radius_step}")
    print(f"  Max radius: {max_radius:.3f}, center=({cx:.3f}, {cy:.3f})")

    return str(xml_path)


def generate_multiple_circlelayered_scenarios(
    num_scenarios: int = 50,
    num_circles: int = 3,
    num_agents_per_circle: int = 5,
    first_radius: float = 2.0,
    radius_step: float = 3.0,
    output_dir: str = "tasks/circlelayered-scenario",
    use_unc: bool = False,
) -> None:
    """
    Generate multiple circlelayered scenarios with the same number of circles.

    Parameters
    ----------
    num_scenarios : int
        Number of scenario files to generate.
    num_circles : int
        Number of concentric circles.
    num_agents_per_circle : int
        Number of agents on each circle.
    first_radius : float
        Radius of the innermost circle.
    radius_step : float
        Radial distance between consecutive circles.
    output_dir : str
        Output directory.
    use_unc : bool
        If True, use unc_diff_drive model.
    """
    print(f"Generating {num_scenarios} circlelayered scenarios...")
    print(
        f"Configuration: num_circles={num_circles}, "
        f"agents_per_circle={num_agents_per_circle}, "
        f"first_radius={first_radius}, radius_step={radius_step}"
    )
    if use_unc:
        print("Using unc_diff_drive model with control noise")

    for task_id in range(num_scenarios):
        generate_circlelayered_scenario(
            num_circles=num_circles,
            num_agents_per_circle=num_agents_per_circle,
            first_radius=first_radius,
            radius_step=radius_step,
            output_dir=output_dir,
            task_id=task_id,
            use_unc=use_unc,
        )

    print(f"\nGenerated {num_scenarios} scenarios in {output_dir}")


def generate_circlelayered_scenarios_for_circle_counts(
    circle_counts,
    num_scenarios_per_count: int = 1,
    num_agents_per_circle: int = 5,
    first_radius: float = 2.0,
    radius_step: float = 3.0,
    output_dir: str = "tasks/circlelayered-scenario",
    use_unc: bool = False,
) -> None:
    """
    Generate circlelayered scenarios for multiple circle counts
    (e.g., 1,2,3,4,... circles), with a fixed number of agents per circle.

    Parameters
    ----------
    circle_counts : list of int
        List of circle counts (e.g., [1, 2, 3, 4]).
    num_scenarios_per_count : int
        Number of scenarios to generate for each circle count.
    num_agents_per_circle : int
        Number of agents on each circle.
    first_radius : float
        Radius of the innermost circle.
    radius_step : float
        Radial distance between consecutive circles.
    output_dir : str
        Output directory.
    use_unc : bool
        If True, use unc_diff_drive model.
    """
    print(f"Generating circlelayered scenarios for circle counts: {circle_counts}")
    print(f"Number of scenarios per count: {num_scenarios_per_count}")
    print(
        f"Agents per circle: {num_agents_per_circle}, "
        f"first_radius={first_radius}, radius_step={radius_step}"
    )
    if use_unc:
        print("Using unc_diff_drive model with control noise")

    total_scenarios = 0
    task_id = 0

    for num_circles in circle_counts:
        print(f"\nGenerating {num_scenarios_per_count} scenario(s) for {num_circles} circle(s)...")
        for _ in range(num_scenarios_per_count):
            generate_circlelayered_scenario(
                num_circles=num_circles,
                num_agents_per_circle=num_agents_per_circle,
                first_radius=first_radius,
                radius_step=radius_step,
                output_dir=output_dir,
                task_id=task_id,
                use_unc=use_unc,
            )
            task_id += 1
            total_scenarios += 1

    print(f"\nGenerated {total_scenarios} total scenarios in {output_dir}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description=(
            "Generate circlelayered scenario XML files "
            "(multiple concentric circles with fixed radius step and "
            "fixed number of agents per circle)."
        )
    )
    parser.add_argument(
        "--num-scenarios",
        type=int,
        default=50,
        help="Number of scenario files to generate (default: 50, used when not using range/list).",
    )
    parser.add_argument(
        "--num-circles",
        type=int,
        default=3,
        help="Number of circles for basic generation (default: 3).",
    )
    parser.add_argument(
        "--num-agents-per-circle",
        type=int,
        default=5,
        help="Number of agents on each circle (default: 5).",
    )
    parser.add_argument(
        "--first-radius",
        type=float,
        default=2.0,
        help="Radius of the innermost circle (default: 2.0).",
    )
    parser.add_argument(
        "--radius-step",
        type=float,
        default=3.0,
        help="Radial distance between consecutive circles (default: 3.0).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="tasks/circlelayered-scenario",
        help="Output directory for scenario files (default: tasks/circlelayered-scenario).",
    )
    parser.add_argument(
        "--num-circles-range",
        type=str,
        metavar="MIN-MAX",
        help="Generate scenarios for a range of circle counts, e.g., '1-4' -> 1,2,3,4 circles.",
    )
    parser.add_argument(
        "--num-circles-list",
        type=str,
        metavar="LIST",
        help="Generate scenarios for specific circle counts, e.g., '1,2,3,4'.",
    )
    parser.add_argument(
        "--num-scenarios-per-count",
        type=int,
        default=1,
        help="Number of scenarios to generate for each circle count when using range/list (default: 1).",
    )
    parser.add_argument(
        "--unc",
        action="store_true",
        help="Generate scenarios with unc_diff_drive model (uncertainty version with control noise).",
    )
    parser.add_argument(
        "--single",
        type=int,
        metavar="TASK_ID",
        help="Generate a single scenario with the given task ID instead of multiple.",
    )

    args = parser.parse_args()

    # Set default output directory based on --unc flag if not explicitly changed
    if args.unc and args.output_dir == "tasks/circlelayered-scenario":
        args.output_dir = "tasks/circlelayered-scenario-unc"

    # Parse circle counts if specified
    circle_counts = None
    if args.num_circles_range:
        try:
            min_count, max_count = map(int, args.num_circles_range.split("-"))
            circle_counts = list(range(min_count, max_count + 1))
        except ValueError:
            parser.error(
                f"Invalid range format: {args.num_circles_range}. Use format 'MIN-MAX' (e.g., '1-4')."
            )
    elif args.num_circles_list:
        try:
            circle_counts = [int(x.strip()) for x in args.num_circles_list.split(",")]
        except ValueError:
            parser.error(
                f"Invalid list format: {args.num_circles_list}. Use comma-separated integers (e.g., '1,2,3,4')."
            )

    if args.single is not None:
        # Generate a single scenario
        generate_circlelayered_scenario(
            num_circles=args.num_circles,
            num_agents_per_circle=args.num_agents_per_circle,
            first_radius=args.first_radius,
            radius_step=args.radius_step,
            output_dir=args.output_dir,
            task_id=args.single,
            use_unc=args.unc,
        )
    elif circle_counts is not None:
        # Generate scenarios for multiple circle counts
        generate_circlelayered_scenarios_for_circle_counts(
            circle_counts=circle_counts,
            num_scenarios_per_count=args.num_scenarios_per_count,
            num_agents_per_circle=args.num_agents_per_circle,
            first_radius=args.first_radius,
            radius_step=args.radius_step,
            output_dir=args.output_dir,
            use_unc=args.unc,
        )
    else:
        # Generate multiple scenarios with same circle count
        generate_multiple_circlelayered_scenarios(
            num_scenarios=args.num_scenarios,
            num_circles=args.num_circles,
            num_agents_per_circle=args.num_agents_per_circle,
            first_radius=args.first_radius,
            radius_step=args.radius_step,
            output_dir=args.output_dir,
            use_unc=args.unc,
        )

