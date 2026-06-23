import os

os.environ["CUDA_VISIBLE_DEVICES"] = "0"
os.environ["XLA_PYTHON_CLIENT_PREALLOCATE"] = "false"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import sys

from sample_factory.envs.env_utils import register_env

from sf_env import sf_make_camar_env
from sf_export_onnx import export_onnx
from sf_train import _compute_env_sizing, parse_custom_args

CAMAR_ENV_NAME = 'CAMAR'


def main():
    register_env(CAMAR_ENV_NAME, sf_make_camar_env)

    cfg = parse_custom_args(evaluation=True)
    _, cfg._max_obs = _compute_env_sizing(cfg)

    ##########################################
    cfg.onnx_only_actions = False
    # cfg.onnx_only_actions = True
    ##########################################

    status = export_onnx(cfg, f"{cfg.train_dir}/{cfg.experiment}_{cfg.load_checkpoint_kind}.onnx")

    print(status)

    return status


if __name__ == '__main__':
    sys.exit(main())
