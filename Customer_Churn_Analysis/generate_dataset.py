"""
Generate a realistic Telecom Customer Churn dataset.

This script creates a synthetic dataset with 7,043 customer records that mirrors
real-world telecom churn patterns. The dataset encodes statistically meaningful
relationships between customer attributes and churn behaviour, including:

- Contract type effect: Month-to-month contracts have ~42% churn vs ~3% for two-year
- Internet service effect: Fiber optic users churn more (~42%) than DSL (~19%)
- Senior citizen effect: Seniors churn at ~41% vs ~24% for non-seniors
- Payment method effect: Electronic check users churn at ~45%
- Tenure effect: Churn decreases as tenure increases
- Monthly charges effect: Higher charges correlate with higher churn

Output: data/telco_customer_churn.csv (7,043 rows × 21 columns)
Seed: numpy random seed 42 for full reproducibility
"""

import os
import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
NUM_RECORDS = 7_043
RANDOM_SEED = 42
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "telco_customer_churn.csv")


def _make_customer_ids(n: int) -> np.ndarray:
    """Generate unique customer IDs in the format 'CUST-XXXX'."""
    return np.array([f"CUST-{i:04d}" for i in range(1, n + 1)])


def _sample_binary(rng: np.random.RandomState, n: int,
                   prob_yes: float, labels: tuple = ("Yes", "No")) -> np.ndarray:
    """Return an array of *labels* with P(labels[0]) = prob_yes."""
    return rng.choice(list(labels), size=n, p=[prob_yes, 1 - prob_yes])


