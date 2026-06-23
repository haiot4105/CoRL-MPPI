#!/usr/bin/env python3
"""
Generate corridor_diag scenario XML files for multi-agent navigation.

corridor_diag scenario:
- N agents start on the left side in a vertical line.
- N agents start on the right side in a vertical line.
- The set of Y positions is the same for both sides (equally spaced around center_y).
- For each agent, the goal is placed on the *opposite side* but with the
  **reversed vertical order**.

Example (5 vs 5):
- Left agents: from top to bottom: L0, L1, L2, L3, L4.
- Right agents: from top to bottom: R0, R1, R2, R3, R4.
- Goals:
    - L0 (top) → position of R4 (right bottom).
    - L1 → position of R3.
    - ...
    - R0 (top) → position of L4 (left bottom).
    - R1 → position of L3.
- Left agents move right (heading 0), right agents move left (heading π).

Supports:
- deterministic scenarios (diff_drive)
- uncertainty scenarios (unc_diff_drive with control_noise_std), via --unc flag
"""

import sys
import numpy as np
from pathlib import Path


import manavlib.io.xml_io as xml_io
import manavlib.common.params as params


class UncertaintyDiffDriveAgentParams(params.DiffDriveAgentParams):
    """
    Parameters for an agent with differential-drive movement constraints and control noise.
    """

    model_name = "unc_diff_drive"

    def __init__(self) -> None:
        """
        Initializes UncertaintyDiffDriveAgentParams with default velocity constraints and control noise.
        """
        super().__init__()
        self.control_noise_std = np.array([0.1, 0.2])


def generate_corridor_diag_scenario(
    num_agents_per_side: int = 4,
    left_x: float = 3.0,
    right_x: float = 17.0,
    center_y: float = 10.0,
    vertical_spacing: float = 2.0,
    output_dir: str = "tasks/corridor-diag-scenario",
    task_id: int = 0,
    use_unc: bool = False,
) -> str:
    """
    Generate a corridor_diag scenario XML file.

    Parameters
    ----------
    num_agents_per_side : int
        Number of agents on each side (left and right). Total agents = 2 * num_agents_per_side.
    left_x : float
        X coordinate for agents on the left side.
    right_x : float
        X coordinate for agents on the right side.
    center_y : float
        Center Y coordinate around which agents are vertically distributed.
    vertical_spacing : float
        Vertical spacing between agents in the line.
    output_dir : str
        Directory where the task XML file will be saved.
    task_id : int
        Task ID number (used in filename: {task_id}_task.xml).
    use_unc : bool
        If True, use unc_diff_drive model with control noise.

    Returns
    -------
    str
        Path to the generated XML file.
    """
    if num_agents_per_side < 1:
        raise ValueError("num_agents_per_side must be >= 1")

    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Calculate total number of agents
    total_agents = 2 * num_agents_per_side

    # Calculate Y positions for agents
    # Agents are distributed vertically around center_y
    # Top agent is at center_y + (num_agents_per_side - 1) * vertical_spacing / 2
    # Bottom agent is at center_y - (num_agents_per_side - 1) * vertical_spacing / 2
    y_offset = (num_agents_per_side - 1) * vertical_spacing / 2
    y_positions = [
        center_y + y_offset - i * vertical_spacing for i in range(num_agents_per_side)
    ]

    # Generate start and goal states
    start_states = []
    goal_states = []

    # Left side agents (going to right)
    for i, y in enumerate(y_positions):
        # Start on left
        start_states.append([left_x, y, 0.0])  # Facing right (0 radians)

        # Goal on right, reversed vertical order
        target_y = y_positions[num_agents_per_side - 1 - i]
        goal_states.append([right_x, target_y, 0.0])  # Facing right at goal

    # Right side agents (going to left)
    for i, y in enumerate(y_positions):
        # Start on right
        start_states.append([right_x, y, np.pi])  # Facing left (π radians)

        # Goal on left, reversed vertical order
        target_y = y_positions[num_agents_per_side - 1 - i]
        goal_states.append([left_x, target_y, np.pi])  # Facing left at goal

    # Convert to numpy arrays
    start_states = np.array(start_states)
    goal_states = np.array(goal_states)

    # Create default agent parameters (same as other scenarios)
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

    # Generate XML file
    xml_filename = f"{task_id}_task.xml"
    xml_path = output_path / xml_filename

    xml_io.create_agents_file(
        str(xml_path),
        start_states,
        goal_states,
        default_agent_params,
    )

    print(f"Generated corridor_diag scenario: {xml_path}")
    print(f"  Total agents: {total_agents} ({num_agents_per_side} per side)")
    print(f"  Left side: x={left_x}, Right side: x={right_x}")
    print(f"  Center Y: {center_y}, Vertical spacing: {vertical_spacing}")

    return str(xml_path)


