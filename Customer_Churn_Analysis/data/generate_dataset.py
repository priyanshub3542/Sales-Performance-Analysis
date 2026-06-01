"""
Generate a realistic synthetic Telco Customer Churn dataset.
Mirrors the structure of the classic IBM Telco Customer Churn dataset
with realistic distributions and correlations.
"""
import numpy as np
import pandas as pd
import os

np.random.seed(42)

N = 7043  # Same size as original IBM dataset

# --- Customer ID ---
customer_ids = [f"{i:04d}-{''.join(np.random.choice(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 5))}" for i in range(1, N + 1)]

# --- Demographics ---
gender = np.random.choice(['Male', 'Female'], N, p=[0.505, 0.495])
senior_citizen = np.random.choice([0, 1], N, p=[0.84, 0.16])
partner = np.random.choice(['Yes', 'No'], N, p=[0.48, 0.52])
dependents = np.random.choice(['Yes', 'No'], N, p=[0.30, 0.70])

# --- Tenure (months) ---
# Bimodal distribution: many new and many long-term customers
tenure_short = np.random.exponential(scale=8, size=int(N * 0.35)).astype(int).clip(1, 72)
tenure_long = np.random.normal(loc=55, scale=15, size=int(N * 0.35)).astype(int).clip(1, 72)
tenure_mid = np.random.uniform(12, 48, size=N - len(tenure_short) - len(tenure_long)).astype(int)
tenure = np.concatenate([tenure_short, tenure_mid, tenure_long])
np.random.shuffle(tenure)

# --- Contract ---
# Month-to-month much more common
contract = np.random.choice(
    ['Month-to-month', 'One year', 'Two year'],
    N, p=[0.55, 0.24, 0.21]
)
# Adjust: longer tenure => more likely longer contracts
for i in range(N):
    if tenure[i] > 48:
        if np.random.random() < 0.45:
            contract[i] = 'Two year'
        elif np.random.random() < 0.35:
            contract[i] = 'One year'
    elif tenure[i] < 12:
        if np.random.random() < 0.6:
            contract[i] = 'Month-to-month'

# --- Phone Service ---
phone_service = np.random.choice(['Yes', 'No'], N, p=[0.90, 0.10])
multiple_lines = []
for ps in phone_service:
    if ps == 'No':
        multiple_lines.append('No phone service')
    else:
        multiple_lines.append(np.random.choice(['Yes', 'No'], p=[0.42, 0.58]))
multiple_lines = np.array(multiple_lines)

# --- Internet Service ---
internet_service = np.random.choice(['DSL', 'Fiber optic', 'No'], N, p=[0.34, 0.44, 0.22])

# --- Internet-dependent services ---
def internet_dependent_service(internet_service, yes_prob=0.35):
    result = []
    for inet in internet_service:
        if inet == 'No':
            result.append('No internet service')
        else:
            result.append(np.random.choice(['Yes', 'No'], p=[yes_prob, 1 - yes_prob]))
    return np.array(result)

online_security = internet_dependent_service(internet_service, 0.29)
online_backup = internet_dependent_service(internet_service, 0.34)
device_protection = internet_dependent_service(internet_service, 0.34)
tech_support = internet_dependent_service(internet_service, 0.29)
streaming_tv = internet_dependent_service(internet_service, 0.38)
streaming_movies = internet_dependent_service(internet_service, 0.39)

# --- Billing ---
paperless_billing = np.random.choice(['Yes', 'No'], N, p=[0.59, 0.41])
payment_method = np.random.choice(
    ['Electronic check', 'Mailed check', 'Bank transfer (automatic)', 'Credit card (automatic)'],
    N, p=[0.34, 0.23, 0.22, 0.21]
)

