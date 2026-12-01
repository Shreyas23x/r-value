"""Supplementary analyses for the full paper.

1. Pillar ablation -- refit the weights with each pillar removed in turn, to
   quantify how much each contributes beyond the others.
2. Cost-exponent sensitivity -- how the alpha in (CI_bar/CI)^alpha trades
   production against thrift, and why 0.35 is the operating point.
3. Spectral structure of the pillar correlation matrix.

Writes output/paper_analysis.json and three figures used by the paper.
"""
import itertools
import json
import sys

import numpy as np
import pandas as pd

from rvalue import calibrate, config, history

sys.stdout.reconfigure(encoding="utf-8")
PILLARS = ["z_box", "z_eff", "z_off", "z_dfn", "z_adv"]
LABEL = {"z_box": "box", "z_eff": "eff", "z_off": "off",
         "z_dfn": "def", "z_adv": "PIE"}


def search_masked(evals, keep: list[int]) -> tuple[np.ndarray, float]:
    """Grid-search weights on the simplex restricted to `keep` pillars."""
    best, best_obj = None, -1.0
    ticks = np.arange(0.05, 1.0, 0.05)
    k = len(keep)
    for combo in itertools.product(ticks, repeat=k - 1):
        last = 1.0 - sum(combo)
        if last < 0.05 - 1e-9:
            continue
        w = np.zeros(5)
        for idx, v in zip(keep[:-1], combo):
            w[idx] = v
        w[keep[-1]] = last
        rec, cor = zip(*(e.evaluate(w) for e in evals))
        obj = 0.5 * float(np.mean(rec)) + 0.5 * float(np.mean(cor))
        if obj > best_obj:
            best_obj, best = obj, w
    return best, best_obj


def main() -> None:
    print("building seasons...")
    sp, st = {}, {}
    for s in config.HISTORY_SEASONS:
        p = history.season_players(s, config.DEFAULT_WEIGHTS)
        sp[s], st[s] = p, history.season_teams(s, p)
    evals = [calibrate._SeasonEval(sp[s], st[s], s) for s in config.HISTORY_SEASONS]

    out = {}

    # ---- 1. ablation -------------------------------------------------
    print("\n=== PILLAR ABLATION (in-sample refit, all six seasons) ===")
    full_w, full_obj = search_masked(evals, [0, 1, 2, 3, 4])
    rec, cor = zip(*(e.evaluate(full_w) for e in evals))
    base = {"recall": float(np.mean(rec)), "rho": float(np.mean(cor)),
            "obj": full_obj, "weights": [round(float(x), 2) for x in full_w]}
    print(f"  all five : recall={base['recall']:.3f} rho={base['rho']:.3f} "
          f"obj={full_obj:.4f}  w={base['weights']}")

    abl = {}
    for drop in range(5):
        keep = [i for i in range(5) if i != drop]
        w, obj = search_masked(evals, keep)
        rec, cor = zip(*(e.evaluate(w) for e in evals))
        r, c = float(np.mean(rec)), float(np.mean(cor))
        abl[LABEL[PILLARS[drop]]] = {
            "recall": r, "rho": c, "obj": obj,
            "d_recall": r - base["recall"], "d_rho": c - base["rho"],
            "weights": [round(float(x), 2) for x in w]}
        print(f"  w/o {LABEL[PILLARS[drop]]:>4}: recall={r:.3f} ({r-base['recall']:+.3f})  "
              f"rho={c:.3f} ({c-base['rho']:+.3f})  w={abl[LABEL[PILLARS[drop]]]['weights']}")
    out["ablation"] = {"full": base, "dropped": abl}

    # ---- 2. cost exponent --------------------------------------------
    print("\n=== COST EXPONENT SENSITIVITY (2025-26) ===")
    d = pd.read_csv("output/player_rvalue_2025-26.csv")
    d = d[d.MIN >= 500].copy()
    mean_ci = d.cost_index.mean()
    rows = []
    for a in [0.0, 0.15, 0.25, 0.35, 0.5, 0.75, 1.0]:
        raw = d.WPS * (mean_ci / d.cost_index) ** a
        r = 100 * raw / raw.mean()
        rows.append({
            "alpha": a,
            "rho_with_WPS": float(pd.Series(r).corr(d.WPS, method="spearman")),
            "rho_with_salary": float(pd.Series(r).corr(d.salary, method="spearman")),
            "top1": d.loc[r.idxmax(), "PLAYER_NAME"],
            "top1_WPS": float(d.loc[r.idxmax(), "WPS"]),
            "top1_salary_M": float(d.loc[r.idxmax(), "salary"]) / 1e6})
        print(f"  alpha={a:4.2f}  rho(R,WPS)={rows[-1]['rho_with_WPS']:+.3f}  "
              f"rho(R,salary)={rows[-1]['rho_with_salary']:+.3f}  "
              f"top: {rows[-1]['top1']} (WPS {rows[-1]['top1_WPS']:.0f}, "
              f"${rows[-1]['top1_salary_M']:.1f}M)")
    out["cost_exponent"] = rows

    # ---- 3. spectral structure ----------------------------------------
    print("\n=== SPECTRAL STRUCTURE ===")
    Z = pd.concat([sp[s].loc[sp[s].MIN >= 500, PILLARS] for s in config.HISTORY_SEASONS],
                  ignore_index=True).dropna()
    C = np.corrcoef(Z.values, rowvar=False)
    lam, Q = np.linalg.eigh(C)
    lam, Q = lam[::-1], Q[:, ::-1]
    expl = lam / lam.sum()
    v1 = Q[:, 0] * np.sign(Q[:, 0].sum())
    w = np.array([config.load_weights()[k] for k in ["box", "eff", "off", "dfn", "adv"]])
    cos = float(w @ v1 / (np.linalg.norm(w) * np.linalg.norm(v1)))
    part = float(np.exp(-(expl * np.log(expl)).sum()))
    print(f"  n={len(Z)}  eigenvalues={np.round(lam,3)}")
    print(f"  variance explained={np.round(expl*100,1)}")
    print(f"  cos(w, PC1)={cos:.3f} -> {np.degrees(np.arccos(cos)):.1f} deg")
    print(f"  participation ratio={part:.2f}")
    out["spectral"] = {"n": int(len(Z)), "corr": C.tolist(),
                       "eigenvalues": lam.tolist(), "explained": expl.tolist(),
                       "loadings": Q.tolist(), "cos_w_pc1": cos,
                       "participation_ratio": part}

    with open("output/paper_analysis.json", "w") as f:
        json.dump(out, f, indent=1)
    print("\nwrote output/paper_analysis.json")


if __name__ == "__main__":
    main()