def generate_multiple_corridor_diag_scenarios(
    num_scenarios: int = 50,
    num_agents_per_side: int = 4,
    left_x: float = 3.0,
    right_x: float = 17.0,
    center_y: float = 10.0,
    vertical_spacing: float = 2.0,
    output_dir: str = "tasks/corridor-diag-scenario",
    use_unc: bool = False,
) -> None:
    """
    Generate multiple corridor_diag scenario XML files.

    Parameters
    ----------
    num_scenarios : int
        Number of scenario files to generate.
    num_agents_per_side : int
        Number of agents on each side.
    left_x : float
        X coordinate for left side agents.
    right_x : float
        X coordinate for right side agents.
    center_y : float
        Center Y coordinate.
    vertical_spacing : float
        Vertical spacing between agents.
    output_dir : str
        Output directory for scenario files.
    use_unc : bool
        If True, use unc_diff_drive model with control noise.
    """
    print(f"Generating {num_scenarios} corridor_diag scenarios...")
    print(f"Configuration: {num_agents_per_side} agents per side")
    if use_unc:
        print("Using unc_diff_drive model with control noise")

    for task_id in range(num_scenarios):
        generate_corridor_diag_scenario(
            num_agents_per_side=num_agents_per_side,
            left_x=left_x,
            right_x=right_x,
            center_y=center_y,
            vertical_spacing=vertical_spacing,
            output_dir=output_dir,
            task_id=task_id,
            use_unc=use_unc,
        )

    print(f"\nGenerated {num_scenarios} scenarios in {output_dir}")