# --- Monthly Charges ---
monthly_charges = np.zeros(N)
for i in range(N):
    base = 20.0
    if phone_service[i] == 'Yes':
        base += np.random.uniform(0, 10)
    if multiple_lines[i] == 'Yes':
        base += np.random.uniform(5, 15)
    if internet_service[i] == 'DSL':
        base += np.random.uniform(10, 25)
    elif internet_service[i] == 'Fiber optic':
        base += np.random.uniform(25, 50)
    for svc in [online_security[i], online_backup[i], device_protection[i],
                tech_support[i], streaming_tv[i], streaming_movies[i]]:
        if svc == 'Yes':
            base += np.random.uniform(5, 15)
    monthly_charges[i] = round(base + np.random.normal(0, 3), 2)

monthly_charges = np.clip(monthly_charges, 18.25, 118.75)

# --- Total Charges ---
total_charges_num = np.round(monthly_charges * tenure + np.random.normal(0, 50, N), 2)
total_charges_num = np.clip(total_charges_num, 18.80, 8700.0)
total_charges = total_charges_num.astype(str)

# For ~11 new customers with tenure=1, set TotalCharges to blank (mimics original)
new_customer_idx = np.where(tenure <= 1)[0]
if len(new_customer_idx) > 0:
    blank_idx = np.random.choice(new_customer_idx, min(11, len(new_customer_idx)), replace=False)
    for idx in blank_idx:
        total_charges[idx] = ' '

# --- Churn (target) ---
# Churn probability depends on contract, tenure, services, payment method
churn_prob = np.zeros(N)
for i in range(N):
    p = 0.15  # base churn rate
    # Contract effect (MAJOR)
    if contract[i] == 'Month-to-month':
        p += 0.25
    elif contract[i] == 'One year':
        p += 0.05
    else:
        p -= 0.10
    # Tenure effect
    if tenure[i] <= 12:
        p += 0.15
    elif tenure[i] <= 24:
        p += 0.05
    elif tenure[i] >= 48:
        p -= 0.10
    # Internet service
    if internet_service[i] == 'Fiber optic':
        p += 0.10
    elif internet_service[i] == 'No':
        p -= 0.10
    # Security/Support services (protective)
    if online_security[i] == 'Yes':
        p -= 0.05
    if tech_support[i] == 'Yes':
        p -= 0.05
    # Payment method
    if payment_method[i] == 'Electronic check':
        p += 0.08
    elif 'automatic' in payment_method[i]:
        p -= 0.05
    # Senior citizen slightly higher churn
    if senior_citizen[i] == 1:
        p += 0.05
    # No dependents higher churn
    if dependents[i] == 'No':
        p += 0.03
    # Paperless billing
    if paperless_billing[i] == 'Yes':
        p += 0.03
    # Monthly charges
    if monthly_charges[i] > 80:
        p += 0.05
    elif monthly_charges[i] < 35:
        p -= 0.05

    churn_prob[i] = np.clip(p, 0.02, 0.85)

churn = np.array(['Yes' if np.random.random() < cp else 'No' for cp in churn_prob])

# --- Build DataFrame ---
df = pd.DataFrame({
    'customerID': customer_ids,
    'gender': gender,
    'SeniorCitizen': senior_citizen,
    'Partner': partner,
    'Dependents': dependents,
    'tenure': tenure,
    'PhoneService': phone_service,
    'MultipleLines': multiple_lines,
    'InternetService': internet_service,
    'OnlineSecurity': online_security,
    'OnlineBackup': online_backup,
    'DeviceProtection': device_protection,
    'TechSupport': tech_support,
    'StreamingTV': streaming_tv,
    'StreamingMovies': streaming_movies,
    'Contract': contract,
    'PaperlessBilling': paperless_billing,
    'PaymentMethod': payment_method,
    'MonthlyCharges': monthly_charges,
    'TotalCharges': total_charges,
    'Churn': churn
})

# Save
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'telco_customer_churn.csv')
df.to_csv(output_path, index=False)
print(f"Dataset saved to {output_path}")
print(f"Shape: {df.shape}")
print(f"Churn distribution:\n{df['Churn'].value_counts(normalize=True)}")
print(f"\nContract distribution:\n{df['Contract'].value_counts(normalize=True)}")
print(f"\nSample blank TotalCharges: {(df['TotalCharges'] == ' ').sum()} records")
