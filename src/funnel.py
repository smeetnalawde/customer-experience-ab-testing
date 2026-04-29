"""
Funnel Analysis Module
======================
Computes stage-by-stage drop-off in a customer journey funnel,
comparing control vs treatment.

Author: Smeet Nalawade
"""

import pandas as pd
import numpy as np


FUNNEL_STAGES = [
    "landing_page", "product_view", "add_to_cart",
    "checkout_start", "payment_step", "order_confirmation"
]


def compute_funnel(df: pd.DataFrame, variant: str = None) -> pd.DataFrame:
    """
    Compute funnel: count of users reaching each stage and stage-to-stage conversion.
    """
    if variant:
        df = df[df["variant"] == variant]
    
    user_max = df.groupby("user_id")["stage_order"].max().reset_index()
    
    rows = []
    total_users = user_max["user_id"].nunique()
    
    for i, stage in enumerate(FUNNEL_STAGES):
        users_at_stage = (user_max["stage_order"] >= i).sum()
        pct_of_top = 100 * users_at_stage / total_users
        
        if i == 0:
            stage_conv = 100.0
            drop_off = 0.0
        else:
            prev_users = (user_max["stage_order"] >= i - 1).sum()
            stage_conv = 100 * users_at_stage / prev_users if prev_users > 0 else 0
            drop_off = 100 - stage_conv
        
        rows.append({
            "stage": stage,
            "stage_order": i,
            "users_reached": users_at_stage,
            "pct_of_total": round(pct_of_top, 2),
            "stage_conv_rate_pct": round(stage_conv, 2),
            "stage_drop_off_pct": round(drop_off, 2),
        })
    
    return pd.DataFrame(rows)


def compare_funnels(df: pd.DataFrame) -> pd.DataFrame:
    """
    Side-by-side funnel comparison: control vs treatment.
    Highlights stages with biggest difference (likely impact of treatment).
    """
    control = compute_funnel(df, variant="control")
    treatment = compute_funnel(df, variant="treatment")
    
    merged = control.merge(
        treatment, on=["stage", "stage_order"], suffixes=("_control", "_treatment")
    )
    
    merged["conv_rate_diff_pp"] = (
        merged["stage_conv_rate_pct_treatment"] - merged["stage_conv_rate_pct_control"]
    ).round(2)
    
    return merged[[
        "stage", "stage_order",
        "users_reached_control", "users_reached_treatment",
        "stage_conv_rate_pct_control", "stage_conv_rate_pct_treatment",
        "conv_rate_diff_pp"
    ]]


def identify_biggest_leak(df: pd.DataFrame) -> dict:
    """Return the stage with the largest drop-off in the control funnel."""
    funnel = compute_funnel(df, variant="control")
    biggest_leak = funnel.loc[funnel["stage_drop_off_pct"].idxmax()]
    return {
        "stage": biggest_leak["stage"],
        "drop_off_pct": float(biggest_leak["stage_drop_off_pct"]),
        "users_lost": int(
            funnel.iloc[int(biggest_leak["stage_order"]) - 1]["users_reached"]
            - biggest_leak["users_reached"]
        ),
    }


if __name__ == "__main__":
    df = pd.read_csv("data/raw/customer_journey_events.csv")
    
    print("=" * 60)
    print("CONTROL FUNNEL")
    print("=" * 60)
    print(compute_funnel(df, "control").to_string(index=False))
    
    print("\n" + "=" * 60)
    print("TREATMENT FUNNEL")
    print("=" * 60)
    print(compute_funnel(df, "treatment").to_string(index=False))
    
    print("\n" + "=" * 60)
    print("FUNNEL COMPARISON: control vs treatment")
    print("=" * 60)
    print(compare_funnels(df).to_string(index=False))
    
    print("\n" + "=" * 60)
    print("BIGGEST FUNNEL LEAK (control)")
    print("=" * 60)
    leak = identify_biggest_leak(df)
    for k, v in leak.items():
        print(f"  {k}: {v}")
