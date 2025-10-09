import os

os.environ["CUDA_VISIBLE_DEVICES"] = "0"
os.environ["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import shutil

import numpy as np
import sys

# from tensorboardX import SummaryWriter

from sample_factory.algo.utils.context import global_model_factory
from sample_factory.cfg.arguments import parse_sf_args, parse_full_cfg
from sample_factory.algo.runners.runner import AlgoObserver, Runner
from sample_factory.utils.typing import Config, PolicyID
from sample_factory.algo.utils.misc import ExperimentStatus
from sample_factory.envs.env_utils import register_env
from sample_factory.utils.utils import log, experiment_dir
from sample_factory.train import make_runner

##########################################
# from sample_factory.export_onnx import export_onnx
from sf_export_onnx import export_onnx
from sf_main import parse_custom_args
##########################################

from sf_env import sf_make_camar_env

CAMAR_ENV_NAME = 'CAMAR'


def main():
    register_env(CAMAR_ENV_NAME, sf_make_camar_env)

    cfg = parse_custom_args(evaluation=True)

    ##########################################
    cfg.onnx_only_actions = False
    # cfg.onnx_only_actions = True
    ##########################################

    status = export_onnx(cfg, f"{cfg.train_dir}/{cfg.experiment}_{cfg.load_checkpoint_kind}.onnx")

    print(status)

    return status


if __name__ == '__main__':
    sys.exit(main())