def generate_dataset() -> pd.DataFrame:
    """
    Build the full churn dataset and return it as a DataFrame.

    The generation proceeds in three broad phases:
      1. **Demographics & account basics** – gender, senior citizen flag,
         partner/dependents, tenure, contract type, billing, and payment.
      2. **Services** – phone, internet, and add-on services whose
         availability depends on whether the customer has internet.
      3. **Churn label** – computed from a logistic-style probability model
         that combines contract type, internet service, tenure, monthly
         charges, senior-citizen status, tech support, and payment method.
    """
    rng = np.random.RandomState(RANDOM_SEED)
    n = NUM_RECORDS

    # ------------------------------------------------------------------
    # 1. Demographics & Account Attributes
    # ------------------------------------------------------------------

    # Gender – roughly balanced
    gender = rng.choice(["Male", "Female"], size=n, p=[0.505, 0.495])

    # Senior citizen – ~16 % of customers
    senior_citizen = rng.choice([1, 0], size=n, p=[0.16, 0.84])

    # Partner & dependents
    partner = _sample_binary(rng, n, prob_yes=0.48)
    dependents = _sample_binary(rng, n, prob_yes=0.30)

    # Contract type distribution (realistic telecom mix)
    contract = rng.choice(
        ["Month-to-month", "One year", "Two year"],
        size=n,
        p=[0.55, 0.24, 0.21],
    )

    # Tenure – shaped by contract type
    # Month-to-month customers skew towards lower tenure;
    # longer contracts skew towards higher tenure.
    tenure = np.empty(n, dtype=int)
    for i in range(n):
        if contract[i] == "Month-to-month":
            # Exponential-ish: many short-tenure, fewer long
            t = int(rng.exponential(scale=20))
        elif contract[i] == "One year":
            t = int(rng.normal(loc=36, scale=15))
        else:  # Two year
            t = int(rng.normal(loc=50, scale=14))
        tenure[i] = np.clip(t, 0, 72)

    # Paperless billing – more common with month-to-month
    paperless_billing = np.where(
        contract == "Month-to-month",
        _sample_binary(rng, n, prob_yes=0.70),
        _sample_binary(rng, n, prob_yes=0.45),
    )

    # Payment method
    payment_method = rng.choice(
        [
            "Electronic check",
            "Mailed check",
            "Bank transfer (automatic)",
            "Credit card (automatic)",
        ],
        size=n,
        p=[0.34, 0.23, 0.22, 0.21],
    )

    # ------------------------------------------------------------------
    # 2. Services
    # ------------------------------------------------------------------

    # Phone service – ~90 % have it
    phone_service = _sample_binary(rng, n, prob_yes=0.90)

    # Multiple lines (only if phone service)
    multiple_lines = np.where(
        phone_service == "Yes",
        _sample_binary(rng, n, prob_yes=0.42),
        "No phone service",
    )

    # Internet service
    internet_service = rng.choice(
        ["DSL", "Fiber optic", "No"],
        size=n,
        p=[0.34, 0.44, 0.22],
    )

    # Add-on services – available only when customer has internet
    def _internet_addon(prob_yes: float) -> np.ndarray:
        """Generate an add-on column gated on internet service."""
        return np.where(
            internet_service == "No",
            "No internet service",
            _sample_binary(rng, n, prob_yes=prob_yes),
        )

    online_security = _internet_addon(0.35)
    online_backup = _internet_addon(0.40)
    device_protection = _internet_addon(0.40)
    tech_support = _internet_addon(0.35)
    streaming_tv = _internet_addon(0.44)
    streaming_movies = _internet_addon(0.44)

    # ------------------------------------------------------------------
    # 3. Monthly & Total Charges
    # ------------------------------------------------------------------
    # Base charge depends on services subscribed
    monthly_charges = np.full(n, 20.0)  # base

    # Internet bumps
    monthly_charges += np.where(internet_service == "Fiber optic", 40.0, 0.0)
    monthly_charges += np.where(internet_service == "DSL", 22.0, 0.0)

    # Phone bump
    monthly_charges += np.where(phone_service == "Yes", 5.0, 0.0)
    monthly_charges += np.where(multiple_lines == "Yes", 5.0, 0.0)

    # Add-on bumps (each ~$5-8)
    for addon in [online_security, online_backup, device_protection,
                  tech_support, streaming_tv, streaming_movies]:
        monthly_charges += np.where(addon == "Yes", rng.uniform(5, 8, size=n), 0.0)

    # Add Gaussian noise and clip
    monthly_charges += rng.normal(0, 2.5, size=n)
    monthly_charges = np.clip(monthly_charges, 18.0, 118.0).round(2)

    # Total charges ≈ tenure × monthly charges with slight noise
    noise_factor = rng.normal(1.0, 0.05, size=n)
    total_charges = (tenure * monthly_charges * noise_factor).round(2)
    total_charges = np.maximum(total_charges, 0.0)

    # ------------------------------------------------------------------
    # 4. Churn Label – logistic probability model
    # ------------------------------------------------------------------
    # Build a log-odds score; higher → more likely to churn
    logit = np.zeros(n)

    # --- Contract effect (dominant driver) ---
    logit += np.where(contract == "Month-to-month", 1.05, 0.0)
    logit += np.where(contract == "One year", -0.45, 0.0)
    logit += np.where(contract == "Two year", -2.20, 0.0)

    # --- Internet service effect ---
    logit += np.where(internet_service == "Fiber optic", 0.75, 0.0)
    logit += np.where(internet_service == "DSL", -0.10, 0.0)
    logit += np.where(internet_service == "No", -1.30, 0.0)

    # --- Senior citizen effect ---
    logit += np.where(senior_citizen == 1, 0.55, 0.0)

    # --- Tech support reduces churn ---
    logit += np.where(tech_support == "Yes", -0.50, 0.0)
    logit += np.where(tech_support == "No", 0.25, 0.0)

    # --- Payment method ---
    logit += np.where(payment_method == "Electronic check", 0.60, 0.0)
    logit += np.where(payment_method == "Mailed check", -0.15, 0.0)
    logit += np.where(
        (payment_method == "Bank transfer (automatic)") |
        (payment_method == "Credit card (automatic)"),
        -0.25, 0.0,
    )

    # --- Tenure effect (low tenure → high churn) ---
    # Normalise tenure to [0, 1] and shift so low tenure raises logit
    tenure_norm = tenure / 72.0
    logit += -1.8 * tenure_norm  # long tenure suppresses churn

    # --- Monthly charges effect (higher → more churn) ---
    charges_norm = (monthly_charges - 18.0) / (118.0 - 18.0)
    logit += 0.50 * charges_norm

    # Intercept – calibrate to hit ~26.5 % overall churn
    logit += -1.45

    # Convert log-odds to probability via sigmoid
    churn_prob = 1.0 / (1.0 + np.exp(-logit))

    # Draw churn outcomes
    churn = np.where(rng.random(n) < churn_prob, "Yes", "No")

    # ------------------------------------------------------------------
    # 5. Assemble DataFrame
    # ------------------------------------------------------------------
    df = pd.DataFrame({
        "customerID": _make_customer_ids(n),
        "gender": gender,
        "SeniorCitizen": senior_citizen,
        "Partner": partner,
        "Dependents": dependents,
        "tenure": tenure,
        "PhoneService": phone_service,
        "MultipleLines": multiple_lines,
        "InternetService": internet_service,
        "OnlineSecurity": online_security,
        "OnlineBackup": online_backup,
        "DeviceProtection": device_protection,
        "TechSupport": tech_support,
        "StreamingTV": streaming_tv,
        "StreamingMovies": streaming_movies,
        "Contract": contract,
        "PaperlessBilling": paperless_billing,
        "PaymentMethod": payment_method,
        "MonthlyCharges": monthly_charges,
        "TotalCharges": total_charges,
        "Churn": churn,
    })

    return df


