import os

os.environ["CUDA_VISIBLE_DEVICES"] = "0"
os.environ["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import shutil

import numpy as np
import sys

from tensorboardX import SummaryWriter

from sample_factory.algo.utils.context import global_model_factory
from sample_factory.cfg.arguments import parse_sf_args, parse_full_cfg
from sample_factory.algo.runners.runner import AlgoObserver, Runner
from sample_factory.utils.typing import Config, PolicyID
from sample_factory.algo.utils.misc import ExperimentStatus
from sample_factory.envs.env_utils import register_env
from sample_factory.utils.utils import log, experiment_dir
from sample_factory.train import make_runner

from sf_env import sf_make_camar_env

CAMAR_ENV_NAME = 'CAMAR'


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

    # parser.set_defaults(
    #     gamma=0.99,
    #     learning_rate=1e-4,
    #     recurrence=32,
    #     rollout=32,
    #     train_for_env_steps=1000_000_000,
    #     ppo_epochs=1,
    #     exploration_loss_coeff=0.01,
    #     batch_size=2048,
    #     max_grad_norm=5.0,
    #     num_envs_per_worker=2,
    #     num_workers=32,
    #     rnn_size=128,
    #     nonlinearity='relu',
    #     actor_critic_share_weights=True,
    #     normalize_input=False,
    #     encoder_mlp_layers=[512, 512, 512],
    #     decoder_mlp_layers=[256, ],
    #     value_bootstrap=False,
    # )

    parser.set_defaults(
        # rollout=200_000 * 32,
        recurrence=32,
        # rollout=32,
        rollout=512,
        ppo_epochs=2,
        # ppo_epochs=1,
        # batch_size=2048 * 16,
        batch_size=1024 * 8,
        # num_batches_per_epoch=1,
        num_batches_per_epoch=256,
        exploration_loss_coeff=0.001,
        # train_for_env_steps=10_000_000_000,
        train_for_env_steps=20_000_000 * 36 * 3,
        batched_sampling=True,
        with_vtrace=False,
        num_workers=1,
        num_inference_workers=1,
        num_envs_per_worker=1,
        worker_num_splits=1,
        actor_worker_gpus=[0, ],
        env_gpu_actions=True,
        env_gpu_observations=True,
        # async_rl=False,
        async_rl=False,
        serial_mode=True,
    )

    # Experiment control, reporting, and statistics
    parser.set_defaults(
        # experiment='terran_5_vs_5',
        restart_behavior='overwrite',
        # with_wandb=False,
        with_wandb=True,
        wandb_project='sf_proj_cont_marl',
        # heartbeat_reporting_interval=1000,
        # experiment_summaries_interval=100,
        use_record_episode_statistics=True,
        save_best_metric='SR',
        keep_checkpoints=1,
        # stats_avg=100,
    )

def add_extra_params(parser):
    p = parser
    # p.add_argument("--scenario", default='terran_5_vs_5', type=str, help="Default scenario")
    # p.add_argument("--wandb_save_weights", default=True, type=bool, help="Default scenario")
    p.add_argument("--config_folder_path", default="env_configs", type=str, help="Circle Scenario")
    p.add_argument("--num_envs", default=128, type=int, help="Number of parallel environments")
    p.add_argument("--env_seed", default=0, type=int, help="Random seed")


def parse_custom_args(argv=None, exp_cfg: dict = None, evaluation=False):
    sys.argv.extend(['--env', CAMAR_ENV_NAME])
    parser, cfg = parse_sf_args(argv, evaluation=evaluation)
    add_extra_params(parser)
    override_default_params(parser)
    if exp_cfg is not None:
        parser.set_defaults(**exp_cfg)

    final_cfg = parse_full_cfg(parser)
    return final_cfg


def main():
    register_env(CAMAR_ENV_NAME, sf_make_camar_env)

    cfg = parse_custom_args()
    cfg, runner = make_runner(cfg)
    register_msg_handlers(cfg, runner)
    status = runner.init()

    if status == ExperimentStatus.SUCCESS:
        status = runner.run()

    # if cfg.with_wandb and cfg.wandb_save_weights:
    #     path = experiment_dir(cfg=cfg)
    #     zip_name = str(path)
    #     shutil.make_archive(zip_name, 'zip', path)
    #     import wandb
    #     wandb.save(zip_name + '.zip')
    #     wandb.finish()

    return status


if __name__ == '__main__':
    sys.exit(main())
