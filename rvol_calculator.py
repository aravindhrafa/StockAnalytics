
import os
import pandas as pd
import numpy as np

# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INPUT_FILE = os.path.join(
    BASE_DIR,
    "reliance_20day_history.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "reliance_rvol_results.csv"
)

MIN_HISTORY_SESSIONS = 15

# =====================================================
# LOAD HISTORICAL DATA
# =====================================================

print("=" * 60)
print("RELIANCE RVOL CALCULATOR")
print("=" * 60)

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

df = pd.read_csv(INPUT_FILE)

print("\nTotal records loaded:", len(df))

# =====================================================
# DATA CLEANING
# =====================================================

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce"
)

df["volume"] = pd.to_numeric(
    df["volume"],
    errors="coerce"
)

df = df.dropna(
    subset=["timestamp", "volume"]
)

# Remove duplicate timestamps
df = df.drop_duplicates(
    subset=["timestamp"]
)

# Extract date and minute
df["trading_date"] = df["timestamp"].dt.date

df["minute"] = df["timestamp"].dt.strftime("%H:%M")

df = df.sort_values("timestamp")

# =====================================================
# IDENTIFY LATEST SESSION
# =====================================================

sessions = sorted(df["trading_date"].unique())

if len(sessions) < MIN_HISTORY_SESSIONS + 1:
    raise ValueError(
        "Insufficient historical sessions for RVOL."
    )

latest_session = sessions[-1]

historical_sessions = sessions[:-1]

print("\nLatest session:", latest_session)
print("Historical sessions:", len(historical_sessions))

today = df[
    df["trading_date"] == latest_session
].copy()

historical = df[
    df["trading_date"].isin(historical_sessions)
].copy()

# =====================================================
# HISTORICAL VOLUME BASELINE
# =====================================================

baseline = (
    historical.groupby("minute")["volume"]
    .agg(
        historical_mean="mean",
        historical_median="median",
        historical_sessions="count"
    )
    .reset_index()
)

# =====================================================
# CALCULATE RVOL
# =====================================================

result = today.merge(
    baseline,
    on="minute",
    how="left"
)

# Require sufficient observations for each minute
result.loc[
    result["historical_sessions"] < MIN_HISTORY_SESSIONS,
    ["historical_mean", "historical_median"]
] = np.nan

result["rvol_mean"] = (
    result["volume"] /
    result["historical_mean"]
)

result["rvol_median"] = (
    result["volume"] /
    result["historical_median"]
)

# =====================================================
# SORT AND SAVE
# =====================================================

result = result.sort_values(
    "rvol_mean",
    ascending=False
)

result.to_csv(
    OUTPUT_FILE,
    index=False
)

# =====================================================
# DISPLAY RESULTS
# =====================================================

print("\n===== TOP 20 RELATIVE VOLUME MINUTES =====")

display_columns = [
    "timestamp",
    "volume",
    "historical_mean",
    "historical_median",
    "historical_sessions",
    "rvol_mean",
    "rvol_median"
]

print(
    result[display_columns]
    .head(20)
    .to_string(index=False)
)

print("\n===== SUMMARY =====")

print("Latest session candles:", len(today))

print(
    "RVOL calculated:",
    result["rvol_mean"].notna().sum()
)

print(
    "RVOL >= 2:",
    (result["rvol_mean"] >= 2).sum()
)

print(
    "RVOL >= 3:",
    (result["rvol_mean"] >= 3).sum()
)

print("\nOutput saved:")
print(OUTPUT_FILE)

print("\nRVOL calculation completed!")
