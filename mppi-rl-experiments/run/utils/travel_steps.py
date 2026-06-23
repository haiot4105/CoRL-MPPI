import numpy as np

def total_travel_steps(starts_pos, goals_pos, speeds, dt) -> int:

    starts_pos = np.asarray(starts_pos, dtype=float)
    goals_pos = np.asarray(goals_pos, dtype=float)
    distances = np.linalg.norm(goals_pos - starts_pos, axis=1)
    times = distances / speeds
    steps = np.ceil(times / dt).astype(int)

    return np.sum(steps)