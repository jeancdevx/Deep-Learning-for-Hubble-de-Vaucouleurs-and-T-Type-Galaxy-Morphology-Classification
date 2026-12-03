#!/usr/bin/env python3
"""
Reproducible DerSimonian-Laird Random-Effects Meta-Analysis & QA Audit Script
Manuscript: Deep Learning for Hubble-de Vaucouleurs and T-Type Galaxy Morphology
            Classification: A Systematic Review and Meta-Analysis
Authors:    Jeancarlo Morales Robles, Axel Erico Leon Garcia, Walter Manuel Cueva Chavez
License:    MIT
"""

import os
import numpy as np
import pandas as pd
from scipy import stats


def dl_meta(y, se):
    """Compute DerSimonian-Laird random-effects pooled estimate and heterogeneity."""
    y = np.asarray(y, dtype=float)
    se = np.asarray(se, dtype=float)
    k = len(y)
    v = se ** 2
    w_fe = 1.0 / v
    mu_fe = np.sum(w_fe * y) / np.sum(w_fe)
    Q = np.sum(w_fe * (y - mu_fe) ** 2)
    df = k - 1
    p_Q = 1.0 - stats.chi2.cdf(Q, df) if df > 0 else np.nan
    C = np.sum(w_fe) - np.sum(w_fe ** 2) / np.sum(w_fe)
    tau2 = max(0.0, (Q - df) / C) if df > 0 and C > 0 else 0.0
    I2 = max(0.0, (Q - df) / Q) * 100.0 if Q > 0 and df > 0 else 0.0
    w_re = 1.0 / (v + tau2)
    mu_re = np.sum(w_re * y) / np.sum(w_re)
    se_re = np.sqrt(1.0 / np.sum(w_re))
    ci_lo = mu_re - 1.96 * se_re
    ci_hi = mu_re + 1.96 * se_re
    z = mu_re / se_re
    p_z = 2.0 * (1.0 - stats.norm.cdf(abs(z)))
    if k >= 3:
        t_crit = stats.t.ppf(0.975, df=k - 2)
        pi_half = t_crit * np.sqrt(tau2 + se_re ** 2)
        pi_lo, pi_hi = mu_re - pi_half, mu_re + pi_half
    else:
        pi_lo, pi_hi = np.nan, np.nan
    weights_pct = (w_re / np.sum(w_re)) * 100.0
    return dict(
        k=k, mu_re=mu_re, se_re=se_re, ci_lo=ci_lo, ci_hi=ci_hi,
        z=z, p_z=p_z, Q=Q, df=df, p_Q=p_Q, tau2=tau2, I2=I2,
        pi_lo=pi_lo, pi_hi=pi_hi, weights_pct=weights_pct
    )


def egger_test(y, se):
    """Egger's weighted linear regression test for funnel plot asymmetry."""
    y = np.asarray(y, dtype=float)
    se = np.asarray(se, dtype=float)
    prec = 1.0 / se
    snd = y / se
    slope, intercept, _, _, _ = stats.linregress(prec, snd)
    n = len(prec)
    resid = snd - (intercept + slope * prec)
    s2 = np.sum(resid ** 2) / (n - 2)
    x_mean = np.mean(prec)
    sxx = np.sum((prec - x_mean) ** 2)
    se_int = np.sqrt(s2 * (1.0 / n + (x_mean ** 2) / sxx))
    t_val = intercept / se_int
    p_val = 2.0 * (1.0 - stats.t.cdf(abs(t_val), df=n - 2))
    return dict(intercept=intercept, se=se_int, t=t_val, df=n - 2, p=p_val)


def subgroup_test(df, col_name, group_map):
    """Pre-specified subgroup Q_between heterogeneity test."""
    dt = df.copy()
    dt["Subgroup"] = dt[col_name].map(group_map)
    groups = [(lbl, dl_meta(gdf["Delta"], gdf["SE"])) for lbl, gdf in dt.groupby("Subgroup", sort=False)]
    w = np.array([1.0 / (g["se_re"] ** 2) for _, g in groups])
    m = np.array([g["mu_re"] for _, g in groups])
    mu_all = np.sum(w * m) / np.sum(w)
    Q_bet = np.sum(w * (m - mu_all) ** 2)
    df_bet = len(groups) - 1
    p_bet = 1.0 - stats.chi2.cdf(Q_bet, df_bet)
    return groups, Q_bet, df_bet, p_bet


