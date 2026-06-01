# 📊 Customer Churn Analysis — Telecom EDA

> Comprehensive Exploratory Data Analysis on telecom customer data to identify key drivers of customer churn and deliver actionable business recommendations.

---

## 🔍 Project Overview

Conducted an in-depth EDA on **7,000+ telecom customer records** to uncover the primary factors driving customer churn. Leveraged Python's data science ecosystem — **Pandas, Matplotlib, Seaborn** — for statistical analysis and rich visualizations that translate raw data into strategic business insights.

---

## 📁 Dataset

| Property | Details |
|---|---|
| **Source** | Synthetic telecom customer dataset (inspired by IBM Telco dataset) |
| **Records** | 7,043 customers |
| **Features** | 21 columns — demographics, services, billing, and churn status |
| **Target Variable** | `Churn` (Yes / No) |

---

## 🔑 Key Findings

### 1. Contract Type is the Strongest Churn Predictor

| Contract Type | Churn Rate |
|---|---|
| Month-to-month | ~42% |
| One-year | ~14% |
| Two-year | ~3% |

> **⚡ Month-to-month customers churn at 3× the rate of annual contract customers.**

---

### 2. Service-Related Factors

- **Fiber optic** customers churn at **~42%** vs **~19%** for DSL.
- Customers **without tech support** or **online security** churn significantly more.

---

### 3. Billing & Payment

- **Electronic check** payment method has the highest churn rate (**~45%**).
- **Paperless billing** correlates with higher churn.

---

### 4. Customer Demographics & Tenure

- **Senior citizens:** ~41% churn vs ~24% for non-seniors.
- **New customers (0–12 months):** highest churn group.
- Churn rate **decreases steadily** with increasing tenure.

---

## ✅ Actionable Recommendations

| # | Recommendation | Expected Impact |
|---|---|---|
| 1 | Incentivize month-to-month customers to switch to annual/biannual contracts with loyalty discounts and rewards | Reduce churn among the highest-risk contract segment |
| 2 | Improve fiber optic service quality and bundle proactive tech support with internet packages | Address service dissatisfaction drivers |
| 3 | Implement early engagement programs targeting high-risk profiles (new customers, month-to-month, electronic check) within the first 6 months | Prevent early-stage customer loss |

> **📈 Projected Impact: ~15% reduction in overall customer churn**

---

## 📊 Visualizations

All visualizations are saved in the `outputs/` directory:

| # | Visualization |
|---|---|
| 01 | Churn Distribution |
| 02 | Demographic Analysis (Gender, Senior Citizen, Partner, Dependents) |
| 03 | Contract & Billing Analysis |
| 04 | Service Analysis |
| 05 | Numerical Feature Distributions (Tenure, Monthly Charges, Total Charges) |
| 06 | Correlation Heatmap |
| 07 | Tenure vs Monthly Charges Scatter |
| 08 | Churn Rate by Tenure Groups |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| **Python 3.x** | Core programming language |
| **Pandas** | Data manipulation and analysis |
| **NumPy** | Numerical computing |
| **Matplotlib** | Data visualization |
| **Seaborn** | Statistical data visualization |

---

## 📂 Project Structure

```
Customer_Churn_Analysis/
├── data/
│   └── telco_customer_churn.csv
├── outputs/
│   ├── 01_churn_distribution.png
│   ├── 02_demographic_churn.png
│   ├── 03_contract_billing_churn.png
│   ├── 04_service_churn.png
│   ├── 05_numerical_distributions.png
│   ├── 06_correlation_heatmap.png
│   ├── 07_tenure_vs_charges.png
│   └── 08_churn_by_tenure_group.png
├── generate_dataset.py
├── churn_eda_analysis.py
├── requirements.txt
└── README.md
```

---

## 🚀 How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate the synthetic dataset
python generate_dataset.py

# 3. Run the EDA analysis
python churn_eda_analysis.py
```

---

## 👤 Author

*(Add your name)*

---

<p align="center">
  <i>Built with Python · Powered by Data</i>
</p>
