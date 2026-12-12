from typing import Tuple, List
import numpy as np
from scipy.spatial import KDTree
from sys import float_info
from multiprocessing import Pool
from datetime import datetime
import multiprocessing as mp
import argparse
import os
import copy
from pathlib import Path

from utils.dyn_models import get_dynamics
from utils.experiment import Experiment
from utils.unc_exp_params import UncertaintyExperimentParams
from utils.exp_results import ExperimentResults

from mppi_rl.params import *
from mppi_rl.controllers import *

import manavlib.io.xml_io as xml_io
import manavlib.common.params  as ma_params


ma_params.ExperimentParams = UncertaintyExperimentParams



def parse_args():
    parser = argparse.ArgumentParser(
        description="Script for experimental evaluation of collision avoidance methods with several XML-files"
    )
    parser.add_argument("indir", type=str, help="Input dir with files")
    parser.add_argument("configdir", type=str, help="Input dir with configs")
    parser.add_argument("resultsdir", type=str, help="Output dir for results")
    parser.add_argument("tasks_from", type=int, help="Task id to begin from")
    parser.add_argument("tasks_step", type=int, help="Task id step")
    parser.add_argument("tasks_to", type=int, help="Task id to end with")
    parser.add_argument(
        "repeat_times", type=int, help="The number of repetition of every task"
    )
    parser.add_argument("--agents_from", required=False, type=int, default=None)
    parser.add_argument("--agents_step", required=False, type=int, default=None)
    parser.add_argument("--agents_to", required=False, type=int, default=None)
    parser.add_argument("--alg", required=False, type=str, default="mppi_ca")
    args = parser.parse_args()
    return args

def run_exp(experiment_obj) -> ExperimentResults:
    return experiment_obj.start_threaded()


def main():
    weights_dir = Path(__file__).resolve().parents[2] / "src" / "weights"
    mp.set_start_method("fork")
    args = parse_args()


    agents_from = args.agents_from
    agents_step = args.agents_step
    agents_to = args.agents_to

    alg_name = args.alg

    use_variable_agents_num = (
        (agents_from is not None)
        and (agents_step is not None)
        and (agents_to is not None)
    )
    if use_variable_agents_num:
        print(
            f"Agents from {agents_from} to {agents_to} with step {agents_step} will be used"
        )
    else:
        print(
            f"Agents num parameters not specified. The number of agents from xml file will be used"
        )
        agents_from = 1
        agents_step = 1
        agents_to = 1

    tasks_from = args.tasks_from
    tasks_step = args.tasks_step
    tasks_to = args.tasks_to
    repeat_times = args.repeat_times

    tasks_dir = args.indir
    configs_dir = args.configdir
    resultsdir = args.resultsdir

    scenario = Path(tasks_dir).name.replace('-', '_')
    today = datetime.now()
    now_day_time = today.strftime("%d_%m_%Y_%H_%M_%S")
    result_file_path = os.path.join(resultsdir, f"{alg_name}_result_{scenario}_{now_day_time}.txt")
    result_file = open(result_file_path, "w+")
    
    config_file = os.path.join(configs_dir, f"{alg_name}_config.xml")

    exp_params, alg_params = xml_io.read_xml_config(config_file)    
            
    path_field = "rl_weights_path" if hasattr(alg_params, "rl_weights_path") else "weights_path"
    if getattr(alg_params, path_field, None) is not None:
        weights_path = weights_dir / getattr(alg_params, path_field)
        assert weights_path.exists(), "Weights file does not exist!"
        setattr(alg_params, path_field, str(weights_path.absolute()))
    
    if not isinstance(exp_params, UncertaintyExperimentParams):
        unc_exp_params = UncertaintyExperimentParams()
        for key, value in exp_params.__dict__.items():
            unc_exp_params.__setattr__(key, value)
        exp_params = unc_exp_params

    header_str = "{:<10} {:<10} {:<10} {:<10} {:<10} {:<10} {:<10} {:<10} {:<10}".format(
        "number", "success", "collisions", "makespan", "flowtime", "delay", "time", "task_id", "seed"
    )

    print(f"Begin for tasks: {tasks_from} - {tasks_to}")

    print(header_str)
    result_file.write(header_str + "\n")

    for task_id in range(tasks_from, tasks_to + 1, tasks_step):
        for agents_num in range(agents_from, agents_to + 1, agents_step):
            task_file = os.path.join(tasks_dir, f"{task_id}_task.xml")
                    
            default_agent_params, start_states, goal_states, agents_params = xml_io.read_xml_agents(task_file)
                
            if not use_variable_agents_num:
                agents_num = len(start_states)

            agent_models = [
                get_dynamics(agents_params[i])(agents_params[i]) for i in range(agents_num)
            ]
            
            experiments = []
            for rt in range(repeat_times):
                curr_exp_params = copy.copy(exp_params)
                if curr_exp_params.seed >= 0:
                    curr_exp_params.seed += rt
                experiments.append(Experiment(
                    start_states[:agents_num],
                    goal_states[:agents_num],
                    agents_num,
                    copy.copy(agents_params[:agents_num]),
                    copy.copy(alg_params),
                    curr_exp_params,
                    agent_models[:agents_num],
                    False,
                    False,
                    True
                ))
                

            
            processes = max(min(os.cpu_count() // agents_num, repeat_times), 1) # pyright: ignore[reportOptionalOperand]
            with Pool(processes=processes) as pool:
    
                for res in pool.imap_unordered(run_exp, experiments, chunksize=1):        
                    summary_str = "{:<10} {:<10} {:<10} {:<10} {:<10} {:<10} {:<10.3f} {:<10} {:<10}".format(
                        agents_num, res.success, res.collisions, res.steps, res.flowtime, res.travel_delay, res.sim_time, task_id, res.seed
                    )
                    print(summary_str)
                    result_file = open(result_file_path, "a")
                    result_file.write(summary_str + "\n")
                    result_file.close()
                    

if __name__ == "__main__":
    main()
