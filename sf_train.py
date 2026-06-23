import os

os.environ["CUDA_VISIBLE_DEVICES"] = "0"
os.environ["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True" # deprecated?
os.environ["PYTORCH_ALLOC_CONF"] = "expandable_segments:True"

import argparse
from glob import glob

import numpy as np
import sys
import yaml

from tensorboardX import SummaryWriter

from sample_factory.cfg.arguments import parse_sf_args, parse_full_cfg
from sample_factory.algo.runners.runner import AlgoObserver, Runner
from sample_factory.utils.typing import Config, PolicyID
from sample_factory.algo.utils.misc import ExperimentStatus
from sample_factory.envs.env_utils import register_env
from sample_factory.utils.utils import log
from sample_factory.train import make_runner

from sf_env import sf_make_camar_env

CAMAR_ENV_NAME = 'CAMAR'


def _allocate_num_envs_with_proportions(total_num_envs: int, proportions):
    total_num_envs = int(total_num_envs)
    weights = [float(p) for p in proportions]
    assert len(weights) > 0, "num_envs_proportions must be non-empty"
    assert all(p >= 0.0 for p in weights), "num_envs_proportions values must be non-negative"

    weight_sum = sum(weights)
    assert weight_sum > 0.0, "sum(num_envs_proportions) must be > 0"

    raw_alloc = [total_num_envs * (w / weight_sum) for w in weights]
    base_alloc = [int(x) for x in raw_alloc]
    remainder = total_num_envs - sum(base_alloc)

    fractional = [(raw - base, idx) for idx, (raw, base) in enumerate(zip(raw_alloc, base_alloc))]
    fractional.sort(key=lambda t: (-t[0], t[1]))
    for _, idx in fractional[:remainder]:
        base_alloc[idx] += 1

    return base_alloc


def _resolve_num_envs_per_config(total_num_envs, yaml_num_envs, infer_from_yaml_proportions: bool):
    if total_num_envs is not None:
        total = int(total_num_envs)
        if infer_from_yaml_proportions:
            assert all(n is not None for n in yaml_num_envs), (
                "num_envs_proportions=True requires `num_envs` to be set in every env config YAML"
            )
            return _allocate_num_envs_with_proportions(total, [int(n) for n in yaml_num_envs])

        per_env, remainder = divmod(total, len(yaml_num_envs))
        return [per_env + (1 if i < remainder else 0) for i in range(len(yaml_num_envs))]

    assert not infer_from_yaml_proportions, (
        "num_envs_proportions=True requires --num_envs to provide a total to scale to"
    )
    assert all(n is not None for n in yaml_num_envs), (
        "num_envs must be set either via --num_envs/cfg.num_envs or in every env config YAML"
    )
    return [int(n) for n in yaml_num_envs]


def _num_agents_of(cfg_dict):
    map_kwargs = cfg_dict["map_kwargs"]
    if cfg_dict["map_generator"] == "generic_circle_cont":
        return map_kwargs["num_corridors"] * map_kwargs["num_lines"] * map_kwargs["num_agents_per_line"]
    return map_kwargs["num_agents"]


def _compute_env_sizing(cfg):
    config_paths = sorted(glob(f"{cfg.config_folder_path}/*.yaml"))
    assert len(config_paths) > 0, f"no yaml configs found in {cfg.config_folder_path}"

    configs = []
    config_names = []
    for config_path in config_paths:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        configs.append(config)
        config_names.append(os.path.basename(config_path))

    yaml_num_envs = [config.get("num_envs") for config in configs]
    infer_from_yaml_proportions = bool(getattr(cfg, "num_envs_proportions", False))
    num_envs_per_config = _resolve_num_envs_per_config(
        total_num_envs=cfg.num_envs,
        yaml_num_envs=yaml_num_envs,
        infer_from_yaml_proportions=infer_from_yaml_proportions,
    )

    if infer_from_yaml_proportions:
        log.debug(
            "num_envs_proportions=True, using YAML `num_envs` as weights: "
            f"{list(zip(config_names, yaml_num_envs))}"
        )
    log.debug(
        "num_env allocation for sizing (config_name, num_envs): "
        f"{list(zip(config_names, num_envs_per_config))}"
    )

    total_flat_agents = sum(
        _num_agents_of(config) * n_envs_i for config, n_envs_i in zip(configs, num_envs_per_config)
    )
    max_obs_val = int(configs[0]["max_obs"])
    assert all(int(config["max_obs"]) == max_obs_val for config in configs), "all configs must have same max_obs"

    return total_flat_agents, max_obs_val


def camar_extra_summaries(runner: Runner, policy_id: PolicyID, summary_writer: SummaryWriter, env_steps: int):
    cfg = runner.cfg
    policy_avg_stats = runner.policy_avg_stats
    for key in policy_avg_stats:
        if key not in ["SR", "FT", "MS", "CO"]:
            continue

        avg = np.mean(np.array(policy_avg_stats[key]))
        summary_writer.add_scalar(key, avg, env_steps)
        log.debug(f'{key}: {round(float(avg), 3)}')

    # log.debug(f"Available metrics: {policy_avg_stats.keys()}")


class CamarExtraSummariesObserver(AlgoObserver):
    def extra_summaries(self, runner: Runner, policy_id: PolicyID, writer: SummaryWriter, env_steps: int) -> None:
        camar_extra_summaries(runner, policy_id, writer, env_steps)


def register_msg_handlers(cfg: Config, runner: Runner):
    runner.register_observer(CamarExtraSummariesObserver())


def override_default_params(parser):
    # Training, optimization, environment, and parallelization parameters

    parser.set_defaults(
        exploration_loss_coeff=0.0036,
        gae_lambda=0.93,
        gamma=0.99,
        learning_rate=5e-05,
        num_epochs=1,

        collision_coef=4.6,
        on_goal_coef=1.75,
        pos_shaping_factor=3.7,
        social_coef=4.0,
        personal_space_coef=3.0,

        recurrence=64,
        rollout=512,
        stay2terminate=10,
        value_loss_coeff=0.75,
        batch_size=1024,
        num_batches_per_epoch=2048,
        train_for_env_steps=60_000_000,
        batched_sampling=True,
        with_vtrace=False,
        num_workers=1,
        num_inference_workers=1,
        num_envs_per_worker=1,
        worker_num_splits=1,
        actor_worker_gpus=[0, ],
        env_gpu_actions=True,
        env_gpu_observations=True,
        async_rl=False,
        serial_mode=True,
    )

    # Experiment control, reporting, and statistics
    parser.set_defaults(
        restart_behavior='overwrite',
        with_wandb=False,
        wandb_project='corl_mppi_rl_training',
        # heartbeat_reporting_interval=1000,
        # experiment_summaries_interval=100,
        use_record_episode_statistics=True,
        save_best_metric='SR',
        keep_checkpoints=2,
        stats_avg=100,
    )

def add_extra_params(parser):
    p = parser
    p.add_argument("--config_folder_path", default="configs/diffdrive", type=str, help="Folder with CAMAR env YAML files")

    p.add_argument("--num_envs", default=128, type=int, help="Number of parallel environments")
    p.add_argument(
        "--num_envs_proportions",
        action=argparse.BooleanOptionalAction,
        default=False,
        help=(
            "If set, infer per-config num_env weights from YAML `num_envs` and scale to --num_envs total. "
            "If unset, split --num_envs equally."
        ),
    )
    p.add_argument("--env_seed", default=0, type=int, help="Random seed")
    p.add_argument("--stay2terminate", default=10, type=int, help="number of steps to stay on the goal to terminate")

    p.add_argument("--on_goal_coef", default=1.75, type=float, help="coefficient for the on_goal reward")
    p.add_argument("--collision_coef", default=4.6, type=float, help="coefficient for the collision penalty")
    p.add_argument("--pos_shaping_factor", default=3.7, type=float, help="factor for the position shaping reward")
    p.add_argument("--social_coef", default=4.0, type=float, help="coefficient for the social reward")
    p.add_argument("--personal_space_coef", default=3.0, type=float, help="coefficient for the personal space in reward")

    p.add_argument("--wandb_unique_id", default=None, type=str, help="optional wandb run id/name")

    p.add_argument(
        "--curr_steps",
        type=int,
        nargs="+",
        required=False,
        help="number of steps on each curriculum iteration",
        default=[
            60_000_000,
        ],
    )
    p.add_argument(
        "--curr_seconds",
        type=int,
        nargs="+",
        required=False,
        help="number of seconds on each curriculum iteration",
        default=[
            1800, # 30 minutes
            # 9000, # 30 minutes
            # 1800, # 30 minutes
            # 1800, # 30 minutes
            # 1800, # 30 minutes
            # 1800, # 30 minutes
        ],
    )



def parse_custom_args(argv=None, exp_cfg: dict = None, evaluation=False):
    sys.argv.extend(['--env', CAMAR_ENV_NAME])
    parser, cfg = parse_sf_args(argv, evaluation=evaluation)
    add_extra_params(parser)
    override_default_params(parser)
    if exp_cfg is not None:
        parser.set_defaults(**exp_cfg)

    final_cfg = parse_full_cfg(parser)

    if final_cfg.recurrence > final_cfg.rollout:
        final_cfg.recurrence = final_cfg.rollout

    return final_cfg

def run_iter(runner, status, cfg):
    del cfg
    if status == ExperimentStatus.SUCCESS:
        return runner.run()
    log.error(f"Training did not initialize successfully (status={status}).")
    return status


def main():

    register_env(CAMAR_ENV_NAME, sf_make_camar_env)

    cfg = parse_custom_args()

    total_flat_agents, cfg._max_obs = _compute_env_sizing(cfg)
    cfg.num_batches_per_epoch = int((total_flat_agents * cfg.rollout) / cfg.batch_size)

    assert len(cfg.curr_steps) == len(cfg.curr_seconds), "curr_steps and curr_seconds must have the same length"

    for i, (steps, seconds) in enumerate(zip(cfg.curr_steps, cfg.curr_seconds)):
        if i == 0:
            cfg.train_for_env_steps = steps
            # cfg.train_for_seconds = seconds
            cfg.restart_behavior = 'overwrite'
        else:
            cfg.train_for_env_steps += steps
            # cfg.train_for_seconds += seconds
            cfg.restart_behavior = 'resume'

        cfg, runner = make_runner(cfg)

        if i == 0:
            cfg.train_for_env_steps = steps
            # cfg.train_for_seconds = seconds
            cfg.restart_behavior = 'overwrite'
        else:
            cfg.train_for_env_steps += steps
            # cfg.train_for_seconds += seconds
            cfg.restart_behavior = 'resume'

        register_msg_handlers(cfg, runner)
        status = runner.init()
        status = run_iter(runner, status, cfg)

    return status


if __name__ == '__main__':
    sys.exit(main())