def generate_corridor_diag_scenarios_for_agent_counts(
    agent_counts,
    num_scenarios_per_count: int = 1,
    left_x: float = 3.0,
    right_x: float = 17.0,
    center_y: float = 10.0,
    vertical_spacing: float = 2.0,
    output_dir: str = "tasks/corridor-diag-scenario",
    use_unc: bool = False,
) -> None:
    """
    Generate corridor_diag scenarios for multiple agent counts (e.g., 1vs1, 2vs2, ..., 5vs5).

    Parameters
    ----------
    agent_counts : list of int
        List of agent counts per side (e.g., [1, 2, 3, 4, 5]).
    num_scenarios_per_count : int
        Number of scenario files to generate for each agent count (default: 1).
    left_x : float
        X coordinate for left side agents.
    right_x : float
        X coordinate for right side agents.
    center_y : float
        Center Y coordinate.
    vertical_spacing : float
        Vertical spacing between agents.
    output_dir : str
        Output directory for scenario files.
    use_unc : bool
        If True, use unc_diff_drive model with control noise.
    """
    print(f"Generating corridor_diag scenarios for agent counts: {agent_counts}")
    print(f"Number of scenarios per count: {num_scenarios_per_count}")
    if use_unc:
        print("Using unc_diff_drive model with control noise")

    total_scenarios = 0
    task_id = 0

    for num_agents in agent_counts:
        print(f"\nGenerating {num_scenarios_per_count} scenario(s) for {num_agents}vs{num_agents}...")
        for _ in range(num_scenarios_per_count):
            generate_corridor_diag_scenario(
                num_agents_per_side=num_agents,
                left_x=left_x,
                right_x=right_x,
                center_y=center_y,
                vertical_spacing=vertical_spacing,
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
        description="Generate corridor_diag scenario XML files for multi-agent navigation"
    )
    parser.add_argument(
        "--num-scenarios",
        type=int,
        default=50,
        help="Number of scenario files to generate (default: 50)",
    )
    parser.add_argument(
        "--agents-per-side",
        type=int,
        default=4,
        help="Number of agents on each side (default: 4)",
    )
    parser.add_argument(
        "--left-x",
        type=float,
        default=3.0,
        help="X coordinate for left side agents (default: 3.0)",
    )
    parser.add_argument(
        "--right-x",
        type=float,
        default=17.0,
        help="X coordinate for right side agents (default: 17.0)",
    )
    parser.add_argument(
        "--center-y",
        type=float,
        default=10.0,
        help="Center Y coordinate (default: 10.0)",
    )
    parser.add_argument(
        "--vertical-spacing",
        type=float,
        default=2.0,
        help="Vertical spacing between agents (default: 2.0)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="tasks/corridor-diag-scenario",
        help="Output directory for scenario files (default: tasks/corridor-diag-scenario)",
    )
    parser.add_argument(
        "--agents-per-side-range",
        type=str,
        metavar="MIN-MAX",
        help=(
            "Generate scenarios for multiple agent counts "
            "(e.g., '1-5' generates 1vs1, 2vs2, ..., 5vs5)"
        ),
    )
    parser.add_argument(
        "--agents-per-side-list",
        type=str,
        metavar="LIST",
        help=(
            "Generate scenarios for specific agent counts "
            "(e.g., '1,2,3,4,5' generates 1vs1, 2vs2, 3vs3, 4vs4, 5vs5)"
        ),
    )
    parser.add_argument(
        "--num-scenarios-per-count",
        type=int,
        default=1,
        help=(
            "Number of scenarios to generate for each agent count "
            "when using --agents-per-side-range or --agents-per-side-list (default: 1)"
        ),
    )
    parser.add_argument(
        "--unc",
        action="store_true",
        help="Generate scenarios with unc_diff_drive model (uncertainty version with control noise)",
    )
    parser.add_argument(
        "--single",
        type=int,
        metavar="TASK_ID",
        help="Generate a single scenario with the given task ID instead of multiple",
    )

    args = parser.parse_args()

    # Set default output directory based on --unc flag if not explicitly provided
    if args.unc and args.output_dir == "tasks/corridor-diag-scenario":
        args.output_dir = "tasks/corridor-diag-scenario-unc"

    # Parse agent counts if specified
    agent_counts = None
    if args.agents_per_side_range:
        try:
            min_count, max_count = map(int, args.agents_per_side_range.split("-"))
            agent_counts = list(range(min_count, max_count + 1))
        except ValueError:
            parser.error(
                f"Invalid range format: {args.agents_per_side_range}. "
                "Use format 'MIN-MAX' (e.g., '1-5')"
            )
    elif args.agents_per_side_list:
        try:
            agent_counts = [int(x.strip()) for x in args.agents_per_side_list.split(",")]
        except ValueError:
            parser.error(
                f"Invalid list format: {args.agents_per_side_list}. "
                "Use comma-separated integers (e.g., '1,2,3,4,5')"
            )

    if args.single is not None:
        # Generate a single scenario
        generate_corridor_diag_scenario(
            num_agents_per_side=args.agents_per_side,
            left_x=args.left_x,
            right_x=args.right_x,
            center_y=args.center_y,
            vertical_spacing=args.vertical_spacing,
            output_dir=args.output_dir,
            task_id=args.single,
            use_unc=args.unc,
        )
    elif agent_counts is not None:
        # Generate scenarios for multiple agent counts
        generate_corridor_diag_scenarios_for_agent_counts(
            agent_counts=agent_counts,
            num_scenarios_per_count=args.num_scenarios_per_count,
            left_x=args.left_x,
            right_x=args.right_x,
            center_y=args.center_y,
            vertical_spacing=args.vertical_spacing,
            output_dir=args.output_dir,
            use_unc=args.unc,
        )
    else:
        # Generate multiple scenarios with same agent count
        generate_multiple_corridor_diag_scenarios(
            num_scenarios=args.num_scenarios,
            num_agents_per_side=args.agents_per_side,
            left_x=args.left_x,
            right_x=args.right_x,
            center_y=args.center_y,
            vertical_spacing=args.vertical_spacing,
            output_dir=args.output_dir,
            use_unc=args.unc,
        )