def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    xlsx_path = os.path.join(base_dir, "data", "Prisma_2020_RSL_Galaxias_Hubble_deVaucouleurs_TType_FINAL.xlsx")
    assert os.path.exists(xlsx_path), f"Workbook not found: {xlsx_path}"

    df_ext = pd.read_excel(xlsx_path, sheet_name="Extraccion Metaanalisis", header=3)
    df_ext = df_ext[df_ext["ID Estudio"].notna()].copy().reset_index(drop=True)

    df_qa = pd.read_excel(xlsx_path, sheet_name="Calidad y Sesgo", header=2)
    df_qa = df_qa[df_qa["ID Estudio"].notna()].copy().reset_index(drop=True)
    qa_cols = list(df_qa.columns[2:10])
    df_qa["Total"] = df_qa[qa_cols].apply(pd.to_numeric).sum(axis=1)

    print(f"Loaded {len(df_ext)} primary studies | Mean QA = {df_qa['Total'].mean():.2f} / 8.0")

    df_ma = df_ext[df_ext["Apto Metaanálisis"] == "Sí"].copy().reset_index(drop=True)
    df_ma["Base"] = pd.to_numeric(df_ma["Métrica Base (%)"])
    df_ma["Base_SD"] = pd.to_numeric(df_ma["Métrica Base SD"], errors="coerce")
    df_ma["Prop"] = pd.to_numeric(df_ma["Métrica Propuesta (%)"])
    df_ma["Prop_SD"] = pd.to_numeric(df_ma["Métrica Propuesta SD"], errors="coerce")
    df_ma["Delta"] = df_ma["Prop"] - df_ma["Base"]
    df_ma["N_test"] = pd.to_numeric(df_ma["N Conjunto Test"])
    df_ma["Has_SD"] = df_ma["Base_SD"].notna() & df_ma["Prop_SD"].notna()

    folds_map = {"E02 (R004)": 10, "E07 (R027)": 5}
    r_corr = 0.5
    se_list = []
    for _, row in df_ma.iterrows():
        if row["Has_SD"]:
            kf = folds_map[row["ID Estudio"]]
            sd_diff = np.sqrt(row["Base_SD"] ** 2 + row["Prop_SD"] ** 2 - 2 * r_corr * row["Base_SD"] * row["Prop_SD"])
            se = max(sd_diff / np.sqrt(kf), 0.05)
        else:
            p1, p2 = row["Base"] / 100.0, row["Prop"] / 100.0
            v1, v2 = p1 * (1 - p1), p2 * (1 - p2)
            se_bin = 100.0 * np.sqrt(max(v1 + v2 - 2 * r_corr * np.sqrt(v1 * v2), 1e-9) / row["N_test"])
            se = max(se_bin, 0.20)
        se_list.append(se)
    df_ma["SE"] = se_list

    res = dl_meta(df_ma["Delta"], df_ma["SE"])
    print("\n=== DERSIMONIAN-LAIRD RANDOM-EFFECTS POOLED RESULT (k = %d) ===" % res["k"])
    print(f"  Pooled Delta = {res['mu_re']:+.2f} pp | 95% CI [{res['ci_lo']:+.2f}, {res['ci_hi']:+.2f}]")
    print(f"  Z = {res['z']:.2f}, p = {res['p_z']:.4f} | Q = {res['Q']:.2f}, tau2 = {res['tau2']:.3f}, I2 = {res['I2']:.1f}%")
    print(f"  95% Prediction Interval = [{res['pi_lo']:+.2f}, {res['pi_hi']:+.2f}] pp")

    # Sensitivity: Leave-one-out
    loo_mus = []
    for i in range(len(df_ma)):
        sub = df_ma.drop(index=i)
        r_i = dl_meta(sub["Delta"], sub["SE"])
        loo_mus.append(r_i["mu_re"])
    print(f"  Leave-one-out range: [{min(loo_mus):+.2f}, {max(loo_mus):+.2f}] pp")

    # Sensitivity: Explicit SD only
    r_sd = dl_meta(df_ma[df_ma["Has_SD"]]["Delta"], df_ma[df_ma["Has_SD"]]["SE"])
    print(f"  Explicit-SD-only (k={r_sd['k']}): {r_sd['mu_re']:+.2f} pp [{r_sd['ci_lo']:+.2f}, {r_sd['ci_hi']:+.2f}], p = {r_sd['p_z']:.4f}")

    # Egger's test
    eg = egger_test(df_ma["Delta"], df_ma["SE"])
    print(f"  Egger's test: intercept = {eg['intercept']:.3f} (SE = {eg['se']:.3f}), t = {eg['t']:.3f}, p = {eg['p']:.4f}")

    # Subgroups
    for label, col, gmap in [
        ("Learning Paradigm", "Paradigma Entrenamiento", {
            "Jerárquico / Bayesiano": "Hierarchical / Hybrid",
            "Híbrido / Concept Bottleneck": "Hierarchical / Hybrid",
            "Supervisado (CNN / ViT)": "Supervised CNN",
            "Autosupervisado (SSL)": "SSL / Deep Metric Learning",
            "Deep Metric Learning": "SSL / Deep Metric Learning",
        }),
        ("Taxonomic Granularity", "Esquema Taxonómico", {
            "Hubble–de Vaucouleurs fino (8–11 clases)": "Fine-Grained (8-11 classes)",
            "T-Type continuo (Regresión)": "T-Type Derived (Hybrid)",
            "Hubble–de Vaucouleurs (4–7 clases)": "Moderate (4-7 classes)",
        }),
    ]:
        groups, qb, dfb, pb = subgroup_test(df_ma, col, gmap)
        print(f"\nSubgroup {label}: Q_between = {qb:.2f} (df = {dfb}, p = {pb:.4f})")
        for g_lbl, rg in groups:
            print(f"  - {g_lbl:30s}: k={rg['k']}, {rg['mu_re']:+.2f} pp [{rg['ci_lo']:+.2f}, {rg['ci_hi']:+.2f}], I2={rg['I2']:.1f}%")


if __name__ == "__main__":
    main()
