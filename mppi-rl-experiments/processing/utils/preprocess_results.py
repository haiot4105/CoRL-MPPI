import numpy as np
import pandas as pd
import os
import itertools
import re
import scipy.stats as st

def _resolve_result_file(scenario, algorithm_name, path):
    if scenario is None:
        return os.path.join(path, f"{algorithm_name}_res.txt")

    legacy_file = os.path.join(path, f"{algorithm_name}_result_{scenario.lower()}.txt")
    if os.path.exists(legacy_file):
        return legacy_file

    prefix = f"{algorithm_name}_result_{scenario.lower()}_scenario"
    candidates = []
    timestamp_pattern = re.compile(r"(\d{2}_\d{2}_\d{4}_\d{2}_\d{2}_\d{2})\.txt$")

    for file_name in os.listdir(path):
        if not file_name.startswith(prefix) or not file_name.endswith(".txt"):
            continue

        full_path = os.path.join(path, file_name)
        match = timestamp_pattern.search(file_name)
        timestamp = match.group(1) if match else ""
        candidates.append((timestamp, file_name, full_path))

    if candidates:
        candidates.sort()
        return candidates[-1][2]

    return legacy_file

def read_results(scenario, algorithms, path):
    results = []
    for algoritm_name in algorithms:
        res_file = _resolve_result_file(scenario, algoritm_name, path)
        df = pd.read_csv(res_file, sep=r"\s+")
        results.append(df)
    return results


def compute_global_metrics(results, legend=None, forbidden_tasks=None, forbidden_agents=None):
    if legend is None:
        legend = list(range(len(results)))
    
    global_metrics = []
    
    for algo_name, df_orig in zip(legend, results):
        df = df_orig.copy()
        
        mask = pd.Series(True, index=df.index)
        if forbidden_tasks is not None:
            mask &= ~df["task_id"].isin(forbidden_tasks)
        if forbidden_agents is not None:
            mask &= ~df["number"].isin(forbidden_agents)
        
        df = df.loc[mask].copy()
        
        if len(df) == 0:
            global_metrics.append({
                "algorithm": algo_name,
                "success_rate": np.nan,
                "collision_rate": np.nan,
                "runs_total": 0
            })
            continue
        
        df["success"] = (df["success"] >= 1).astype(int)
        df["collisions"] = (df["collisions"] > 0).astype(int)
        df.loc[df["collisions"] > 0, "success"] = 0
    
        success_rate = df["success"].mean() * 100.0
        collision_rate = df["collisions"].mean() * 100.0
        runs_total = len(df)
        
        global_metrics.append({
            "algorithm": algo_name,
            "success_rate": success_rate,
            "collision_rate": collision_rate,
            "runs_total": runs_total
        })
    
    result_df = pd.DataFrame(global_metrics)
    result_df = result_df.set_index("algorithm")
    
    return result_df



