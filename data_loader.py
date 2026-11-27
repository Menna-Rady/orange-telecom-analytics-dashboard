# =====================================================================
# data_loader.py — loads the three INDEPENDENT analytical datasets.
#
# IMPORTANT: Telco Churn (7,043 rows), Telecom Customer/Usage (100,000
# rows) and Smartphones (980 rows) do NOT share a valid key. They are
# loaded and kept completely separate. Nothing in this file joins them.
# =====================================================================
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

# ---------------------------------------------------------------------
# 1. Telco Customer Churn (7,043 rows)
# ---------------------------------------------------------------------
telco = pd.read_csv(os.path.join(DATA_DIR, "Fact_TelcoChurn.csv"))

CONTRACT_OPTIONS = sorted(telco["Contract"].unique().tolist())
INTERNET_OPTIONS = sorted(telco["InternetService"].unique().tolist())
PAYMENT_OPTIONS = sorted(telco["PaymentMethod"].unique().tolist())
TENURE_GROUP_ORDER = ["0-12m (New)", "13-24m", "25-48m", "49m+ (Loyal)"]
SEGMENT_ORDER = ["Low Value", "Mid Value", "High Value"]

# ---------------------------------------------------------------------
# 2. Telecom Customer / Usage (100,000 rows)
# ---------------------------------------------------------------------
telecom = pd.read_csv(os.path.join(DATA_DIR, "Fact_TelecomCustomer.csv"))
telecom["ChurnLabel"] = telecom["churn"].map({1: "Yes", 0: "No"})

# ---------------------------------------------------------------------
# 3. Smartphones (980 rows)
# ---------------------------------------------------------------------
phones = pd.read_csv(os.path.join(DATA_DIR, "Dim_Smartphones.csv"))
BRAND_OPTIONS = sorted(phones["brand_name"].dropna().unique().tolist())
