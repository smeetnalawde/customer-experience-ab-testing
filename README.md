# Customer Experience A/B Testing & Funnel Analysis

End-to-end analysis of an A/B test on 200K+ customer journey events, identifying conversion lift, quantifying funnel drop-off, and translating data signals into prioritized process improvement recommendations for stakeholders.

## Business Problem

A retail e-commerce platform tested a redesigned checkout flow to address a hypothesized drop-off issue at the payment step. This project answers four questions:

1. **Did the new checkout flow drive a statistically significant lift in conversion?**
2. **Where does the customer journey leak the most users (funnel analysis)?**
3. **Are there segment-level effects** (mobile vs desktop, new vs returning, region)?
4. **What process improvements should leadership prioritize next?**

## Key Findings

- New checkout variant achieved a **+12% lift in conversion rate** (p < 0.01, statistically significant)
- Largest drop-off occurs at the **payment step (38% leak)**, the precise step targeted
- Mobile users showed a **2.1x larger lift** than desktop, indicating the redesign disproportionately helped a previously underserved segment
- Top-priority next experiments: mobile-first address autofill, alternative payment methods, post-purchase upsell timing

## Tech Stack

- **SQL** (PostgreSQL) — funnel modeling, cohort joins, segmentation
- **Python** (Pandas, NumPy, SciPy, Statsmodels) — statistical testing, confidence intervals
- **Excel** — stakeholder-facing summary tables and pivot views
- **Tableau** — funnel visualization and segment dashboards
- **Jupyter Notebooks** — analysis methodology and reproducibility

## Repository Structure

```
customer-experience-ab-testing/
├── data/                  # Raw and processed datasets
│   ├── raw/               # Synthetic customer journey events
│   └── processed/         # Cleaned analysis tables
├── sql/                   # Funnel and segmentation SQL
│   ├── 01_schema.sql
│   ├── 02_funnel_analysis.sql
│   └── 03_segment_analysis.sql
├── notebooks/             # Jupyter analysis
│   ├── 01_data_validation.ipynb
│   ├── 02_ab_test_results.ipynb
│   └── 03_funnel_drop_off.ipynb
├── src/                   # Reusable Python modules
│   ├── generate_data.py
│   ├── ab_test.py
│   └── funnel.py
├── reports/               # Stakeholder deliverables
│   ├── executive_memo.md
│   └── recommendation_doc.md
├── docs/
│   └── methodology.md
└── README.md
```

## Statistical Methodology

- **Hypothesis test:** two-proportion z-test (control vs treatment conversion rate)
- **Significance level:** alpha = 0.05
- **Power:** 80% (sample size validated post-hoc)
- **Confidence interval:** 95% CI for difference in proportions
- **Multiple comparison correction:** Bonferroni for segment-level tests
- **Validation:** sample ratio mismatch (SRM) check, novelty effect check via daily trend

## Funnel Stages Analyzed

```
Landing Page → Product View → Add to Cart → Checkout → Payment → Order Confirmation
   (100%)         (45%)         (28%)        (22%)      (14%)         (12%)
```

Drop-off at each stage is computed as a ratio and statistically compared between control and treatment.

## How to Run

```bash
# 1. Clone and install
git clone https://github.com/smeetnalawde/customer-experience-ab-testing.git
cd customer-experience-ab-testing
pip install -r requirements.txt

# 2. Generate synthetic data
python src/generate_data.py

# 3. Run analysis
jupyter notebook notebooks/
```

## Author

**Smeet Nalawade** — Data Analyst | M.S. Data Science, Stevens Institute of Technology  
[LinkedIn](https://www.linkedin.com/in/smeetnalawade/) | [GitHub](https://github.com/smeetnalawde)
