#!/usr/bin/env python3
"""
Generate circle const scenario XML files for multi-agent navigation.

circle conts scenario:
- N agents are placed on a circle at vertices of a regular polygon.
- The distance between neighboring agents (polygon side length) is constant.
- For each agent, the goal is placed diametrically opposite on the same circle.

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
        # Matches control_noise_std format used in circle-scenario-unc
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


def generate_circle_const_scenario(
    num_agents: int = 8,
    side_length: float = 2.0,
    output_dir: str = "generated-tasks/circle-const-scenario",
    task_id: int = 0,
    use_unc: bool = False,
    center_margin: float = 2.0,
) -> str:
    """
    Generate a single circle_const scenario XML file.

    Parameters
    ----------
    num_agents : int
        Number of agents on the circle (>= 3 recommended).
    side_length : float
        Desired distance between neighboring agents (polygon edge length).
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
    if num_agents < 2:
        raise ValueError("num_agents must be >= 2")

    # Compute circle radius from polygon side length:
    # R = s / (2 * sin(pi / N))
    angle_step = 2.0 * math.pi / num_agents
    radius = side_length / (2.0 * math.sin(math.pi / num_agents))

    # Choose a center that keeps all coordinates positive:
    # min_x = cx - radius >= 0  => cx >= radius
    # same for y; add margin.
    cx = radius + center_margin
    cy = radius + center_margin

    # Generate start and goal states
    start_states = []
    goal_states = []

    for k in range(num_agents):
        theta = k * angle_step  # angle for this agent on the circle

        # Start position on the circle
        sx = cx + radius * math.cos(theta)
        sy = cy + radius * math.sin(theta)

        # Goal diametrically opposite: angle + pi
        g_theta = theta + math.pi
        gx = cx + radius * math.cos(g_theta)
        gy = cy + radius * math.sin(g_theta)

        # Orientation: face directly towards the goal
        heading = g_theta  # direction from start to opposite point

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
    print(f"Generated circle_const scenario: {xml_path}")
    print(f"  Model: {model_name}")
    print(f"  Agents: {num_agents}")
    print(f"  Side length: {side_length}")
    print(f"  Radius: {radius:.3f}, center=({cx:.3f}, {cy:.3f})")

    return str(xml_path)


def generate_multiple_circle_const_scenarios(
    num_scenarios: int = 50,
    num_agents: int = 8,
    side_length: float = 2.0,
    output_dir: str = "generated-tasks/circle-const-scenario",
    use_unc: bool = False,
) -> None:
    """
    Generate multiple circle_const scenarios with the same number of agents.

    Parameters
    ----------
    num_scenarios : int
        Number of scenario files to generate.
    num_agents : int
        Number of agents on the circle.
    side_length : float
        Polygon side length.
    output_dir : str
        Output directory.
    use_unc : bool
        If True, use unc_diff_drive model.
    """
    print(f"Generating {num_scenarios} circle_const scenarios...")
    print(f"Configuration: {num_agents} agents, side_length={side_length}")
    if use_unc:
        print("Using unc_diff_drive model with control noise")

    for task_id in range(num_scenarios):
        generate_circle_const_scenario(
            num_agents=num_agents,
            side_length=side_length,
            output_dir=output_dir,
            task_id=task_id,
            use_unc=use_unc,
        )

    print(f"\nGenerated {num_scenarios} scenarios in {output_dir}")


def generate_circle_const_scenarios_for_agent_counts(
    agent_counts,
    num_scenarios_per_count: int = 1,
    side_length: float = 2.0,
    output_dir: str = "generated-tasks/circle-const-scenario",
    use_unc: bool = False,
) -> None:
    """
    Generate circle_const scenarios for multiple agent counts (e.g., 3,4,5,6,7,...).

    Parameters
    ----------
    agent_counts : list of int
        List of agent counts (e.g., [3, 4, 5, 6, 7]).
    num_scenarios_per_count : int
        Number of scenarios to generate for each agent count.
    side_length : float
        Polygon side length.
    output_dir : str
        Output directory.
    use_unc : bool
        If True, use unc_diff_drive model.
    """
    print(f"Generating circle_const scenarios for agent counts: {agent_counts}")
    print(f"Number of scenarios per count: {num_scenarios_per_count}")
    print(f"Side length: {side_length}")
    if use_unc:
        print("Using unc_diff_drive model with control noise")

    total_scenarios = 0
    task_id = 0

    for n in agent_counts:
        print(f"\nGenerating {num_scenarios_per_count} scenario(s) for {n} agents...")
        for _ in range(num_scenarios_per_count):
            generate_circle_const_scenario(
                num_agents=n,
                side_length=side_length,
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
        description="Generate circle_const scenario XML files (regular polygon on circle with fixed side length)."
    )
    parser.add_argument(
        "--num-scenarios",
        type=int,
        default=50,
        help="Number of scenario files to generate (default: 50, used when not using range/list).",
    )
    parser.add_argument(
        "--num-agents",
        type=int,
        default=8,
        help="Number of agents for basic generation (default: 8).",
    )
    parser.add_argument(
        "--side-length",
        type=float,
        default=2.0,
        help="Desired distance between neighboring agents (polygon side length, default: 2.0).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="generated-tasks/circle-const-scenario",
        help="Output directory for scenario files (default: generated-tasks/circle-const-scenario).",
    )
    parser.add_argument(
        "--num-agents-range",
        type=str,
        metavar="MIN-MAX",
        help="Generate scenarios for a range of agent counts, e.g., '3-7' -> 3,4,5,6,7 agents.",
    )
    parser.add_argument(
        "--num-agents-list",
        type=str,
        metavar="LIST",
        help="Generate scenarios for specific agent counts, e.g., '3,4,5,6,7'.",
    )
    parser.add_argument(
        "--num-scenarios-per-count",
        type=int,
        default=1,
        help="Number of scenarios to generate for each agent count when using range/list (default: 1).",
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
    if args.unc and args.output_dir == "generated-tasks/circle-const-scenario":
        args.output_dir = "generated-tasks/circle-const-scenario-unc"

    # Parse agent counts if specified
    agent_counts = None
    if args.num_agents_range:
        try:
            min_count, max_count = map(int, args.num_agents_range.split("-"))
            agent_counts = list(range(min_count, max_count + 1))
        except ValueError:
            parser.error(
                f"Invalid range format: {args.num_agents_range}. Use format 'MIN-MAX' (e.g., '3-7')."
            )
    elif args.num_agents_list:
        try:
            agent_counts = [int(x.strip()) for x in args.num_agents_list.split(",")]
        except ValueError:
            parser.error(
                f"Invalid list format: {args.num_agents_list}. Use comma-separated integers (e.g., '3,4,5,6,7')."
            )

    if args.single is not None:
        # Generate a single scenario
        generate_circle_const_scenario(
            num_agents=args.num_agents,
            side_length=args.side_length,
            output_dir=args.output_dir,
            task_id=args.single,
            use_unc=args.unc,
        )
    elif agent_counts is not None:
        # Generate scenarios for multiple agent counts
        generate_circle_const_scenarios_for_agent_counts(
            agent_counts=agent_counts,
            num_scenarios_per_count=args.num_scenarios_per_count,
            side_length=args.side_length,
            output_dir=args.output_dir,
            use_unc=args.unc,
        )
    else:
        # Generate multiple scenarios with same agent count
        generate_multiple_circle_const_scenarios(
            num_scenarios=args.num_scenarios,
            num_agents=args.num_agents,
            side_length=args.side_length,
            output_dir=args.output_dir,
            use_unc=args.unc,
        )
