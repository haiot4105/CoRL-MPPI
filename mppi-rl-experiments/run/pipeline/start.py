"""Configuration driven tuning and evaluation pipeline (POSIX)."""
from __future__ import annotations

import argparse
import datetime
import json
import multiprocessing as mp
import os
from pathlib import Path
import queue
import re
import signal
import subprocess
import sys
import threading
import time
import traceback
import xml.etree.ElementTree as ET

import yaml

EXPERIMENTS_ROOT = Path(__file__).resolve().parents[2]


def read_yaml(path):
    with Path(path).open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected YAML mapping: {path}")
    return value


def resolve(value, base):
    return (base / str(value)).resolve()


def require_file(path):
    if not path.is_file():
        raise ValueError(f"Missing file: {path}")
    return path


def xml_sections(path):
    tree = ET.parse(require_file(path), parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    algorithms = tree.findall("algorithm")
    experiments = tree.findall("experiment")
    if len(algorithms) != 1 or len(experiments) != 1:
        raise ValueError(f"Expected one algorithm and experiment: {path}")
    if not algorithms[0].get("name"):
        raise ValueError(f"Missing algorithm name: {path}")
    return tree, algorithms[0], experiments[0]


def validate_fields(section, names, context):
    for name in names:
        if not isinstance(name, str) or sum(child.tag == name for child in section) != 1:
            raise ValueError(f"Unknown or duplicate {context} field: {name}")


def validate_weights(algorithm, xml_path, *, tuning=False):
    for field in ("rl_weights_path", "weights_path"):
        value = algorithm.findtext(field)
        if value:
            candidates = [EXPERIMENTS_ROOT.parent / "src" / "weights" / value]
            if tuning:
                candidates.append(xml_path.parent / value)
            if not any(candidate.is_file() for candidate in candidates):
                raise ValueError(f"Missing {field} '{value}' in {xml_path}")


def task_agents(path):
    agents = ET.parse(require_file(path)).find("agents")
    if agents is None or not len(agents.findall("agent")):
        raise ValueError(f"No agents in {path}")
    count = len(agents.findall("agent"))
    if int(agents.get("number", count)) != count:
        raise ValueError(f"Agent count mismatch: {path}")
    return count


def integer(value, label, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}")
    return value


def inclusive_range(raw, prefix):
    start = integer(raw[f"{prefix}_from"], f"{prefix}_from", 1 if prefix == "agents" else 0)
    stop = integer(raw[f"{prefix}_to"], f"{prefix}_to", start)
    step = integer(raw[f"{prefix}_step"], f"{prefix}_step", 1)
    return range(start, stop + 1, step)


def tuning_path(value, base):
    """Match the tuning runner's existing fallback for its own YAML paths."""
    path = resolve(value, base)
    fallback = resolve(value, EXPERIMENTS_ROOT)
    return path if path.exists() or not fallback.exists() else fallback


def load_plan(config_path):
    """Resolve and validate all inputs before creating studies or output folders."""
    config_path = require_file(Path(config_path).resolve())
    config = read_yaml(config_path)
    base = config_path.parent
    enabled = config.get("tuning", {}).get("enabled", True)
    if type(enabled) is not bool:
        raise ValueError("tuning.enabled must be a boolean")
    experiment = config.get("experiment")
    if experiment is not None and not isinstance(experiment, dict):
        raise ValueError("experiment must be a mapping")
    interval = (experiment or {}).get("every_n_trials")
    if interval is not None:
        integer(interval, "experiment.every_n_trials", 1)
    overrides = (experiment or {}).get("overrides", {})
    if not isinstance(overrides, dict):
        raise ValueError("experiment.overrides must be a mapping")
    scenarios = []
    if experiment is not None:
        for raw in experiment["scenarios"]:
            scenario = dict(raw)
            scenario["path"] = resolve(raw["path"], base)
            tasks = inclusive_range(raw, "tasks")
            integer(raw["repeat_times"], "repeat_times", 1)
            agent_fields = [f"agents_{key}" for key in ("from", "step", "to")]
            present = [raw.get(key) is not None for key in agent_fields]
            if any(present) and not all(present):
                raise ValueError("Specify all three agents_from/agents_step/agents_to")
            agents = inclusive_range(raw, "agents") if all(present) else None
            for task in tasks:
                count = task_agents(scenario["path"] / f"{task}_task.xml")
                if agents is not None and agents[-1] > count:
                    raise ValueError(f"Requested {agents[-1]} agents, task {task} has {count}")
            scenarios.append(scenario)
        if not scenarios:
            raise ValueError("experiment.scenarios must not be empty; omit experiment to skip")
    algorithms = []
    names = set()
    storages = set()
    for raw in config["algorithms"]:
        name = raw["name"]
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", name) or name in names:
            raise ValueError(f"Invalid or duplicate algorithm name: {name}")
        names.add(name)
        algorithm = dict(raw)
        if enabled:
            tuning_config = require_file(resolve(raw["tuning_config"], base))
            tuning = read_yaml(tuning_config)
            tuning_xml = tuning_path(tuning["xml_config"], tuning_config.parent)
            _, tuning_alg, tuning_exp = xml_sections(tuning_xml)
            validate_weights(tuning_alg, tuning_xml, tuning=True)
            validate_fields(tuning_alg, tuning.get("search_space", {}), "tuning algorithm")
            validate_fields(tuning_alg, tuning.get("algorithm_overrides", {}), "tuning algorithm")
            validate_fields(tuning_exp, tuning.get("experiment_overrides", {}), "tuning experiment")
            if not tuning["scenarios"]:
                raise ValueError("tuning.scenarios must not be empty")
            for scenario in tuning["scenarios"]:
                scenario_path = tuning_path(scenario["path"], tuning_config.parent)
                if not scenario["tasks"]:
                    raise ValueError("Tuning tasks must not be empty")
                integer(scenario.get("retry", 1), "retry", 1)
                for task in scenario["tasks"]:
                    integer(task, "task")
                    task_agents(scenario_path / f"{task}_task.xml")
            integer(tuning["study"].get("n_trials", 100), "n_trials", 1)
            storage = tuning["study"].get("storage")
            if storage and storage.startswith("sqlite:///"):
                storage_path = resolve(storage.removeprefix("sqlite:///"), tuning_config.parent)
                storages.add(f"sqlite:///{storage_path}")
            algorithm["tuning_config"] = tuning_config
            xml_path = require_file(resolve(raw["template_xml"], base))
            _, alg, exp = xml_sections(xml_path)
            if alg.get("name") != tuning_alg.get("name"):
                raise ValueError(f"Tuning/template algorithm mismatch: {tuning_xml} and {xml_path}")
            sampled = [name for name, spec in tuning.get("search_space", {}).items()
                       if spec.get("type", "float") != "fixed"]
            validate_fields(alg, sampled, "template algorithm")
        else:
            xml_path = require_file(resolve(config["tuning"]["configs_dir"], base) / f"{name}_config.xml")
            _, alg, exp = xml_sections(xml_path)
        validate_fields(exp, overrides, "experiment override")
        validate_weights(alg, xml_path)
        algorithm["xml_path"] = xml_path
        algorithms.append(algorithm)
    if not algorithms:
        raise ValueError("algorithms must not be empty")
    limit = config.get("execution", {}).get("max_parallel_algorithms", len(algorithms))
    integer(limit, "max_parallel_algorithms", 1)
    output = config.get("output", {})
    prefix = output.get("run_prefix", "tuning")
    if not isinstance(prefix, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", prefix):
        raise ValueError("Invalid output.run_prefix")
    run_name = prefix + datetime.datetime.now().strftime("-%Y-%m-%d-%H-%M-%S")
    return dict(algorithms=algorithms, enabled=enabled, overrides=overrides, interval=interval,
                scenarios=scenarios, limit=limit, storages=sorted(storages),
                configs_dir=resolve(output.get("configs_dir", "../../../tasks/configs"), base) / run_name,
                logs_dir=resolve(output.get("logs_dir", Path(__file__).resolve().parent / "logs"), base) / run_name,
                results_dir=resolve(output.get("results_dir", "../../../results"), base) / run_name)


def generate_xml(source, destination, best_params, overrides):
    """Change only requested field values, preserving XML comments and attributes."""
    tree, algorithm, experiment = xml_sections(source)
    validate_fields(algorithm, best_params, "algorithm")
    validate_fields(experiment, overrides, "experiment")
    for section, values in ((algorithm, best_params), (experiment, overrides)):
        for key, value in values.items():
            section.find(key).text = json.dumps(value) if not isinstance(value, str) else value
    tree.write(destination, encoding="utf-8", xml_declaration=True)


def scenario_command(scenario, name, configs_dir, results_dir):
    command = [sys.executable, "-u", str(EXPERIMENTS_ROOT / "run" / "multiple_run.py"),
               str(scenario["path"]), str(configs_dir), str(results_dir)]
    command += [str(scenario[key]) for key in ("tasks_from", "tasks_step", "tasks_to", "repeat_times")]
    command += ["--alg", name]
    for key in ("agents_from", "agents_step", "agents_to"):
        if scenario.get(key) is not None:
            command += ["--" + key, str(scenario[key])]
    return command


def run_experiments(name, run_name, plan, events):
    errors = []
    for index, scenario in enumerate(plan["scenarios"], 1):
        label = f"scenario {index}/{len(plan['scenarios'])}: {scenario['path'].name}"
        if run_name != name:
            label = f"{run_name} {label}"
        events.put((name, label + " started"))
        # Separate directories only for names that would collide in multiple_run.
        basename = scenario["path"].name.replace("-", "_")
        duplicate = any(s["path"].name.replace("-", "_") == basename
                        for s in plan["scenarios"][:index - 1])
        results = plan["results_dir"] / f"scenario-{index}" if duplicate else plan["results_dir"]
        results.mkdir(exist_ok=True)
        try:
            command = scenario_command(scenario, run_name, plan["configs_dir"], results)
            print("Command:", command, flush=True)
            subprocess.run(command, cwd=EXPERIMENTS_ROOT, check=True)
            events.put((name, label + " finished"))
        except Exception as error:
            traceback.print_exc()
            errors.append(f"{label}: {error}")
            events.put((name, label + f" FAILED: {error}"))
    return errors


def algorithm_worker(algorithm, plan, events):
    os.setsid()
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    name = algorithm["name"]
    started = time.monotonic()
    errors = []
    with (plan["logs_dir"] / f"{name}.log").open("w", buffering=1) as log:
        os.dup2(log.fileno(), 1)
        os.dup2(log.fileno(), 2)
        last_params = None
        last_run = None

        def report(message):
            print(message, flush=True)
            events.put((name, message))

        def evaluate(best, step=None):
            nonlocal last_params, last_run
            run_name = name if step is None else f"{name}_{step}"
            destination = plan["configs_dir"] / f"{run_name}_config.xml"
            generate_xml(algorithm["xml_path"], destination, best, plan["overrides"])
            events.put((name, f"XML ready: {destination}"))
            if best == last_params:
                report(f"{run_name}: unchanged best parameters, skipping experiments; results: {last_run}_result_*")
                return

            failures = run_experiments(name, run_name, plan, events)
            errors.extend(failures)
            if not failures:
                last_params = best
                last_run = run_name

        try:
            best = {}
            if plan["enabled"]:
                events.put((name, "tuning started"))
                from ..tuning.start import run_tuning
                tuning_config = read_yaml(algorithm["tuning_config"])
                total = tuning_config["study"].get("n_trials", 100)
                completed = 0
                callback_lock = threading.Lock()

                def progress(study, trial):
                    nonlocal completed
                    with callback_lock:
                        completed += 1
                        if completed % 10 == 0:
                            try:
                                best_value = study.best_value
                            except ValueError:
                                best_value = "no completed trial"
                            events.put((name, f"tuning: {completed}/{total} trials finished; best={best_value}"))

                def checkpoint(study, step):
                    try:
                        trial = study.best_trial
                    except ValueError:
                        report(f"After {step} trials: no completed trial, skipping experiments")
                        return
                    report(f"After {step} trials: best trial #{trial.number}, value={trial.value}")
                    evaluate(trial.params, step)

                study = run_tuning(str(algorithm["tuning_config"]), callbacks=[progress],
                                   trial_interval=plan["interval"], on_interval=checkpoint)
                best = study.best_params
                report(f"best trial #{study.best_trial.number}: value={study.best_value}; params={best}")
                events.put((name, "tuning finished"))
            evaluate(best)
        except Exception as error:
            traceback.print_exc()
            errors.append(str(error))
            events.put((name, f"FAILED: {error}"))
        finally:
            events.put((name, "done", errors, time.monotonic() - started))


def stop_workers(workers):
    # Signal groups even when their leaders have already exited: pools may survive.
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for worker in workers:
            try:
                os.killpg(worker.pid, sig)
            except ProcessLookupError:
                if worker.is_alive():
                    os.kill(worker.pid, sig)
        deadline = time.monotonic() + 2
        for worker in workers:
            worker.join(max(0, deadline - time.monotonic()))


def run_pipeline(config_path):
    started = time.monotonic()
    plan = load_plan(config_path)
    # Optuna schema creation is not safe concurrently against an empty SQLite DB.
    if plan["enabled"] and plan["storages"]:
        from optuna.storages import RDBStorage
        for storage in plan["storages"]:
            Path(storage.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
            RDBStorage(storage)
    plan["configs_dir"].mkdir(parents=True, exist_ok=False)
    plan["results_dir"].mkdir(parents=True, exist_ok=False)
    plan["logs_dir"].mkdir(parents=True, exist_ok=False)
    print(f"Configs: {plan['configs_dir']}\nResults: {plan['results_dir']}\nLogs: {plan['logs_dir']}", flush=True)
    context = mp.get_context("spawn")
    events = context.Queue()
    workers = []
    finished = set()
    released = set()
    dead_seen = set()
    crashes = set()
    errors = []
    pending = iter(plan["algorithms"])
    interrupted = False

    def launch_next():
        algorithm = next(pending, None)
        if algorithm is None:
            return
        worker = context.Process(target=algorithm_worker, args=(algorithm, plan, events), name=algorithm["name"])
        worker.start()
        workers.append(worker)

    def release_slot(name):
        if name not in released:
            released.add(name)
            launch_next()

    def record_crash(worker):
        crashes.add(worker.name)
        message = f"{worker.name}: worker exited unexpectedly ({worker.exitcode})"
        errors.append(message)
        print(f"ERROR: {message}", flush=True)
        with (plan["logs_dir"] / f"{worker.name}.log").open("a") as log:
            log.write("\n" + message + "\n")

    try:
        for _ in range(min(plan["limit"], len(plan["algorithms"])) if plan["enabled"] else len(plan["algorithms"])):
            launch_next()
        while len(finished) < len(plan["algorithms"]):
            try:
                event = events.get(timeout=0.2)
                name, message = event[:2]
                if message == "done":
                    finished.add(name)
                    errors.extend(f"{name}: {error}" for error in event[2])
                    print(f"[{name}] finished in {event[3]:.1f}s; errors: {len(event[2])}", flush=True)
                    release_slot(name)
                else:
                    print(f"[{name}] {message}", flush=True)
                    if message == "tuning finished":
                        release_slot(name)
            except queue.Empty:
                for worker in list(workers):
                    if worker.exitcode is not None and worker.name not in finished:
                        # Give the queue another complete pass after observing exit.
                        if worker.name not in dead_seen:
                            dead_seen.add(worker.name)
                            continue
                        finished.add(worker.name)
                        record_crash(worker)
                        release_slot(worker.name)
        for worker in workers:
            worker.join()
            if worker.exitcode and worker.name not in crashes:
                record_crash(worker)
    except KeyboardInterrupt:
        interrupted = True
        print("Interrupted; stopping algorithms and their experiment pools.", flush=True)
    finally:
        previous_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
        try:
            stop_workers(workers)
            events.close()
        finally:
            signal.signal(signal.SIGINT, previous_handler)
    print(f"Pipeline finished in {time.monotonic() - started:.1f}s; errors: {len(errors)}", flush=True)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 130 if interrupted else int(bool(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", help="Pipeline YAML (paths relative to this file)")
    args = parser.parse_args()
    try:
        return run_pipeline(args.config)
    except KeyboardInterrupt:
        return 130
    except (ValueError, KeyError, OSError, ET.ParseError) as error:
        print(f"Pipeline configuration error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