def print_churn_diagnostics(df: pd.DataFrame) -> None:
    """Print key churn-rate diagnostics so we can verify encoded patterns."""
    total = len(df)
    churned = (df["Churn"] == "Yes").sum()
    print(f"\n{'='*60}")
    print(f"  CHURN DATASET DIAGNOSTICS  ({total:,} records)")
    print(f"{'='*60}")
    print(f"  Overall churn rate: {churned/total:.1%}  ({churned:,}/{total:,})")

    # Contract
    print(f"\n  By Contract:")
    for ct in ["Month-to-month", "One year", "Two year"]:
        subset = df[df["Contract"] == ct]
        rate = (subset["Churn"] == "Yes").mean()
        print(f"    {ct:20s}: {rate:.1%}  (n={len(subset):,})")

    # Internet service
    print(f"\n  By Internet Service:")
    for svc in ["Fiber optic", "DSL", "No"]:
        subset = df[df["InternetService"] == svc]
        rate = (subset["Churn"] == "Yes").mean()
        print(f"    {svc:20s}: {rate:.1%}  (n={len(subset):,})")

    # Senior citizen
    print(f"\n  By Senior Citizen:")
    for sc in [1, 0]:
        subset = df[df["SeniorCitizen"] == sc]
        rate = (subset["Churn"] == "Yes").mean()
        label = "Senior" if sc == 1 else "Non-senior"
        print(f"    {label:20s}: {rate:.1%}  (n={len(subset):,})")

    # Payment method
    print(f"\n  By Payment Method:")
    for pm in df["PaymentMethod"].unique():
        subset = df[df["PaymentMethod"] == pm]
        rate = (subset["Churn"] == "Yes").mean()
        print(f"    {pm:35s}: {rate:.1%}  (n={len(subset):,})")

    # Tech support
    print(f"\n  By Tech Support:")
    for ts in ["Yes", "No", "No internet service"]:
        subset = df[df["TechSupport"] == ts]
        rate = (subset["Churn"] == "Yes").mean()
        print(f"    {ts:25s}: {rate:.1%}  (n={len(subset):,})")

    # Tenure buckets
    print(f"\n  By Tenure Bucket:")
    bins = [(0, 12), (13, 24), (25, 48), (49, 72)]
    for lo, hi in bins:
        subset = df[(df["tenure"] >= lo) & (df["tenure"] <= hi)]
        if len(subset) > 0:
            rate = (subset["Churn"] == "Yes").mean()
            print(f"    {lo:2d}-{hi:2d} months:          {rate:.1%}  (n={len(subset):,})")

    # Monthly charges quartiles
    print(f"\n  By Monthly Charges Quartile:")
    df["_q"] = pd.qcut(df["MonthlyCharges"], q=4, labels=["Q1", "Q2", "Q3", "Q4"])
    for q in ["Q1", "Q2", "Q3", "Q4"]:
        subset = df[df["_q"] == q]
        rate = (subset["Churn"] == "Yes").mean()
        lo, hi = subset["MonthlyCharges"].min(), subset["MonthlyCharges"].max()
        print(f"    {q} (${lo:.0f}-${hi:.0f}):            {rate:.1%}  (n={len(subset):,})")
    df.drop(columns=["_q"], inplace=True)

    print(f"\n{'='*60}\n")


def main() -> None:
    """Entry point: generate dataset, print diagnostics, and save to CSV."""
    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("Generating telecom customer churn dataset …")
    df = generate_dataset()

    # Quick sanity checks
    assert len(df) == NUM_RECORDS, f"Expected {NUM_RECORDS} rows, got {len(df)}"
    assert df["customerID"].nunique() == NUM_RECORDS, "Duplicate customer IDs detected"

    # Show diagnostics
    print_churn_diagnostics(df)

    # Save
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Dataset saved to: {OUTPUT_FILE}")
    print(f"Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
    print(f"Columns: {', '.join(df.columns.tolist())}")


if __name__ == "__main__":
    main()
