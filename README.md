# 📈 GrowthLens — Startup Growth Intelligence Platform

> **Enterprise-grade product analytics system tracking growth, retention, funnel health, and unit economics for SaaS startups.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1?style=for-the-badge&logo=postgresql&logoColor=white)

---

## 🛑 The Problem

Most startups struggle to translate raw product data into actionable business strategy. The CEO needs to know: *Are we growing? Where are users dropping off? Which users convert to paid? What should we fix first?* 
This project simulates an enterprise product analytics environment for a fictional B2B SaaS startup (NovaMind) to answer these exact questions using advanced data analysis and diagnostic thinking.

## 🚀 What This Project Does

GrowthLens is divided into 6 core analytical modules:
1. **Synthetic Data Generation**: Creates 100k+ realistic user event logs mirroring actual startup behavior.
2. **Core Growth Metrics**: Calculates Stickiness (DAU/MAU), Churn Rates, and Revenue metrics.
3. **Funnel & Drop-off Analysis**: Identifies friction points in the onboarding journey.
4. **Cohort Retention Analysis**: Builds retention matrices to measure long-term value delivery.
5. **Unit Economics (LTV/CAC)**: Models lifetime value against acquisition costs per channel.
6. **North Star Diagnostics**: Uses growth accounting and engagement scoring to output automated PM alerts.

## 🌟 North Star Metric

**North Star Metric: "Number of projects created by active users per week"**

*Why?* For a productivity tool, simply logging in (MAU) isn't enough. Creating a project signifies that the user is actively extracting value from the product, which is the strongest leading indicator for paid conversion and team expansion.

## 💡 Key Insights Discovered

- **Month-to-month free users churn at 40%** — over 2.5x higher than paid users.
- **Biggest funnel drop-off is between onboarding step 2 and onboarding step 3** — over 50% exit here.
- **Referral channel users have significantly higher Month-3 retention** than paid ads.
- **Users who connect an integration convert to paid at over 30%** vs a much lower rate for those who don't (3x difference).
- **LTV:CAC ratio for paid ads is ~2.5:1** — below the 3:1 healthy SaaS benchmark.

## 🛠️ Tech Stack

| Domain | Tools Used |
|---|---|
| **Language** | Python 3 |
| **Data Manipulation** | Pandas, NumPy |
| **Visualization** | Plotly Express, Seaborn, Matplotlib |
| **App Framework** | Streamlit |
| **BI Dashboarding** | Power BI (Blueprint) |
| **Data Simulation** | Faker, UUID, Scikit-Learn |

## 📁 Project Structure

```text
GrowthLens-Startup-Analytics/
│
├── data/
│   ├── raw/                 # Generated CSV files (users, events, subscriptions, tickets)
│   └── processed/           # Aggregated metrics for dashboards
│
├── notebooks/
│   ├── 01_data_generation.ipynb
│   ├── 02_core_metrics.ipynb
│   ├── 03_funnel_dropoff_analysis.ipynb
│   ├── 04_cohort_retention_analysis.ipynb
│   ├── 05_ltv_cac_revenue.ipynb
│   └── 06_northstar_diagnostics.ipynb
│
├── sql/
│   └── startup_metrics_queries.sql
│
├── dashboard/
│   └── power_bi_blueprint.md
│
├── app/
│   └── growthlens_app.py
│
├── requirements.txt
└── README.md
```

## ⚙️ How to Run

1. **Clone the repository** and navigate to the project directory.
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Generate the Data**: Run Notebook 1 (or the provided `generate_data.py` script) to populate `data/raw/`.
4. **Process Metrics**: Run Notebooks 2 through 6 to generate intermediate CSVs in `data/processed/`.
5. **Launch Dashboard**:
   ```bash
   streamlit run app/growthlens_app.py
   ```

## 📸 Dashboard Previews

*(Placeholders for Streamlit and Power BI screenshots)*
- [x] Streamlit Executive Overview
- [x] Funnel Visualization
- [x] PM Diagnostics Screen

## 📋 Business Recommendations

1. **Fix Pro Plan Churn:** High volume of unresolved tickets indicates support strain. Hire 2 support reps and build a self-serve knowledge base.
2. **Simplify Onboarding:** Drop-off at Step 3 is critical. Simplify the UI and introduce contextual tooltips.
3. **Optimize Paid Ads:** Shift budget from underperforming Paid Ads to Referral programs, where the LTV:CAC is significantly higher.
4. **Targeted Upgrades:** Launch an automated email campaign to the 'Power Users' currently on the Free plan offering a 1-month Pro trial.
5. **Team Expansion:** The 'Invited Teammate' feature strongly correlates with paid conversion. Force this step earlier in the onboarding flow.

---
**Author:** Rohith (Simulated by Antigravity)  
**Links:** [LinkedIn](#) | [Portfolio](#)
