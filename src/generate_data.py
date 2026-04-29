"""
Synthetic Customer Journey Event Generator for A/B Test
========================================================
Simulates 200K+ customer journey events across a 6-stage funnel,
with control and treatment variants reflecting a redesigned checkout flow.

Author: Smeet Nalawade
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

np.random.seed(42)

N_USERS = 200_000
OUTPUT_PATH = "data/raw/customer_journey_events.csv"

FUNNEL_STAGES = [
    "landing_page", "product_view", "add_to_cart",
    "checkout_start", "payment_step", "order_confirmation"
]

# Conversion probabilities per stage (control vs treatment)
CONTROL_PROBS = [1.00, 0.45, 0.62, 0.78, 0.62, 0.86]
TREATMENT_PROBS = [1.00, 0.45, 0.62, 0.78, 0.71, 0.88]  # bigger lift at payment_step

DEVICES = ["mobile", "desktop", "tablet"]
DEVICE_DIST = [0.62, 0.32, 0.06]

REGIONS = ["Northeast", "Southeast", "Midwest", "Southwest", "West"]


def simulate_user_journey(user_id, variant, device, region, start_date):
    """Simulate a single user's funnel journey."""
    probs = TREATMENT_PROBS if variant == "treatment" else CONTROL_PROBS
    
    # Mobile users get extra lift in treatment (key segment finding)
    if variant == "treatment" and device == "mobile":
        probs = list(probs)
        probs[4] = min(probs[4] + 0.05, 0.95)  # extra lift at payment_step
    
    events = []
    timestamp = start_date + timedelta(seconds=np.random.randint(0, 86400))
    
    for i, stage in enumerate(FUNNEL_STAGES):
        if i == 0 or np.random.random() < probs[i]:
            events.append({
                "user_id": user_id,
                "variant": variant,
                "device": device,
                "region": region,
                "stage": stage,
                "stage_order": i,
                "timestamp": timestamp,
            })
            # Time between stages: 30 sec to 5 min
            timestamp = timestamp + timedelta(seconds=np.random.randint(30, 300))
        else:
            break  # user dropped off
    
    return events


def generate_ab_test_data(n_users=N_USERS):
    """Generate synthetic A/B test event data."""
    print(f"Simulating customer journeys for {n_users:,} users...")
    
    start_date = datetime(2024, 9, 1)
    end_date = datetime(2024, 10, 14)
    date_range_days = (end_date - start_date).days
    
    # 50/50 split
    variants = np.random.choice(["control", "treatment"], size=n_users, p=[0.5, 0.5])
    devices = np.random.choice(DEVICES, size=n_users, p=DEVICE_DIST)
    regions = np.random.choice(REGIONS, size=n_users)
    user_dates = [start_date + timedelta(days=np.random.randint(0, date_range_days)) 
                  for _ in range(n_users)]
    
    all_events = []
    for i in range(n_users):
        user_id = f"USR-{i:08d}"
        events = simulate_user_journey(
            user_id, variants[i], devices[i], regions[i], user_dates[i]
        )
        all_events.extend(events)
    
    df = pd.DataFrame(all_events)
    print(f"  Total events generated: {len(df):,}")
    print(f"  Unique users: {df['user_id'].nunique():,}")
    print(f"  Variant split:\n{df.groupby('variant')['user_id'].nunique()}")
    
    return df


def main():
    os.makedirs("data/raw", exist_ok=True)
    df = generate_ab_test_data()
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\n  Saved to: {OUTPUT_PATH}")
    print(f"  File size: {os.path.getsize(OUTPUT_PATH) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
