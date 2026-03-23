import numpy as np
import manavlib.io.xml_io as xml_io
from manavlib.common.params import BaseAgentParams, DiffDriveAgentParams
import os

class UncertaintyDiffDriveAgentParams(DiffDriveAgentParams):
    model_name = "unc_diff_drive"

    def __init__(self):
        super().__init__()
        self.control_noise_std = np.zeros(0, np.float64)

def total_travel_steps(starts, goals, speed, dt):
    """
    Считает суммарное число дискретных шагов движения по прямой
    от начальных позиций к целевым с постоянной скоростью.

    Parameters
    ----------
    starts : array-like, shape (N, D)
        Начальные позиции.
    goals : array-like, shape (N, D)
        Целевые позиции.
    speed : float
        Скорость движения.
    dt : float
        Длительность одного дискретного шага.

    Returns
    -------
    int
        Суммарное число шагов для всех пар.
    """
    starts = np.asarray(starts, dtype=float)
    goals = np.asarray(goals, dtype=float)

    if starts.shape != goals.shape:
        raise ValueError("starts и goals должны иметь одинаковую форму")
    if speed <= 0:
        raise ValueError("speed должна быть положительной")
    if dt <= 0:
        raise ValueError("dt должен быть положительным")

    distances = np.linalg.norm(goals - starts, axis=1)
    times = distances / speed
    steps = np.ceil(times / dt).astype(int)

    return np.sum(steps)





def add_travel_delay_column(path, df, speed, dt,
                              number_col="number",
                              task_id_col="task_id",
                              flowtime_col="flowtime",
                              new_col="travel_delay"):
    """
    Добавляет в DataFrame столбец с суммой задержек достижения целей:
        delay = flowtime - ideal_flowtime

    Параметры
    ---------
    df : pd.DataFrame
        DataFrame со столбцами number, flowtime, task_id
    read_task : callable
        Функция read_task(task_id) -> (starts, goals)
    speed : float
        Скорость агента
    dt : float
        Дискретный шаг времени
    number_col, task_id_col, flowtime_col, new_col : str
        Имена соответствующих столбцов
    """
    df = df.copy()

    # Кэшируем задачи, чтобы не читать один и тот же task_id много раз
    task_cache = {}
    ideal_flowtime_cache = {}

    def row_delay(row):
        task_id = int(row[task_id_col])
        n = int(row[number_col])
        flowtime = row[flowtime_col]
        if task_id not in task_cache:
            
            default, start_states, goal_states, all_params = xml_io.read_xml_agents(os.path.join(path, f"{task_id}_task.xml"))
            starts = start_states[:, 0:2]
            goals = goal_states[:, 0:2]
            starts = np.asarray(starts)
            goals = np.asarray(goals)
            task_cache[task_id] = (starts, goals)
        else:
            starts, goals = task_cache[task_id]

        if n > len(starts):
            raise ValueError(
                f"В задаче {task_id} запрошено {n} агентов, "
                f"но в самой задаче только {len(starts)}"
            )

        # Кэш уже с учетом (task_id, n), чтобы не пересчитывать повторные запуски
        key = (task_id, n)
        if key not in ideal_flowtime_cache:
            starts_n = starts[:n]
            goals_n = goals[:n]
            ideal_flowtime_cache[key] = total_travel_steps(
                starts_n, goals_n, speed=speed, dt=dt
            )

        ideal_flowtime = ideal_flowtime_cache[key]
        return flowtime - ideal_flowtime
    df[new_col] = df.apply(row_delay, axis=1)
    return df