def compute_global_av_metrics(
    results,
    forbidden_tasks=None,
    forbidden_agents=None,
    quality_metrics=("makespan", "flowtime"),
    min_success_runs_per_task=1,
    min_tasks_pct=0.0,
    legend=None,
    baseline_algorithm=None,
):

    if legend is None:
        legend = list(range(len(results)))

    filtered_results = []
    filtered_pairs = []
    for df_orig in results:
        df = df_orig.copy()

        mask = pd.Series(True, index=df.index)
        if forbidden_tasks is not None:
            mask &= ~df["task_id"].isin(forbidden_tasks)
        if forbidden_agents is not None:
            mask &= ~df["number"].isin(forbidden_agents)

        df = df.loc[mask].copy()
        filtered_results.append(df)
        filtered_pairs.append(df[["number", "task_id"]].drop_duplicates())

    if len(filtered_pairs) == 0:
        return pd.DataFrame(index=pd.Index(legend, name="algorithm")), []

    all_tasks_df = pd.concat(filtered_pairs, ignore_index=True).drop_duplicates()
    all_tasks = set(map(tuple, all_tasks_df[["number", "task_id"]].to_numpy()))
    tasks_total = len(all_tasks)

    task_level = []
    processed_results = []
    solved_tasks_by_algo = []

    for df in filtered_results:
        df = df.copy()

        df["collisions"] = (df["collisions"] > 0).astype(int)
        df.loc[df["collisions"] > 0, "success"] = 0
        df["success"] = (df["success"] >= 1).astype(int)

        for m in quality_metrics:
            if m in df.columns:
                df.loc[df["success"] == 0, m] = pd.NA

        processed_results.append(df)

        g = df.groupby(["number", "task_id"], sort=True)
        tdf = pd.DataFrame(index=g.size().index)
        tdf["repeat_total"] = g.size()
        tdf["success_runs"] = g["success"].sum()
        tdf["success_rate"] = g["success"].mean() * 100.0

        tdf["collision_runs"] = g["collisions"].sum()
        tdf["collision_rate"] = g["collisions"].mean() * 100.0

        for m in quality_metrics:
            if m in df.columns:
                tdf[m] = g[m].mean()
                tdf[f"{m}_std"] = g[m].std()

        solved_mask = tdf["success_runs"] >= min_success_runs_per_task
        tdf["is_solved_N"] = solved_mask.astype(int)

        if len(tdf) > 0:
            solved_df = tdf.loc[solved_mask].reset_index()[["number", "task_id"]]
            solved_tasks = set(map(tuple, solved_df[["number", "task_id"]].to_numpy()))
        else:
            solved_tasks = set()

        solved_tasks_by_algo.append(solved_tasks)
        task_level.append(tdf)

    coverage_pct = []
    eligible_algos = []
    for i, solved_tasks in enumerate(solved_tasks_by_algo):
        pct = (len(solved_tasks) / tasks_total * 100.0) if tasks_total > 0 else 0.0
        coverage_pct.append(pct)
        if pct >= float(min_tasks_pct):
            eligible_algos.append(i)

    if len(eligible_algos) == 0:
        common_tasks = set()
    else:
        common_tasks = None
        for i in eligible_algos:
            solved_i = solved_tasks_by_algo[i]
            common_tasks = solved_i if common_tasks is None else (common_tasks & solved_i)
        common_tasks = common_tasks if common_tasks is not None else set()

    common_cnt = len(common_tasks)
    rows = []

    for i, algo_name in enumerate(legend):
        eligible = i in eligible_algos
        base = {
            "algorithm": algo_name,
            "tasks_total": tasks_total,
            "tasks_solved_pct_of_all": coverage_pct[i] if i < len(coverage_pct) else 0.0,
            "tasks_common_used": common_cnt,
        }

        if (not eligible) or common_cnt == 0:
            out = {**base}
            out["success"] = None
            out["collision_rate"] = None
            for m in quality_metrics:
                out[m] = None
                out[f"{m}_std"] = None
            rows.append(out)
            continue

        common_index = pd.MultiIndex.from_tuples(
            sorted(common_tasks), names=["number", "task_id"]
        )
        sub = task_level[i].reindex(common_index)

        out = {**base}
        orig_df = processed_results[i]
        task_index = pd.MultiIndex.from_frame(orig_df[["number", "task_id"]])
        mask = task_index.isin(common_index)

        out["success"] = orig_df.loc[mask, "success"].mean() * 100.0
        out["collision_rate"] = orig_df.loc[mask, "collisions"].mean() * 100.0

        mask &= (orig_df["success"] >= 1).to_numpy()
        for m in quality_metrics:
            if m in sub.columns:
                values = orig_df.loc[mask, m].dropna()
                out[m] = values.mean()
                out[f"{m}_std"] = values.std() if len(values) > 0 else np.nan

        rows.append(out)

    result_df = pd.DataFrame(rows).set_index("algorithm")

    if baseline_algorithm is not None:
        if baseline_algorithm in result_df.index:
            baseline_name = baseline_algorithm
        elif isinstance(baseline_algorithm, int) and 0 <= baseline_algorithm < len(legend):
            baseline_name = legend[baseline_algorithm]
        else:
            raise ValueError(
                f"baseline_algorithm={baseline_algorithm!r} is not found in legend"
            )

        for m in quality_metrics:
            if m not in result_df.columns:
                continue

            baseline_value = result_df.loc[baseline_name, m]
            if pd.isna(baseline_value) or baseline_value == 0:
                result_df[f"{m}_ratio"] = np.nan
            else:
                result_df[f"{m}_ratio"] = result_df[m] / baseline_value
                result_df.loc[baseline_name, f"{m}_ratio"] = 1.0

    return result_df




