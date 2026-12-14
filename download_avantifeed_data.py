
import pandas as pd
import time
from datetime import datetime, timedelta
from groww_connection import groww

SYMBOL = "AVANTIFEED"
GROWW_SYMBOL = "NSE-AVANTIFEED"

END_DATE = datetime.now().date()
START_DATE = END_DATE - timedelta(days=45)

all_candles = []

current_date = START_DATE

print(f"Downloading {SYMBOL} historical data...")
print(f"Period: {START_DATE} to {END_DATE}")

while current_date <= END_DATE:

    start_time = f"{current_date} 09:15:00"
    end_time = f"{current_date} 15:30:00"

    try:
        response = groww.get_historical_candles(
            exchange=groww.EXCHANGE_NSE,
            segment=groww.SEGMENT_CASH,
            groww_symbol=GROWW_SYMBOL,
            start_time=start_time,
            end_time=end_time,
            candle_interval=groww.CANDLE_INTERVAL_MIN_1
        )

        candles = response.get("candles", [])

        if candles:
            print(f"{current_date}: {len(candles)} candles")

            for candle in candles:
                all_candles.append(candle)

        else:
            print(f"{current_date}: No candles")

    except Exception as e:
        print(f"{current_date}: Error - {e}")

    current_date += timedelta(days=1)
    time.sleep(0.2)

if not all_candles:
    raise RuntimeError("No historical candles downloaded.")

df = pd.DataFrame(
    all_candles,
    columns=[
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "open_interest"
    ][:len(all_candles[0])]
)

df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.drop_duplicates(subset=["timestamp"])
df = df.sort_values("timestamp")

output_file = "avantifeed_30day_history.csv"
df.to_csv(output_file, index=False)

print("\n===== DOWNLOAD SUMMARY =====")
print("Stock:", SYMBOL)
print("Total candles:", len(df))
print("Trading sessions:", df["timestamp"].dt.date.nunique())
print("First candle:", df["timestamp"].min())
print("Last candle:", df["timestamp"].max())
print("Output file:", output_file)
