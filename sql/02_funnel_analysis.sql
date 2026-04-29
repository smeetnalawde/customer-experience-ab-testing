-- =========================================================
-- Customer Experience A/B Test — Funnel Analysis SQL
-- =========================================================
-- Demonstrates joins, CTEs, window functions for funnel modeling
-- and stage-by-stage drop-off comparison.
--
-- Author: Smeet Nalawade
-- =========================================================


-- ---------------------------------------------------------
-- 1. Funnel by Variant — Stage Counts and Drop-Off
-- ---------------------------------------------------------
WITH user_max_stage AS (
    SELECT 
        user_id,
        variant,
        device,
        region,
        MAX(stage_order) AS max_stage_reached
    FROM journey_events
    GROUP BY user_id, variant, device, region
),
funnel_counts AS (
    SELECT 
        variant,
        SUM(CASE WHEN max_stage_reached >= 0 THEN 1 ELSE 0 END) AS landing_page,
        SUM(CASE WHEN max_stage_reached >= 1 THEN 1 ELSE 0 END) AS product_view,
        SUM(CASE WHEN max_stage_reached >= 2 THEN 1 ELSE 0 END) AS add_to_cart,
        SUM(CASE WHEN max_stage_reached >= 3 THEN 1 ELSE 0 END) AS checkout_start,
        SUM(CASE WHEN max_stage_reached >= 4 THEN 1 ELSE 0 END) AS payment_step,
        SUM(CASE WHEN max_stage_reached >= 5 THEN 1 ELSE 0 END) AS order_confirmation
    FROM user_max_stage
    GROUP BY variant
)
SELECT 
    variant,
    landing_page,
    product_view,
    add_to_cart,
    checkout_start,
    payment_step,
    order_confirmation,
    ROUND(100.0 * order_confirmation / landing_page, 2) AS overall_conv_rate
FROM funnel_counts;


-- ---------------------------------------------------------
-- 2. Stage-to-Stage Drop-Off by Variant
-- ---------------------------------------------------------
WITH stage_users AS (
    SELECT 
        variant,
        stage_order,
        stage,
        COUNT(DISTINCT user_id) AS users_reached
    FROM journey_events
    GROUP BY variant, stage_order, stage
),
with_lag AS (
    SELECT 
        variant,
        stage_order,
        stage,
        users_reached,
        LAG(users_reached) OVER (PARTITION BY variant ORDER BY stage_order) AS prev_users
    FROM stage_users
)
SELECT 
    variant,
    stage,
    users_reached,
    prev_users,
    ROUND(100.0 * users_reached / NULLIF(prev_users, 0), 2) AS stage_conv_pct,
    ROUND(100.0 - 100.0 * users_reached / NULLIF(prev_users, 0), 2) AS drop_off_pct
FROM with_lag
WHERE prev_users IS NOT NULL
ORDER BY variant, stage_order;


-- ---------------------------------------------------------
-- 3. Conversion Lift by Device Segment
-- ---------------------------------------------------------
WITH user_outcomes AS (
    SELECT 
        user_id,
        variant,
        device,
        MAX(CASE WHEN stage = 'order_confirmation' THEN 1 ELSE 0 END) AS converted
    FROM journey_events
    GROUP BY user_id, variant, device
),
device_summary AS (
    SELECT 
        device,
        variant,
        COUNT(*) AS users,
        SUM(converted) AS conversions,
        ROUND(100.0 * SUM(converted) / COUNT(*), 2) AS conv_rate
    FROM user_outcomes
    GROUP BY device, variant
)
SELECT 
    c.device,
    c.users AS control_users,
    c.conv_rate AS control_conv_rate,
    t.users AS treatment_users,
    t.conv_rate AS treatment_conv_rate,
    ROUND(t.conv_rate - c.conv_rate, 2) AS lift_pp,
    ROUND(100.0 * (t.conv_rate - c.conv_rate) / c.conv_rate, 2) AS lift_pct
FROM device_summary c
JOIN device_summary t USING (device)
WHERE c.variant = 'control' AND t.variant = 'treatment'
ORDER BY lift_pct DESC;


-- ---------------------------------------------------------
-- 4. Daily Trend Check — Novelty Effect Detection
-- ---------------------------------------------------------
WITH daily_conv AS (
    SELECT 
        DATE(timestamp) AS day,
        variant,
        COUNT(DISTINCT user_id) AS users,
        COUNT(DISTINCT CASE WHEN stage = 'order_confirmation' 
                             THEN user_id END) AS conversions
    FROM journey_events
    GROUP BY DATE(timestamp), variant
)
SELECT 
    day,
    variant,
    users,
    conversions,
    ROUND(100.0 * conversions / users, 2) AS conv_rate
FROM daily_conv
ORDER BY day, variant;
