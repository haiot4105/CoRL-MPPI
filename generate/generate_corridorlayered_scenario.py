#!/usr/bin/env python3
"""
Generate corridorlayered scenario XML files for multi-agent navigation.

corridorlayered scenario:
- There are L vertical lines of agents on the left and L on the right (symmetric).
- Each line has N agents, equally spaced vertically around a center_y with vertical_spacing.
- Left line x-coordinates:  left_x, left_x - dx, left_x - 2*dx, ...
  (so left_x controls the right-most left line near the corridor center).
- Right line x-coordinates: right_x, right_x + dx, right_x + 2*dx, ...
  (mirror of the left side).
- Goals are fully reversed in both line index and vertical index:
  - Left line i, agent j (top=0) → right line (L-1-i), agent (N-1-j).
  - Right line i, agent j → left line (L-1-i), agent (N-1-j).
- Left agents face right (heading 0), right agents face left (heading π).

Supports:
- deterministic scenarios (diff_drive)
- uncertainty scenarios (unc_diff_drive with control_noise_std), via --unc flag
"""

import sys
from pathlib import Path

import numpy as np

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


def generate_corridorlayered_scenario(
    num_lines_per_side: int = 2,
    num_agents_per_line: int = 4,
    left_x: float = 3.0,
    right_x: float = 17.0,
    line_spacing: float = 2.0,
    center_y: float = 10.0,
    vertical_spacing: float = 2.0,
    output_dir: str = "tasks/corridorlayered-scenario",
    task_id: int = 0,
    use_unc: bool = False,
) -> str:
    """
    Generate a single corridorlayered scenario XML file.

    Parameters
    ----------
    num_lines_per_side : int
        Number of vertical lines per side (left and right).
    num_agents_per_line : int
        Number of agents on each vertical line.
    left_x : float
        X coordinate for the right-most left line.
    right_x : float
        X coordinate for the left-most right line.
    line_spacing : float
        Horizontal spacing between adjacent lines on each side.
    center_y : float
        Center Y coordinate around which agents are vertically distributed.
    vertical_spacing : float
        Vertical spacing between agents in a line.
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
    if num_lines_per_side < 1:
        raise ValueError("num_lines_per_side must be >= 1")
    if num_agents_per_line < 1:
        raise ValueError("num_agents_per_line must be >= 1")
    if line_spacing <= 0.0:
        raise ValueError("line_spacing must be > 0")

    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Total number of agents
    total_agents = 2 * num_lines_per_side * num_agents_per_line

    # Precompute Y positions (same for all lines)
    y_offset = (num_agents_per_line - 1) * vertical_spacing / 2.0
    y_positions = [
        center_y + y_offset - j * vertical_spacing for j in range(num_agents_per_line)
    ]

    # Precompute X positions for lines
    left_xs = [left_x - i * line_spacing for i in range(num_lines_per_side)]
    right_xs = [right_x + i * line_spacing for i in range(num_lines_per_side)]

    start_states = []
    goal_states = []

    # Left side agents
    # Line index i: 0 = right-most, increasing leftwards
    for i, lx in enumerate(left_xs):
        for j, y in enumerate(y_positions):
            # Start on left
            start_states.append([lx, y, 0.0])  # Facing right

            # Target line and vertical index (fully reversed)
            target_line_idx = num_lines_per_side - 1 - i
            target_vert_idx = num_agents_per_line - 1 - j
            target_x = right_xs[target_line_idx]
            target_y = y_positions[target_vert_idx]

            goal_states.append([target_x, target_y, 0.0])  # Facing right at goal

    # Right side agents
    # Line index i: 0 = left-most, increasing rightwards
    for i, rx in enumerate(right_xs):
        for j, y in enumerate(y_positions):
            # Start on right
            start_states.append([rx, y, np.pi])  # Facing left

            # Target line and vertical index (fully reversed)
            target_line_idx = num_lines_per_side - 1 - i
            target_vert_idx = num_agents_per_line - 1 - j
            target_x = left_xs[target_line_idx]
            target_y = y_positions[target_vert_idx]

            goal_states.append([target_x, target_y, np.pi])  # Facing left at goal

    # Convert to numpy arrays
    start_states = np.array(start_states)
    goal_states = np.array(goal_states)

    # Default agent parameters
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

    print(f"Generated corridorlayered scenario: {xml_path}")
    print(
        f"  Lines per side: {num_lines_per_side}, agents per line: {num_agents_per_line}, "
        f"total agents: {total_agents}"
    )
    print(
        f"  Left x (right-most): {left_x}, right x (left-most): {right_x}, "
        f"line_spacing: {line_spacing}"
    )
    print(f"  Center Y: {center_y}, vertical_spacing: {vertical_spacing}")

    return str(xml_path)


def generate_multiple_corridorlayered_scenarios(
    num_scenarios: int = 50,
    num_lines_per_side: int = 2,
    num_agents_per_line: int = 4,
    left_x: float = 3.0,
    right_x: float = 17.0,
    line_spacing: float = 2.0,
    center_y: float = 10.0,
    vertical_spacing: float = 2.0,
    output_dir: str = "tasks/corridorlayered-scenario",
    use_unc: bool = False,
) -> None:
    """
    Generate multiple corridorlayered scenarios with the same number of lines.
    """
    print(f"Generating {num_scenarios} corridorlayered scenarios...")
    print(
        f"Configuration: lines_per_side={num_lines_per_side}, "
        f"agents_per_line={num_agents_per_line}"
    )
    if use_unc:
        print("Using unc_diff_drive model with control noise")

    for task_id in range(num_scenarios):
        generate_corridorlayered_scenario(
            num_lines_per_side=num_lines_per_side,
            num_agents_per_line=num_agents_per_line,
            left_x=left_x,
            right_x=right_x,
            line_spacing=line_spacing,
            center_y=center_y,
            vertical_spacing=vertical_spacing,
            output_dir=output_dir,
            task_id=task_id,
            use_unc=use_unc,
        )

    print(f"\nGenerated {num_scenarios} scenarios in {output_dir}")


def generate_corridorlayered_scenarios_for_line_counts(
    line_counts,
    num_scenarios_per_count: int = 1,
    num_agents_per_line: int = 4,
    left_x: float = 3.0,
    right_x: float = 17.0,
    line_spacing: float = 2.0,
    center_y: float = 10.0,
    vertical_spacing: float = 2.0,
    output_dir: str = "tasks/corridorlayered-scenario",
    use_unc: bool = False,
) -> None:
    """
    Generate corridorlayered scenarios for multiple line counts
    (e.g., 1,2,3,... lines per side), with a fixed number of agents per line.
    """
    print(f"Generating corridorlayered scenarios for line counts: {line_counts}")
    print(f"Number of scenarios per count: {num_scenarios_per_count}")
    print(f"Agents per line: {num_agents_per_line}")
    if use_unc:
        print("Using unc_diff_drive model with control noise")

    total_scenarios = 0
    task_id = 0

    for num_lines in line_counts:
        print(
            f"\nGenerating {num_scenarios_per_count} scenario(s) "
            f"for {num_lines} line(s) per side..."
        )
        for _ in range(num_scenarios_per_count):
            generate_corridorlayered_scenario(
                num_lines_per_side=num_lines,
                num_agents_per_line=num_agents_per_line,
                left_x=left_x,
                right_x=right_x,
                line_spacing=line_spacing,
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
        description=(
            "Generate corridorlayered scenario XML files "
            "(multiple vertical lines per side with reversed mapping)."
        )
    )
    parser.add_argument(
        "--num-scenarios",
        type=int,
        default=50,
        help="Number of scenario files to generate (default: 50, used when not using range/list).",
    )
    parser.add_argument(
        "--num-lines-per-side",
        type=int,
        default=2,
        help="Number of vertical lines per side (default: 2).",
    )
    parser.add_argument(
        "--num-agents-per-line",
        type=int,
        default=4,
        help="Number of agents on each vertical line (default: 4).",
    )
    parser.add_argument(
        "--left-x",
        type=float,
        default=3.0,
        help="X coordinate for the right-most left line (default: 3.0).",
    )
    parser.add_argument(
        "--right-x",
        type=float,
        default=17.0,
        help="X coordinate for the left-most right line (default: 17.0).",
    )
    parser.add_argument(
        "--line-spacing",
        type=float,
        default=2.0,
        help="Horizontal spacing between adjacent lines on each side (default: 2.0).",
    )
    parser.add_argument(
        "--center-y",
        type=float,
        default=10.0,
        help="Center Y coordinate (default: 10.0).",
    )
    parser.add_argument(
        "--vertical-spacing",
        type=float,
        default=2.0,
        help="Vertical spacing between agents (default: 2.0).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="tasks/corridorlayered-scenario",
        help="Output directory for scenario files (default: tasks/corridorlayered-scenario).",
    )
    parser.add_argument(
        "--num-lines-range",
        type=str,
        metavar="MIN-MAX",
        help=(
            "Generate scenarios for a range of line counts per side, "
            "e.g., '1-4' -> 1,2,3,4 lines per side."
        ),
    )
    parser.add_argument(
        "--num-lines-list",
        type=str,
        metavar="LIST",
        help="Generate scenarios for specific line counts, e.g., '1,2,3,4'.",
    )
    parser.add_argument(
        "--num-scenarios-per-count",
        type=int,
        default=1,
        help=(
            "Number of scenarios to generate for each line count when using "
            "--num-lines-range or --num-lines-list (default: 1)."
        ),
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
    if args.unc and args.output_dir == "tasks/corridorlayered-scenario":
        args.output_dir = "tasks/corridorlayered-scenario-unc"

    # Parse line counts if specified
    line_counts = None
    if args.num_lines_range:
        try:
            min_count, max_count = map(int, args.num_lines_range.split("-"))
            line_counts = list(range(min_count, max_count + 1))
        except ValueError:
            parser.error(
                f"Invalid range format: {args.num_lines_range}. "
                "Use format 'MIN-MAX' (e.g., '1-4')."
            )
    elif args.num_lines_list:
        try:
            line_counts = [int(x.strip()) for x in args.num_lines_list.split(",")]
        except ValueError:
            parser.error(
                f"Invalid list format: {args.num_lines_list}. "
                "Use comma-separated integers (e.g., '1,2,3,4')."
            )

    if args.single is not None:
        # Generate a single scenario
        generate_corridorlayered_scenario(
            num_lines_per_side=args.num_lines_per_side,
            num_agents_per_line=args.num_agents_per_line,
            left_x=args.left_x,
            right_x=args.right_x,
            line_spacing=args.line_spacing,
            center_y=args.center_y,
            vertical_spacing=args.vertical_spacing,
            output_dir=args.output_dir,
            task_id=args.single,
            use_unc=args.unc,
        )
    elif line_counts is not None:
        # Generate scenarios for multiple line counts
        generate_corridorlayered_scenarios_for_line_counts(
            line_counts=line_counts,
            num_scenarios_per_count=args.num_scenarios_per_count,
            num_agents_per_line=args.num_agents_per_line,
            left_x=args.left_x,
            right_x=args.right_x,
            line_spacing=args.line_spacing,
            center_y=args.center_y,
            vertical_spacing=args.vertical_spacing,
            output_dir=args.output_dir,
            use_unc=args.unc,
        )
    else:
        # Generate multiple scenarios with same line count
        generate_multiple_corridorlayered_scenarios(
            num_scenarios=args.num_scenarios,
            num_lines_per_side=args.num_lines_per_side,
            num_agents_per_line=args.num_agents_per_line,
            left_x=args.left_x,
            right_x=args.right_x,
            line_spacing=args.line_spacing,
            center_y=args.center_y,
            vertical_spacing=args.vertical_spacing,
            output_dir=args.output_dir,
            use_unc=args.unc,
        )

