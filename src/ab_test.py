"""
A/B Test Statistical Analysis Module
=====================================
Rigorous A/B test analysis: hypothesis testing, confidence intervals,
sample ratio mismatch checks, and segment-level effects.

Author: Smeet Nalawade
"""

import pandas as pd
import numpy as np
from scipy import stats


def compute_conversion_rates(df: pd.DataFrame, conversion_stage: str = "order_confirmation") -> dict:
    """
    Compute conversion rate by variant.
    
    Returns
    -------
    dict
        Keys: control_conv, treatment_conv, control_n, treatment_n,
              control_converted, treatment_converted, lift_pct
    """
    user_max_stage = (
        df.groupby(["user_id", "variant"])["stage_order"].max().reset_index()
    )
    
    converted_stage_order = df[df["stage"] == conversion_stage]["stage_order"].iloc[0]
    user_max_stage["converted"] = user_max_stage["stage_order"] >= converted_stage_order
    
    summary = (
        user_max_stage.groupby("variant")
        .agg(n=("user_id", "count"), converted=("converted", "sum"))
        .reset_index()
    )
    summary["conv_rate"] = summary["converted"] / summary["n"]
    
    control = summary[summary["variant"] == "control"].iloc[0]
    treatment = summary[summary["variant"] == "treatment"].iloc[0]
    
    lift = (treatment["conv_rate"] - control["conv_rate"]) / control["conv_rate"]
    
    return {
        "control_n": int(control["n"]),
        "control_converted": int(control["converted"]),
        "control_conv_rate": float(control["conv_rate"]),
        "treatment_n": int(treatment["n"]),
        "treatment_converted": int(treatment["converted"]),
        "treatment_conv_rate": float(treatment["conv_rate"]),
        "absolute_lift": float(treatment["conv_rate"] - control["conv_rate"]),
        "relative_lift_pct": float(lift * 100),
    }


def two_proportion_z_test(c_converted: int, c_n: int,
                           t_converted: int, t_n: int,
                           alpha: float = 0.05) -> dict:
    """Two-proportion z-test with confidence interval."""
    p_c = c_converted / c_n
    p_t = t_converted / t_n
    p_pool = (c_converted + t_converted) / (c_n + t_n)
    
    se = np.sqrt(p_pool * (1 - p_pool) * (1/c_n + 1/t_n))
    z = (p_t - p_c) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    
    se_diff = np.sqrt(p_c * (1 - p_c) / c_n + p_t * (1 - p_t) / t_n)
    ci_lower = (p_t - p_c) - stats.norm.ppf(1 - alpha/2) * se_diff
    ci_upper = (p_t - p_c) + stats.norm.ppf(1 - alpha/2) * se_diff
    
    return {
        "z_statistic": round(z, 4),
        "p_value": round(p_value, 6),
        "significant_at_alpha": p_value < alpha,
        "ci_95_lower": round(ci_lower, 6),
        "ci_95_upper": round(ci_upper, 6),
    }


def sample_ratio_mismatch_check(df: pd.DataFrame, expected_ratio: float = 0.5) -> dict:
    """
    Check for Sample Ratio Mismatch (SRM) using chi-square test.
    SRM is a leading indicator of data-collection bugs that invalidate A/B tests.
    """
    counts = df.groupby("variant")["user_id"].nunique()
    total = counts.sum()
    expected = [total * expected_ratio, total * (1 - expected_ratio)]
    observed = [counts["control"], counts["treatment"]]
    
    chi2, p = stats.chisquare(observed, expected)
    
    return {
        "control_n": int(counts["control"]),
        "treatment_n": int(counts["treatment"]),
        "expected_ratio": expected_ratio,
        "observed_ratio": round(counts["control"] / total, 4),
        "chi2_statistic": round(chi2, 4),
        "p_value": round(p, 4),
        "srm_detected": p < 0.001,
    }


def segment_analysis(df: pd.DataFrame, segment_col: str) -> pd.DataFrame:
    """
    Run A/B test per segment to identify heterogeneous treatment effects.
    Includes Bonferroni correction for multiple comparisons.
    """
    user_journeys = (
        df.groupby(["user_id", "variant", segment_col])["stage_order"]
        .max()
        .reset_index()
    )
    user_journeys["converted"] = user_journeys["stage_order"] >= 5
    
    segments = user_journeys[segment_col].unique()
    results = []
    
    for seg in segments:
        seg_df = user_journeys[user_journeys[segment_col] == seg]
        c = seg_df[seg_df["variant"] == "control"]
        t = seg_df[seg_df["variant"] == "treatment"]
        
        c_n, c_conv = len(c), c["converted"].sum()
        t_n, t_conv = len(t), t["converted"].sum()
        
        if c_n == 0 or t_n == 0:
            continue
        
        c_rate = c_conv / c_n
        t_rate = t_conv / t_n
        lift_pct = 100 * (t_rate - c_rate) / c_rate if c_rate > 0 else 0
        
        z_test = two_proportion_z_test(c_conv, c_n, t_conv, t_n)
        
        results.append({
            "segment": seg,
            "control_n": c_n,
            "treatment_n": t_n,
            "control_conv_rate": round(c_rate, 4),
            "treatment_conv_rate": round(t_rate, 4),
            "lift_pct": round(lift_pct, 2),
            "p_value": z_test["p_value"],
        })
    
    res_df = pd.DataFrame(results)
    
    # Bonferroni correction
    res_df["p_value_bonferroni"] = (res_df["p_value"] * len(res_df)).clip(upper=1.0)
    res_df["significant"] = res_df["p_value_bonferroni"] < 0.05
    
    return res_df.sort_values("lift_pct", ascending=False)


if __name__ == "__main__":
    df = pd.read_csv("data/raw/customer_journey_events.csv", parse_dates=["timestamp"])
    
    print("=" * 60)
    print("OVERALL CONVERSION RESULTS")
    print("=" * 60)
    rates = compute_conversion_rates(df)
    for k, v in rates.items():
        print(f"  {k}: {v}")
    
    print("\n" + "=" * 60)
    print("STATISTICAL SIGNIFICANCE TEST")
    print("=" * 60)
    z_test = two_proportion_z_test(
        rates["control_converted"], rates["control_n"],
        rates["treatment_converted"], rates["treatment_n"],
    )
    for k, v in z_test.items():
        print(f"  {k}: {v}")
    
    print("\n" + "=" * 60)
    print("SAMPLE RATIO MISMATCH CHECK")
    print("=" * 60)
    srm = sample_ratio_mismatch_check(df)
    for k, v in srm.items():
        print(f"  {k}: {v}")
    
    print("\n" + "=" * 60)
    print("SEGMENT ANALYSIS — Device")
    print("=" * 60)
    seg_results = segment_analysis(df, "device")
    print(seg_results.to_string(index=False))
