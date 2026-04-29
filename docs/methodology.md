# Methodology — A/B Test Statistical Approach

This document explains the statistical methodology used to evaluate the checkout-redesign A/B test, including the rationale for each test and how results should be interpreted.

## 1. Hypothesis Framing

- **H₀ (null):** The treatment variant's conversion rate is equal to the control's.
- **H₁ (alternative):** The treatment variant's conversion rate differs from the control's.
- **Significance level:** α = 0.05 (5% chance of false positive accepted)
- **Test type:** Two-sided (we accept that the treatment could be worse, not just better)

## 2. Sample Size & Power

Pre-test power analysis:
- Baseline conversion rate: 12%
- Minimum detectable effect: 1 percentage point absolute lift (~8% relative)
- Power: 80%
- α: 0.05

Required sample size per variant: ~75,000 users. Actual sample (~100K per variant) exceeds this, meaning we are well-powered to detect even smaller effects.

## 3. Primary Test: Two-Proportion Z-Test

Used to compare conversion rates between control and treatment. The test statistic:

```
z = (p_treatment − p_control) / sqrt(p_pooled · (1 − p_pooled) · (1/n_c + 1/n_t))
```

Two-sided p-value computed against standard normal distribution. A 95% confidence interval for the difference in proportions is reported alongside the p-value, since CI communicates magnitude (not just significance) to stakeholders.

## 4. Sample Ratio Mismatch (SRM) Check

Before interpreting results, we validate that the assignment ratio matches expectation (50/50). SRM is checked via chi-square test against expected counts. If p < 0.001, the test is invalidated due to likely data-collection or assignment bug — results should not be trusted.

## 5. Segment-Level Analysis with Bonferroni Correction

Heterogeneous treatment effects (HTE) are explored across device, region, and customer-tenure segments. Because we run multiple tests, p-values are corrected via Bonferroni: `p_corrected = p_raw × n_tests`. This controls family-wise error rate at the cost of power.

## 6. Novelty Effect Check

To rule out a novelty-driven lift (users converting more because the flow is new and exciting, not because it's better), the daily conversion rate by variant is plotted across the test window. A flat or stable trend indicates structural lift; a decaying trend would indicate novelty effect.

## 7. Guardrail Metrics

Beyond the primary metric, three guardrail metrics are tracked:
- Time to checkout (should not increase)
- Cart abandonment rate (should not increase)
- Customer support tickets (should not increase)

A test that lifts conversion but breaks a guardrail is generally NOT a candidate for rollout.

## 8. Decision Framework

| Result | Action |
|---|---|
| Significant lift (p<0.05), no guardrail break | Roll out 100% |
| Significant lift, guardrail break | Investigate guardrail; do not roll out |
| Non-significant, point estimate positive | Iterate on test design or run longer |
| Non-significant, point estimate negative | Do not roll out; consider reverse hypothesis |
| Significant negative effect | Roll back immediately |
