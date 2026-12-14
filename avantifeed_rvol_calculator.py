
import pandas as pd
import numpy as np

INPUT_FILE = "avantifeed_30day_history.csv"
OUTPUT_FILE = "avantifeed_rvol_results.csv"

MIN_HISTORY_SESSIONS = 20

# Load historical data
df = pd.read_csv(INPUT_FILE)

df["timestamp"] = pd.to_datetime(df["timestamp"])
df["volume"] = pd.to_numeric(df["volume"], errors="coerce")

df = df.dropna(subset=["timestamp", "volume"])
df = df.sort_values("timestamp")

df["trading_date"] = df["timestamp"].dt.date
df["minute"] = df["timestamp"].dt.strftime("%H:%M")

sessions = sorted(df["trading_date"].unique())

if len(sessions) < 2:
    raise ValueError("Insufficient historical sessions.")

latest_session = sessions[-1]

latest = df[df["trading_date"] == latest_session].copy()
historical = df[df["trading_date"] != latest_session].copy()

print("Total records loaded:", len(df))
print("Latest session:", latest_session)
print("Historical sessions:", historical["trading_date"].nunique())

# Historical baseline by minute of day
baseline = (
    historical.groupby("minute")
    .agg(
        historical_mean=("volume", "mean"),
        historical_median=("volume", "median"),
        historical_sessions=("trading_date", "nunique"),
        historical_observations=("volume", "count")
    )
    .reset_index()
)

# Latest session volume
latest = latest[
    ["timestamp", "minute", "volume"]
].copy()

result = latest.merge(
    baseline,
    on="minute",
    how="left"
)

# Apply minimum historical session requirement
valid = result["historical_sessions"] >= MIN_HISTORY_SESSIONS

result.loc[~valid, ["historical_mean", "historical_median"]] = np.nan

# Calculate RVOL
result["rvol_mean"] = (
    result["volume"] / result["historical_mean"]
)

result["rvol_median"] = (
    result["volume"] / result["historical_median"].replace(0, np.nan)
)

result = result.sort_values(
    "rvol_mean",
    ascending=False
)

# Save results
result.to_csv(OUTPUT_FILE, index=False)

# Display top 20
print("\n===== TOP 20 AVANTIFEED RELATIVE VOLUME MINUTES =====")

print(
    result[
        [
            "timestamp",
            "volume",
            "historical_mean",
            "historical_median",
            "historical_sessions",
            "rvol_mean",
            "rvol_median"
        ]
    ].head(20).to_string(index=False)
)

# Summary
print("\n===== SUMMARY =====")

print("Latest session candles:", len(latest))
print("Valid RVOL observations:", result["rvol_mean"].notna().sum())
print("RVOL >= 2:", (result["rvol_mean"] >= 2).sum())
print("RVOL >= 3:", (result["rvol_mean"] >= 3).sum())
print("Output file:", OUTPUT_FILE)
