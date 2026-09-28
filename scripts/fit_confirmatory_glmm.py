#!/usr/bin/env python3
"""Confirmatory mixed logit for Luna (360) and Terra protocol-complete units (356).

Primary estimator: variational Bayes binomial mixed model with a case random
intercept (statsmodels BinomialBayesMixedGLM). Fixed part matches the analysis
plan: history, multi-agent, their interaction, and model. Sol is excluded.

A cluster-robust logistic MLE and a case bootstrap of marginal success-rate
contrasts are reported beside it. They do not replace the mixed model.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs" / "data"
OUT = DATA / "main_confirmatory_glmm.json"
FORMULA = "success ~ H + M + HM + L"
EXTENDED = "success ~ H + M + HM + L + LH + LM"
N_BOOT = 2000
SEED = 20260921


def load_frame() -> pd.DataFrame:
    luna = pd.read_csv(DATA / "main_luna_units.csv")
    terra = pd.read_csv(DATA / "main_terra_units.csv")
    luna = luna.copy()
    luna["model"] = "luna"
    terra = terra.loc[terra["confirmatory_inclusion"].astype(str) == "True"].copy()
    terra["model"] = "terra"
    frame = pd.concat([luna, terra], ignore_index=True)
    frame["success"] = frame["success"].astype(str).eq("True").astype(int)
    frame["H"] = frame["context"].eq("history").astype(int)
    frame["M"] = frame["orchestration"].eq("multi").astype(int)
    frame["HM"] = frame["H"] * frame["M"]
    frame["L"] = frame["model"].eq("terra").astype(int)
    frame["LH"] = frame["L"] * frame["H"]
    frame["LM"] = frame["L"] * frame["M"]
    if frame["case_id"].nunique() != 30:
        raise SystemExit(f"expected 30 cases, got {frame['case_id'].nunique()}")
    if len(luna) != 360 or len(terra) != 356:
        raise SystemExit(f"unexpected counts luna={len(luna)} terra={len(terra)}")
    return frame


def _pack_vb(result, names: list[str]) -> dict:
    mean = np.asarray(result.fe_mean, dtype=float)
    sd = np.asarray(result.fe_sd, dtype=float)
    rows = []
    for name, mu, sigma in zip(names, mean, sd):
        lo, hi = mu - 1.96 * sigma, mu + 1.96 * sigma
        rows.append(
            {
                "term": name,
                "logit": mu,
                "sd": sigma,
                "or": float(np.exp(mu)),
                "or_low": float(np.exp(lo)),
                "or_high": float(np.exp(hi)),
            }
        )
    vcp = np.asarray(result.vcp_mean, dtype=float)
    return {
        "estimator": "BinomialBayesMixedGLM.fit_vb",
        "prior_fe_sd": 2.0,
        "prior_log_sd_random_intercept": 1.0,
        "interval": "variational normal, mean ± 1.96 sd, then exp",
        "fixed": rows,
        "random_intercept_sd": float(np.exp(vcp[0])),
    }


def fit_vb(frame: pd.DataFrame, formula: str) -> dict:
    model = BinomialBayesMixedGLM.from_formula(
        formula,
        {"case": "0 + C(case_id)"},
        frame,
    )
    result = model.fit_vb(verbose=False)
    names = list(model.exog_names)
    packed = _pack_vb(result, names)
    packed["optimizer_success"] = bool(getattr(result.optim_retvals, "success", True))
    return packed


def fit_cluster(frame: pd.DataFrame, formula: str) -> dict:
    fit = smf.logit(formula, data=frame).fit(
        disp=False,
        cov_type="cluster",
        cov_kwds={"groups": frame["case_id"]},
    )
    rows = []
    conf = fit.conf_int()
    for name in fit.params.index:
        mu = float(fit.params[name])
        lo = float(conf.loc[name, 0])
        hi = float(conf.loc[name, 1])
        rows.append(
            {
                "term": str(name),
                "logit": mu,
                "or": float(np.exp(mu)),
                "or_low": float(np.exp(lo)),
                "or_high": float(np.exp(hi)),
                "p": float(fit.pvalues[name]),
            }
        )
    return {
        "estimator": "logit MLE, cov_type=cluster, groups=case_id",
        "n_clusters": int(frame["case_id"].nunique()),
        "fixed": rows,
    }


def marginal_contrasts(frame: pd.DataFrame) -> dict:
    """Unweighted mean of within-case success-rate differences."""

    def contrasts(sample: pd.DataFrame) -> dict[str, float]:
        by_case = []
        for _, part in sample.groupby("case_id"):
            hist = part.loc[part["H"] == 1, "success"]
            snap = part.loc[part["H"] == 0, "success"]
            multi = part.loc[part["M"] == 1, "success"]
            single = part.loc[part["M"] == 0, "success"]
            terra = part.loc[part["L"] == 1, "success"]
            luna = part.loc[part["L"] == 0, "success"]
            by_case.append(
                {
                    "dH": hist.mean() - snap.mean() if len(hist) and len(snap) else np.nan,
                    "dM": multi.mean() - single.mean() if len(multi) and len(single) else np.nan,
                    "dL": terra.mean() - luna.mean() if len(terra) and len(luna) else np.nan,
                }
            )
        table = pd.DataFrame(by_case)
        return {key: float(table[key].mean()) for key in table}

    point = contrasts(frame)
    rng = np.random.default_rng(SEED)
    cases = frame["case_id"].unique()
    draws = {key: np.empty(N_BOOT) for key in point}
    for draw in range(N_BOOT):
        chosen = rng.choice(cases, size=len(cases), replace=True)
        parts = []
        for idx, case in enumerate(chosen):
            part = frame.loc[frame["case_id"] == case].copy()
            part["case_id"] = f"{draw}-{idx}"
            parts.append(part)
        sample = pd.concat(parts, ignore_index=True)
        got = contrasts(sample)
        for key in draws:
            draws[key][draw] = got[key]
    out = {}
    for key, value in point.items():
        series = draws[key]
        out[key] = {
            "estimate_pp": 100 * value,
            "low_pp": 100 * float(np.quantile(series, 0.025)),
            "high_pp": 100 * float(np.quantile(series, 0.975)),
            "n_boot": N_BOOT,
            "seed": SEED,
        }
    return out


def main() -> None:
    frame = load_frame()
    payload = {
        "n": int(len(frame)),
        "n_luna": int((frame["L"] == 0).sum()),
        "n_terra": int((frame["L"] == 1).sum()),
        "n_success": int(frame["success"].sum()),
        "formula_primary": FORMULA,
        "formula_h4": EXTENDED,
        "reference": "H=0 snapshot, M=0 single agent, L=0 luna",
        "vb_primary": fit_vb(frame, FORMULA),
        "vb_h4": fit_vb(frame, EXTENDED),
        "cluster_primary": fit_cluster(frame, FORMULA),
        "cluster_h4": fit_cluster(frame, EXTENDED),
        "marginal_case_bootstrap": marginal_contrasts(frame),
        "statsmodels": __import__("statsmodels").__version__,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("n", "n_success", "marginal_case_bootstrap")}, indent=2))
    print("--- vb primary ---")
    print(json.dumps(payload["vb_primary"], indent=2))
    print("--- cluster primary ---")
    print(json.dumps(payload["cluster_primary"], indent=2))
    print("--- vb h4 ---")
    print(json.dumps(payload["vb_h4"]["fixed"], indent=2))
    print("--- cluster h4 ---")
    print(json.dumps(payload["cluster_h4"]["fixed"], indent=2))


if __name__ == "__main__":
    main()