def compute_av_metrics(
    results,
    forbidden_tasks=None,
    forbidden_agents=None,
    quality_metrics=("makespan", "flowtime"),
    min_success_runs_per_task=1,
    min_tasks_pct=0.0,
    legend=None,
    baseline_algorithm=None
):
    """
    Returns:
      agents_level: list[pd.DataFrame]  # per algorithm, index=number
      task_level:   list[pd.DataFrame]  # per algorithm, index=(number, task_id)

    Key logic per number:
      1) all_tasks = union of task_id across ALL algorithms (after filters)
      2) solved_tasks_i = {task_id | success_runs>=N} for algo i
      3) coverage_i = |solved_tasks_i| / |all_tasks|
      4) eligible_algos = {i | coverage_i >= M%}
         - if algo i not eligible -> its metrics set to NA for that number
      5) common_tasks = intersection of solved_tasks_i over eligible_algos
      6) metrics for each eligible algo are averaged ONLY over common_tasks (equal weight per task)
    """

    if legend is None:
        legend = list(range(len(results)))

    # --------- Apply filters & build "all tasks per number" denominator (UNION over all algos) ---------
    filtered_pairs = []
    filtered_results = []
    for df_orig in results:
        df = df_orig.copy()

        mask = pd.Series(True, index=df.index)
        if forbidden_tasks is not None:
            mask &= ~df["task_id"].isin(forbidden_tasks)
        if forbidden_agents is not None:
            mask &= ~df["number"].isin(forbidden_agents)

        df = df.loc[mask].copy()
        filtered_results.append(df)

        filtered_pairs.append(df[["number", "task_id"]].drop_duplicates())

    if len(filtered_pairs) == 0:
        return [], []

    all_union = pd.concat(filtered_pairs, ignore_index=True).drop_duplicates()
    all_tasks_by_number = (
        all_union.groupby("number")["task_id"]
        .apply(lambda s: set(s.tolist()))
        .to_dict()
    )
    all_tasks_count = {k: len(v) for k, v in all_tasks_by_number.items()}

    # --------- Build task-level summaries per algorithm ---------
    task_level = []
    solved_tasks_by_algo_and_number = []  # list[dict[number -> set(task_id)]]
    processed_results = []
    for df in filtered_results:
        df = df.copy()

        # normalize collisions -> {0,1}; collision => failure
        df["collisions"] = (df["collisions"] > 0).astype(int)
        df.loc[df["collisions"] > 0, "success"] = 0
        df["success"] = (df["success"] >= 1).astype(int)

        # quality only on success
        for m in quality_metrics:
            if m in df.columns:
                df.loc[df["success"] == 0, m] = pd.NA
        processed_results.append(df)
        g = df.groupby(["number", "task_id"], sort=True)

        tdf = pd.DataFrame(index=g.size().index)
        tdf["repeat_total"] = g.size()
        tdf["success_runs"] = g["success"].sum()
        tdf["success_rate"] = g["success"].mean() * 100.0

        tdf["collision_runs"] = g["collisions"].sum()
        tdf["collision_rate"] = g["collisions"].mean() * 100.0

        for m in quality_metrics:
            if m in df.columns:
                tdf[m] = g[m].mean()
                tdf[f"{m}_std"] = g[m].std()

        # mark solved tasks by N-success rule
        solved_mask = tdf["success_runs"] >= min_success_runs_per_task
        tdf["is_solved_N"] = solved_mask.astype(int)

        # solved task sets per number
        solved_sets = {}
        if len(tdf) > 0:
            tmp = tdf.loc[solved_mask].reset_index()[["number", "task_id"]]
            for number, sub in tmp.groupby("number"):
                solved_sets[number] = set(sub["task_id"].tolist())
        solved_tasks_by_algo_and_number.append(solved_sets)

        task_level.append(tdf)

    # --------- For each number: compute eligibility by coverage, then common_tasks across eligible algos ---------
    numbers = sorted(all_tasks_by_number.keys())

    common_tasks_by_number = {}
    eligible_algos_by_number = {}
    coverage_pct = [dict() for _ in range(len(results))]

    for number in numbers:
        all_tasks = all_tasks_by_number.get(number, set())
        denom = all_tasks_count.get(number, 0)

        # coverage for each algo
        eligible = []
        for i in range(len(results)):
            solved = solved_tasks_by_algo_and_number[i].get(number, set())
            pct = (len(solved) / denom * 100.0) if denom > 0 else 0.0
            coverage_pct[i][number] = pct
            if pct >= float(min_tasks_pct):
                eligible.append(i)

        eligible_algos_by_number[number] = eligible

        # common tasks = intersection across eligible algos (so weak algos that fail M don't shrink it)
        if len(eligible) == 0:
            common = set()
        else:
            common = None
            for i in eligible:
                solved_i = solved_tasks_by_algo_and_number[i].get(number, set())
                common = solved_i if common is None else (common & solved_i)
            common = common if common is not None else set()

        common_tasks_by_number[number] = common

    # --------- Build agents-level summaries per algorithm (equal weight per task over common_tasks) ---------
    agents_level = []

    for i, tdf in enumerate(task_level):
        rows = []

        for number in numbers:
            denom = all_tasks_count.get(number, 0)
            cov = coverage_pct[i].get(number, 0.0)
            eligible = i in eligible_algos_by_number[number]
            common = common_tasks_by_number[number]
            common_cnt = len(common)

            base = {
                "tasks_total": denom,
                "tasks_solved_pct_of_all": cov,
                "tasks_common_used": common_cnt,
            }

            if (not eligible) or common_cnt == 0:
                # point is skipped (None) for this algo+number
                out = {**base}
                out["success"] = None
                out["collision_rate"] = None
                for m in quality_metrics:
                    out[m] = None
                    out[f"{m}_std"] = None
                rows.append((number, out))
                continue

            # slice tasks for this number and common task_ids
            idx = pd.MultiIndex.from_product(
                [[number], list(common)], names=["number", "task_id"]
            )
            sub = tdf.reindex(idx)

            # average across tasks equally (Variant A)
            out = {**base}
            orig_df = processed_results[i]
            mask = (orig_df["number"] == number) & (orig_df["task_id"].isin(common))
            
            sr_values = orig_df.loc[mask, "success"].mean() * 100.0
            cr_values = orig_df.loc[mask, "collisions"].mean() * 100.0
            out["success"] = sr_values
            out["collision_rate"] = cr_values
            mask &= (orig_df["success"] >= 1)
            for m in quality_metrics:
                if m in sub.columns:
 
                    values = orig_df.loc[mask, m].dropna()
                    out[m] = values.mean()
                    out[f"{m}_std"] = values.std() if len(values) > 0 else np.nan
                    lower, upper = st.t.interval(confidence=0.95, df=len(values)-1, loc=values.mean(), scale=values.sem()) if len(values) > 0 else np.nan
                    out[f"{m}_ci95"] = upper - values.mean()


              


            rows.append((number, out))

        adf = pd.DataFrame([r[1] for r in rows], index=[r[0] for r in rows])
        adf.index.name = "number"
        agents_level.append(adf)


    if baseline_algorithm is not None:
        baseline_i = legend.index(baseline_algorithm)
        baseline_df = agents_level[baseline_i]
        for i in range(len(agents_level)):
            curr_df = agents_level[i]
            for m in quality_metrics:
                baseline_values = baseline_df[m]
                curr_df[f"{m}_ratio"] = curr_df[m] / baseline_values

    return agents_level, task_level






